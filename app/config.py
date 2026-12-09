"""User settings, stored as JSON in ~/.config/clipboard-manager/config.json."""
import json
import os

CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), "clipboard-manager")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
DATA_DIR = os.path.join(os.environ.get("XDG_DATA_HOME", os.path.expanduser("~/.local/share")), "clipboard-manager", "data")

DEFAULTS = {
    "history_limit": 100,      # max number of unpinned items kept
    "paused": False,           # when true, nothing new is recorded
    "auto_paste": True,        # paste into the previous window after choosing an item
    "paste_keys": "ctrl+v",    # ctrl+v | ctrl+shift+v | shift+insert
    "max_text_bytes": 1048576, # texts larger than this are not stored
    "max_image_bytes": 20971520,   # images (as PNG) larger than this are not stored
    "max_image_storage_mb": 500,   # total disk space for images; oldest unpinned go first
    "expire_days": 0,          # forget unpinned items not used for this many days (0 = never)
    "popup_position": None,    # [x, y] where the user last dragged the popup, or None = centre
}


class Config:
    def __init__(self):
        self.data = dict(DEFAULTS)
        self.load()

    def load(self):
        try:
            with open(CONFIG_FILE) as f:
                self.data.update(json.load(f))
        except FileNotFoundError:
            self.save()
        except (OSError, ValueError) as e:
            print(f"config: could not read {CONFIG_FILE}: {e}", flush=True)
        for key, low in (("history_limit", 1), ("max_text_bytes", 1), ("max_image_bytes", 1),
                         ("max_image_storage_mb", 1), ("expire_days", 0)):
            try:
                self.data[key] = max(low, int(self.data[key]))
            except (TypeError, ValueError):
                self.data[key] = DEFAULTS[key]

    def save(self):
        os.makedirs(CONFIG_DIR, mode=0o700, exist_ok=True)
        os.chmod(CONFIG_DIR, 0o700)
        tmp = CONFIG_FILE + ".tmp"
        # private to the user: the file reveals e.g. whether history is paused
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            os.fchmod(f.fileno(), 0o600)  # in case a stale .tmp file was left behind
            json.dump(self.data, f, indent=2)
            f.write("\n")
        os.replace(tmp, CONFIG_FILE)

    def __getitem__(self, key):
        return self.data.get(key, DEFAULTS.get(key))

    def __setitem__(self, key, value):
        self.data[key] = value
        self.save()
