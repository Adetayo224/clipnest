#!/usr/bin/env bash
# Remove the clipboard manager and restore GNOME's original Super+V binding.
#   ./uninstall.sh          keep your saved history (~/.local/share/clipboard-manager/data)
#   ./uninstall.sh --purge  also delete history and settings
set -uo pipefail

APP_ID=io.github.clipman.ClipboardManager
DEST="$HOME/.local/share/clipboard-manager"
UDEV_RULE=/etc/udev/rules.d/70-clipboard-manager-uinput.rules
PURGE=0
[ "${1:-}" = "--purge" ] && PURGE=1

step() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

step "Restoring GNOME's Super+V (notification tray)"
if [ -f "$DEST/app/keybindings.py" ]; then
    python3 "$DEST/app/keybindings.py" uninstall
else  # files already gone: do it by hand
    gsettings reset org.gnome.shell.keybindings toggle-message-tray
    P=/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/
    python3 - "$P" <<'EOF'
import sys
from gi.repository import Gio
s = Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys")
s.set_strv("custom-keybindings", [p for p in s.get_strv("custom-keybindings") if p != sys.argv[1]])
Gio.Settings.sync()
EOF
fi

step "Stopping and removing the service"
systemctl --user disable --now clipboard-manager.service 2>/dev/null
rm -f "$HOME/.config/systemd/user/clipboard-manager.service"
systemctl --user daemon-reload
systemctl --user reset-failed clipboard-manager.service 2>/dev/null

step "Removing files"
rm -f "$HOME/.local/bin/clipboard-manager" "$HOME/.local/share/applications/$APP_ID.desktop"
rm -rf "$DEST/app" "$DEST/README.md" "$DEST/uninstall.sh"
if [ $PURGE -eq 1 ]; then
    rm -rf "$DEST" "$HOME/.config/clipboard-manager"
    echo "History and settings deleted."
else
    rmdir "$DEST" 2>/dev/null || echo "Kept your history in $DEST/data (run with --purge to delete it)."
fi

if [ -f "$UDEV_RULE" ]; then
    step "Removing the uinput udev rule (needs sudo)"
    sudo rm -f "$UDEV_RULE" && sudo udevadm control --reload-rules && sudo udevadm trigger --name-match=uinput \
        || echo "Could not remove $UDEV_RULE; delete it with: sudo rm $UDEV_RULE"
fi
echo
echo "Uninstalled. (python3-evdev was left installed; remove with: sudo apt remove python3-evdev)"
