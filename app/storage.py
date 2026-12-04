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


class Storage:
    def __init__(self):
        os.makedirs(IMAGE_DIR, exist_ok=True)
        self.db = sqlite3.connect(os.path.join(DATA_DIR, "history.db"))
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

    def add_text(self, text, limit):
        h = self.text_hash(text)
        if not self._bump_existing(h):
            now = time.time()
            self.db.execute(
                "INSERT INTO items(kind, text, hash, created, used) VALUES('text', ?, ?, ?, ?)",
                (text, h, now, now),
            )
            self.db.commit()
        self.trim(limit)

    def has_hash(self, h):
        return self.db.execute("SELECT 1 FROM items WHERE hash=?", (h,)).fetchone() is not None

    def add_image(self, png_bytes, thumb_png_bytes, limit):
        h = self.image_hash(png_bytes)
        if not self._bump_existing(h):
            name = h[2:34]
            img, thumb = f"{name}.png", f"{name}.thumb.png"
            with open(os.path.join(IMAGE_DIR, img), "wb") as f:
                f.write(png_bytes)
            with open(os.path.join(IMAGE_DIR, thumb), "wb") as f:
                f.write(thumb_png_bytes)
            now = time.time()
            self.db.execute(
                "INSERT INTO items(kind, image, thumb, hash, created, used) VALUES('image', ?, ?, ?, ?, ?)",
                (img, thumb, h, now, now),
            )
            self.db.commit()
        self.trim(limit)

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

    def delete(self, item_id):
        self._delete_rows(self.db.execute("SELECT id, image, thumb FROM items WHERE id=?", (item_id,)).fetchall())

    def clear_unpinned(self):
        self._delete_rows(self.db.execute("SELECT id, image, thumb FROM items WHERE pinned=0").fetchall())

    def trim(self, limit):
        rows = self.db.execute(
            "SELECT id, image, thumb FROM items WHERE pinned=0 ORDER BY used DESC, id DESC LIMIT -1 OFFSET ?",
            (int(limit),),
        ).fetchall()
        if rows:
            self._delete_rows(rows)

    # ---- small key/value store (recent emoji etc.) ---------------------
    def kv_get(self, key, default=None):
        r = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(r[0]) if r else default

    def kv_set(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO kv(key, value) VALUES(?, ?)", (key, json.dumps(value)))
        self.db.commit()


def image_path(name):
    return os.path.join(IMAGE_DIR, name)
