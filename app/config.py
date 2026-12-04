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
        try:
            self.data["history_limit"] = max(1, int(self.data["history_limit"]))
        except (TypeError, ValueError):
            self.data["history_limit"] = DEFAULTS["history_limit"]

    def save(self):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        tmp = CONFIG_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.data, f, indent=2)
            f.write("\n")
        os.replace(tmp, CONFIG_FILE)

    def __getitem__(self, key):
        return self.data.get(key, DEFAULTS.get(key))

    def __setitem__(self, key, value):
        self.data[key] = value
        self.save()
