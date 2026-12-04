#!/usr/bin/env python3
"""Install/remove the Super+V GNOME shortcut and restore GNOME's original binding.

usage: keybindings.py install <launcher-path> | uninstall
"""
import json
import os
import sys

from gi.repository import Gio

STATE = os.path.expanduser("~/.local/share/clipboard-manager/original-keybindings.json")
CUSTOM_PATH = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/"
SHELL_KEY = "toggle-message-tray"


def _settings():
    shell = Gio.Settings.new("org.gnome.shell.keybindings")
    media = Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys")
    custom = Gio.Settings.new_with_path(
        "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding", CUSTOM_PATH)
    return shell, media, custom


def install(launcher):
    shell, media, custom = _settings()
    current = list(shell.get_strv(SHELL_KEY))
    if not os.path.exists(STATE):  # remember the original only once (re-installs keep it)
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w") as f:
            json.dump({SHELL_KEY: current,
                       "user_set": shell.get_user_value(SHELL_KEY) is not None}, f)
    shell.set_strv(SHELL_KEY, [k for k in current if k.lower() != "<super>v"])

    paths = list(media.get_strv("custom-keybindings"))
    if CUSTOM_PATH not in paths:
        media.set_strv("custom-keybindings", paths + [CUSTOM_PATH])
    custom.set_string("name", "Clipboard history")
    custom.set_string("command", f"{launcher} --toggle")
    custom.set_string("binding", "<Super>v")
    Gio.Settings.sync()
    print(f"  notification tray now: {list(shell.get_strv(SHELL_KEY))}")
    print("  Super+V -> clipboard history")


def uninstall():
    shell, media, custom = _settings()
    paths = [p for p in media.get_strv("custom-keybindings") if p != CUSTOM_PATH]
    media.set_strv("custom-keybindings", paths)
    for key in ("name", "command", "binding"):
        custom.reset(key)
    try:
        with open(STATE) as f:
            state = json.load(f)
        if state.get("user_set"):
            shell.set_strv(SHELL_KEY, state[SHELL_KEY])
        else:
            shell.reset(SHELL_KEY)
        os.remove(STATE)
    except FileNotFoundError:
        shell.reset(SHELL_KEY)
    Gio.Settings.sync()
    print(f"  notification tray restored: {list(shell.get_strv(SHELL_KEY))}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "install":
        install(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "uninstall":
        uninstall()
    else:
        sys.exit(__doc__)
