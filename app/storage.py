"""SQLite-backed clipboard history. Images are stored as PNG files next to the DB."""
import hashlib
import json
import os
import sqlite3
import time

from config import DATA_DIR

IMAGE_DIR = os.path.join(DATA_DIR, "images")


class Item:
    __slots__ = ("id", "kind", "text", "image", "thumb", "pinned", "used")

    def __init__(self, row):
        self.id, self.kind, self.text, self.image, self.thumb, self.pinned, self.used = row
        self.pinned = bool(self.pinned)


def _make_private():
    """History can contain anything you copied: only you may read it.

    Also fixes up files created by older versions with the default umask.
    """
    for d in (DATA_DIR, IMAGE_DIR):
        os.makedirs(d, mode=0o700, exist_ok=True)
        os.chmod(d, 0o700)
        for name in os.listdir(d):
            path = os.path.join(d, name)
            if os.path.isfile(path) and not os.path.islink(path):
                os.chmod(path, 0o600)


class Storage:
    def __init__(self):
        _make_private()
        self.db = sqlite3.connect(os.path.join(DATA_DIR, "history.db"))
        # overwrite deleted content with zeros instead of leaving it in free pages
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS items (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                kind    TEXT NOT NULL,          -- 'text' or 'image'
                text    TEXT,                   -- text content (text items)
                image   TEXT,                   -- PNG file name (image items)
                thumb   TEXT,                   -- thumbnail file name (image items)
                hash    TEXT NOT NULL UNIQUE,
                pinned  INTEGER NOT NULL DEFAULT 0,
                created REAL NOT NULL,
                used    REAL NOT NULL           -- sort key: last copied/used
            );
            CREATE INDEX IF NOT EXISTS items_used ON items(used);
            CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
            """
        )
        self.db.commit()
        if not self.kv_get("secure_delete_cleaned"):
            # one-off: wipe content left in free pages by versions without secure_delete
            self.db.execute("VACUUM")
            self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            self.kv_set("secure_delete_cleaned", True)

    # ---- queries -------------------------------------------------------
    _COLS = "id, kind, text, image, thumb, pinned, used"

    def items(self):
        rows = self.db.execute(
            f"SELECT {self._COLS} FROM items ORDER BY pinned DESC, used DESC, id DESC"
        ).fetchall()
        return [Item(r) for r in rows]

    def get(self, item_id):
        r = self.db.execute(f"SELECT {self._COLS} FROM items WHERE id=?", (item_id,)).fetchone()
        return Item(r) if r else None

    def latest(self):
        r = self.db.execute(
            f"SELECT {self._COLS} FROM items ORDER BY used DESC, id DESC LIMIT 1"
        ).fetchone()
        return Item(r) if r else None

    # ---- mutations -----------------------------------------------------
    @staticmethod
    def text_hash(text):
        return "t:" + hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()

    @staticmethod
    def image_hash(png_bytes):
        return "i:" + hashlib.sha256(png_bytes).hexdigest()

    def touch(self, item_id):
        """Move an existing item to the top."""
        self.db.execute("UPDATE items SET used=? WHERE id=?", (time.time(), item_id))
        self.db.commit()

    def _bump_existing(self, h):
        r = self.db.execute("SELECT id FROM items WHERE hash=?", (h,)).fetchone()
        if r:
            self.touch(r[0])
            return True
        return False

    def add_text(self, text):
        h = self.text_hash(text)
        if not self._bump_existing(h):
            now = time.time()
            self.db.execute(
                "INSERT INTO items(kind, text, hash, created, used) VALUES('text', ?, ?, ?, ?)",
                (text, h, now, now),
            )
            self.db.commit()

    def has_hash(self, h):
        return self.db.execute("SELECT 1 FROM items WHERE hash=?", (h,)).fetchone() is not None

    def add_image(self, png_bytes, thumb_png_bytes):
        h = self.image_hash(png_bytes)
        if not self._bump_existing(h):
            name = h[2:34]
            img, thumb = f"{name}.png", f"{name}.thumb.png"
            for fname, data in ((img, png_bytes), (thumb, thumb_png_bytes)):
                fd = os.open(os.path.join(IMAGE_DIR, fname), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "wb") as f:
                    f.write(data)
            now = time.time()
            self.db.execute(
                "INSERT INTO items(kind, image, thumb, hash, created, used) VALUES('image', ?, ?, ?, ?, ?)",
                (img, thumb, h, now, now),
            )
            self.db.commit()

    def set_pinned(self, item_id, pinned):
        self.db.execute("UPDATE items SET pinned=? WHERE id=?", (1 if pinned else 0, item_id))
        self.db.commit()

    def _delete_rows(self, rows):
        for item_id, image, thumb in rows:
            for name in (image, thumb):
                if name:
                    try:
                        os.remove(os.path.join(IMAGE_DIR, name))
                    except FileNotFoundError:
                        pass
            self.db.execute("DELETE FROM items WHERE id=?", (item_id,))
        self.db.commit()
        if rows:
            # copy the zeroed pages into the main file and empty the write-ahead log,
            # so deleted items don't linger in history.db-wal either
            self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        return len(rows)

    def delete(self, item_id):
        return self._delete_rows(self.db.execute("SELECT id, image, thumb FROM items WHERE id=?", (item_id,)).fetchall())

    def clear_unpinned(self):
        return self._delete_rows(self.db.execute("SELECT id, image, thumb FROM items WHERE pinned=0").fetchall())

    def trim(self, limit):
        """Keep at most `limit` unpinned items. Returns how many were deleted."""
        rows = self.db.execute(
            "SELECT id, image, thumb FROM items WHERE pinned=0 ORDER BY used DESC, id DESC LIMIT -1 OFFSET ?",
            (int(limit),),
        ).fetchall()
        return self._delete_rows(rows)

    def expire(self, days):
        """Delete unpinned items not copied or used in the last `days` days (0 = keep)."""
        if days <= 0:
            return 0
        rows = self.db.execute(
            "SELECT id, image, thumb FROM items WHERE pinned=0 AND used < ?",
            (time.time() - days * 86400,),
        ).fetchall()
        return self._delete_rows(rows)

    def trim_images(self, max_total_bytes):
        """Keep the images' total size on disk under `max_total_bytes`.

        Pinned images count towards the total but are never deleted.
        """
        rows = self.db.execute(
            "SELECT id, image, thumb, pinned FROM items WHERE kind='image' "
            "ORDER BY pinned DESC, used DESC, id DESC"
        ).fetchall()
        total, doomed = 0, []
        for item_id, image, thumb, pinned in rows:
            for name in (image, thumb):
                try:
                    total += os.path.getsize(os.path.join(IMAGE_DIR, name or ""))
                except OSError:
                    pass
            if total > max_total_bytes and not pinned:
                doomed.append((item_id, image, thumb))
        return self._delete_rows(doomed)

    # ---- small key/value store (recent emoji etc.) ---------------------
    def kv_get(self, key, default=None):
        r = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(r[0]) if r else default

    def kv_set(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO kv(key, value) VALUES(?, ?)", (key, json.dumps(value)))
        self.db.commit()


def image_path(name):
    return os.path.join(IMAGE_DIR, name)
