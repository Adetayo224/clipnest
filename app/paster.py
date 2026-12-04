"""Synthesises the paste shortcut through a persistent uinput virtual keyboard.

On GNOME Wayland no regular app may inject keys into other windows, so we use
the kernel's uinput device (made accessible to the logged-in user by a udev
'uaccess' rule installed by install.sh). The device is created once and kept
open, so the compositor already knows it when we need it -- this avoids the
dropped-keystroke problem that per-call tools such as ydotool 0.1.x have.
"""
import time

try:
    from evdev import UInput, ecodes as e
except ImportError:  # python3-evdev not installed
    UInput = None

COMBOS = {
    "ctrl+v": ["KEY_LEFTCTRL", "KEY_V"],
    "ctrl+shift+v": ["KEY_LEFTCTRL", "KEY_LEFTSHIFT", "KEY_V"],
    "shift+insert": ["KEY_LEFTSHIFT", "KEY_INSERT"],
}


class Paster:
    def __init__(self):
        self.device = None
        self.error = None
        self._open()

    def _open(self):
        if UInput is None:
            self.error = "python3-evdev is not installed"
            return
        keys = sorted({getattr(e, k) for combo in COMBOS.values() for k in combo})
        try:
            self.device = UInput({e.EV_KEY: keys}, name="clipboard-manager virtual keyboard")
            self.error = None
        except Exception as ex:  # PermissionError on /dev/uinput, missing module, ...
            self.device = None
            self.error = f"cannot open /dev/uinput: {ex}"

    @property
    def available(self):
        if self.device is None:
            self._open()  # permissions may have been fixed since start-up
        return self.device is not None

    def paste(self, combo="ctrl+v"):
        if not self.available:
            return False
        codes = [getattr(e, k) for k in COMBOS.get(combo, COMBOS["ctrl+v"])]
        try:
            for c in codes:
                self.device.write(e.EV_KEY, c, 1)
                self.device.syn()
                time.sleep(0.012)
            for c in reversed(codes):
                self.device.write(e.EV_KEY, c, 0)
                self.device.syn()
                time.sleep(0.012)
            return True
        except OSError as ex:
            self.error = str(ex)
            self.device = None
            return False
