#!/usr/bin/env python3
"""Clipboard Manager daemon: watches the clipboard and shows the Win+V popup.

Runs as one long-lived process (systemd user service). It deliberately uses
GTK's X11 backend through XWayland: on GNOME Wayland only X11 clients may
observe clipboard changes while unfocused, and Mutter mirrors the clipboard
between Wayland and X11 in both directions.

The popup is shown by activating the 'toggle' action over D-Bus
(see the `clipboard-manager` launcher script).
"""
import os
import signal
import sys

os.environ["GDK_BACKEND"] = "x11"
os.umask(0o077)  # everything we write (history, images, settings) is private to the user
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Adw, Gdk, GdkPixbuf, Gio, GLib, GObject  # noqa: E402

from config import Config  # noqa: E402
from paster import Paster  # noqa: E402
from storage import Storage, image_path  # noqa: E402

APP_ID = "io.github.clipman.ClipboardManager"
# MIME types password managers (KeePassXC, Bitwarden, 1Password, ...) use to flag secrets
SENSITIVE_MIMES = {"x-kde-passwordmanagerhint", "application/x-nspasteboard-concealed-type",
                   "org.nspasteboard.concealedtype"}
TEXT_MIMES = ("text/plain", "UTF8_STRING", "STRING", "TEXT", "COMPOUND_TEXT")
PASTE_DELAY_MS = 220     # time for GNOME to give focus back to the previous window
RESTORE_DELAY_MS = 1500  # after inserting an emoji, put the previous clipboard back
LIMITS_INTERVAL_S = 3600  # also apply the "forget after N days" setting while running


def log(*a):
    print(*a, flush=True)


class ClipboardManager(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.window = None
        self._pending = 0
        for name, cb in (("toggle", self.on_toggle), ("show", self.on_show),
                         ("settings", self.on_settings), ("quit", lambda *_: self.quit())):
            act = Gio.SimpleAction.new(name, None)
            act.connect("activate", cb)
            self.add_action(act)

    # ------------------------------------------------------------- lifecycle
    def do_startup(self):
        Adw.Application.do_startup(self)
        self.hold()  # stay alive with no windows (daemon)
        self.config = Config()
        self.storage = Storage()
        self.enforce_limits()
        GLib.timeout_add_seconds(LIMITS_INTERVAL_S, lambda: (self.enforce_limits(), True)[1])
        self.paster = Paster()
        log(f"clipboard-manager started; auto-paste: "
            f"{'ready' if self.paster.available else self.paster.error}")
        self.clipboard = Gdk.Display.get_default().get_clipboard()
        self.clipboard.connect("changed", self.on_clipboard_changed)
        self._restore_on_start()
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, self._sigterm)
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGINT, self._sigterm)
        from ui import PopupWindow
        self.window = PopupWindow(self)  # built up front so Super+V is instant

    def _sigterm(self):
        self.quit()
        return GLib.SOURCE_REMOVE

    def do_command_line(self, cmdline):
        args = cmdline.get_arguments()[1:]
        if "--show" in args or "--toggle" in args:
            self.on_toggle()
        elif "--settings" in args:
            self.on_settings()
        elif "--quit" in args:
            self.quit()
        return 0

    def _restore_on_start(self):
        """After a restart/reboot, if the clipboard is empty, offer the newest item again."""
        fmts = self.clipboard.get_formats()
        if not fmts.get_mime_types():
            latest = self.storage.latest()
            if latest:
                self.set_clipboard(latest)

    # ----------------------------------------------------------- watching
    def on_clipboard_changed(self, clipboard):
        if clipboard.is_local():
            return  # we set it ourselves (restoring an item / inserting an emoji)
        self._pending += 1
        token = self._pending
        # debounce: some apps announce the selection several times in a row
        GLib.timeout_add(120, self._read_clipboard, token)

    def _read_clipboard(self, token):
        if token != self._pending:
            return False
        cb = self.clipboard
        if cb.is_local() or self.config["paused"]:
            return False
        mimes = list(cb.get_formats().get_mime_types() or [])
        lower = {m.lower() for m in mimes}
        if lower & SENSITIVE_MIMES:
            log("skipped item marked as sensitive by a password manager")
            return False
        has_text = any(m.startswith(TEXT_MIMES) for m in mimes)
        has_image = any(m.startswith("image/") for m in mimes)
        if has_image and not has_text:
            cb.read_texture_async(None, self._got_texture, token)
        elif has_text:
            cb.read_text_async(None, self._got_text, token)
        return False

    def _got_text(self, cb, result, token):
        try:
            text = cb.read_text_finish(result)
        except GLib.Error as e:
            log("read text failed:", e.message)
            return
        if token != self._pending or not text or not text.strip():
            return
        if len(text.encode("utf-8", "surrogatepass")) > self.config["max_text_bytes"]:
            log("skipped very large text")
            return
        self.storage.add_text(text)
        self.enforce_limits()
        self._changed()

    def _got_texture(self, cb, result, token):
        try:
            texture = cb.read_texture_finish(result)
        except GLib.Error as e:
            log("read image failed:", e.message)
            return
        if token != self._pending or texture is None:
            return
        png = texture.save_to_png_bytes().get_data()
        if len(png) > self.config["max_image_bytes"]:
            log(f"skipped very large image ({len(png) // 1048576} MiB)")
            return
        if self.storage.has_hash(Storage.image_hash(png)):
            self.storage.add_image(png, b"")  # just bumps it
        else:
            loader = GdkPixbuf.PixbufLoader.new_with_type("png")
            loader.write(png)
            loader.close()
            pb = loader.get_pixbuf()
            w, h = pb.get_width(), pb.get_height()
            scale = min(1.0, 640 / w, 192 / h)
            thumb = pb.scale_simple(max(1, int(w * scale)), max(1, int(h * scale)),
                                    GdkPixbuf.InterpType.BILINEAR)
            ok, buf = thumb.save_to_bufferv("png", [], [])
            self.storage.add_image(png, bytes(buf))
        self.enforce_limits()
        self._changed()

    def _changed(self):
        if self.window:
            self.window.dirty = True
            if self.window.get_visible():
                self.window.rebuild()

    # ------------------------------------------------------------- actions
    def on_toggle(self, *_):
        if self.window.get_visible():
            self.window.set_visible(False)
        else:
            self.window.popup()

    def on_show(self, *_):
        self.window.popup()

    def on_settings(self, *_):
        self.window.popup()
        self.window.show_page("settings")

    def set_config(self, key, value):
        # Limits are not applied here: stepping the History limit down and back up
        # in Settings must not delete anything. They apply when the popup closes.
        if self.config[key] != value:
            self.config[key] = value

    def enforce_limits(self):
        cfg = self.config
        removed = (self.storage.trim(cfg["history_limit"])
                   + self.storage.expire(cfg["expire_days"])
                   + self.storage.trim_images(cfg["max_image_storage_mb"] * 1048576))
        if removed:
            log(f"removed {removed} old item(s) to stay within the limits")
            if self.window:
                self.window.dirty = True

    def set_paused(self, paused):
        self.set_config("paused", bool(paused))
        if self.window:  # None while the window is still being built at start-up
            self.window.sync_settings()

    def set_clipboard(self, item):
        if item.kind == "text":
            self.clipboard.set(item.text)
        else:
            texture = Gdk.Texture.new_from_filename(image_path(item.image))
            value = GObject.Value(Gdk.Texture, texture)
            self.clipboard.set_content(Gdk.ContentProvider.new_for_value(value))

    def paste_item(self, item):
        self.set_clipboard(item)
        self.storage.touch(item.id)
        self.window.dirty = True
        self.window.set_visible(False)
        self._paste_or_notify()

    def insert_char(self, ch, from_emoji=False):
        if from_emoji:
            recent = [c for c in self.storage.kv_get("recent_emoji", []) if c != ch]
            self.storage.kv_set("recent_emoji", ([ch] + recent)[:16])
            self.window.refresh_recent_emoji()
        self.window.set_visible(False)
        self._snapshot_clipboard(lambda saved: self._insert_now(ch, saved))

    def _insert_now(self, ch, saved):
        self.clipboard.set(ch)
        inserted = self.clipboard.get_content()
        if self._paste_or_notify() and saved is not None:
            # Like Windows, inserting an emoji/symbol should not replace your clipboard.
            def restore():
                # only if nothing else was copied in the meantime
                if self.clipboard.get_content() == inserted:
                    self.clipboard.set_content(saved)
                return False
            GLib.timeout_add(RESTORE_DELAY_MS, restore)

    def _snapshot_clipboard(self, done):
        """Call done(provider) with a copy of what is on the clipboard right now, or None.

        This is the real clipboard, not the newest history item: it may hold something
        that was never saved (a password, or anything copied while history was paused).
        """
        cb = self.clipboard
        if cb.is_local():
            done(cb.get_content())  # we put it there; reuse it as is
            return
        mimes = list(cb.get_formats().get_mime_types() or [])
        marks = [m for m in mimes if m.lower() in SENSITIVE_MIMES]

        def finish(provider):
            if provider is not None and marks:
                # keep the password manager's "don't save this" flag on the restored copy
                flags = [Gdk.ContentProvider.new_for_bytes(m, GLib.Bytes.new(b"secret"))
                         for m in marks]
                provider = Gdk.ContentProvider.new_union([provider] + flags)
            done(provider)

        def got_text(source, result, *_):
            try:
                text = source.read_text_finish(result)
            except GLib.Error as e:
                log("could not save the clipboard before inserting:", e.message)
                text = None
            finish(Gdk.ContentProvider.new_for_value(GObject.Value(GObject.TYPE_STRING, text))
                   if text is not None else None)

        def got_texture(source, result, *_):
            try:
                texture = source.read_texture_finish(result)
            except GLib.Error as e:
                log("could not save the clipboard before inserting:", e.message)
                texture = None
            finish(Gdk.ContentProvider.new_for_value(GObject.Value(Gdk.Texture, texture))
                   if texture is not None else None)

        if any(m.startswith(TEXT_MIMES) for m in mimes):
            cb.read_text_async(None, got_text)
        elif any(m.startswith("image/") for m in mimes):
            cb.read_texture_async(None, got_texture)
        else:
            done(None)  # empty, or something we can't copy back (e.g. files)

    def _paste_or_notify(self):
        if not self.config["auto_paste"]:
            return False
        if not self.paster.available:
            self._notify_copied()
            return False

        def do_paste():
            if not self.paster.paste(self.config["paste_keys"]):
                self._notify_copied()
            return False

        GLib.timeout_add(PASTE_DELAY_MS, do_paste)
        return True

    def _notify_copied(self):
        n = Gio.Notification.new("Copied")
        n.set_body("Press Ctrl+V to paste")
        n.set_priority(Gio.NotificationPriority.HIGH)
        self.send_notification("copied", n)
        GLib.timeout_add_seconds(3, lambda: (self.withdraw_notification("copied"), False)[1])


def main():
    return ClipboardManager().run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
