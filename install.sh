#!/usr/bin/env bash
# Install the Win+V style clipboard manager for the current user (Ubuntu 24.04, GNOME).
#   ./install.sh                  asks whether to enable automatic pasting
#   ./install.sh --auto-paste     enable it without asking
#   ./install.sh --no-auto-paste  don't (items are copied; you press Ctrl+V yourself)
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ID=io.github.clipman.ClipboardManager
DEST="$HOME/.local/share/clipboard-manager"
BIN_DIR="$HOME/.local/bin"
LAUNCHER="$BIN_DIR/clipboard-manager"
UNIT_DIR="$HOME/.config/systemd/user"
DESKTOP="$HOME/.local/share/applications/$APP_ID.desktop"
UDEV_RULE=/etc/udev/rules.d/70-clipboard-manager-uinput.rules
PKGS=(python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libx11-6)

step() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

if [ "$(id -u)" -eq 0 ]; then
    echo "Run this as your normal user (it uses sudo only where needed)." >&2
    exit 1
fi

AUTO_PASTE=ask
case "${1:-}" in
    --auto-paste)    AUTO_PASTE=yes ;;
    --no-auto-paste) AUTO_PASTE=no ;;
    "") ;;
    *) echo "usage: $0 [--auto-paste|--no-auto-paste]" >&2; exit 2 ;;
esac
if [ "$AUTO_PASTE" = ask ]; then
    if [ -t 0 ]; then
        cat <<'MSG'

Automatic pasting
  To paste the item you pick into the window you were typing in, ClipNest needs
  a virtual keyboard (/dev/uinput). Enabling it lets ANY program running as you
  type simulated keystrokes into any window, not just ClipNest.
  Without it, the item is copied and you press Ctrl+V yourself.
MSG
        read -r -p "Enable automatic pasting? [y/N] " reply
        case "$reply" in [yY]*) AUTO_PASTE=yes ;; *) AUTO_PASTE=no ;; esac
    else
        AUTO_PASTE=no  # never widen access without someone saying yes
    fi
fi
[ "$AUTO_PASTE" = yes ] && PKGS+=(python3-evdev)

# --------------------------------------------------------------- 1. packages
step "Checking system packages"
missing=()
for p in "${PKGS[@]}"; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || missing+=("$p")
done
if [ ${#missing[@]} -gt 0 ]; then
    echo "Installing: ${missing[*]}"
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
else
    echo "All packages already installed."
fi

# --------------------------------------------- 2. uinput access for auto-paste
if [ "$AUTO_PASTE" = yes ]; then
    step "Allowing your login session to use /dev/uinput (for automatic pasting)"
    RULE='KERNEL=="uinput", SUBSYSTEM=="misc", TAG+="uaccess", OPTIONS+="static_node=uinput"'
    if [ "$(cat "$UDEV_RULE" 2>/dev/null)" != "$RULE" ]; then
        echo "$RULE" | sudo tee "$UDEV_RULE" >/dev/null
        sudo udevadm control --reload-rules
        sudo udevadm trigger --name-match=uinput
        sleep 1
    fi
    if [ -r /dev/uinput ] && [ -w /dev/uinput ]; then
        echo "/dev/uinput is accessible."
    else
        echo "WARNING: /dev/uinput is not accessible yet; log out and back in."
        echo "         Until then items are copied and you press Ctrl+V yourself."
    fi
else
    step "Automatic pasting: off (items are copied; press Ctrl+V to paste)"
    if [ -f "$UDEV_RULE" ]; then
        echo "Removing the /dev/uinput access an earlier install added (needs sudo)."
        sudo rm -f "$UDEV_RULE"
        sudo udevadm control --reload-rules
        sudo udevadm trigger --name-match=uinput
        echo "Log out and back in for this to take full effect."
    fi
    echo "To turn it on later, run: ./install.sh --auto-paste"
fi

# ------------------------------------------------------------------ 3. files
step "Installing files to $DEST"
mkdir -p "$DEST" "$BIN_DIR" "$UNIT_DIR" "$(dirname "$DESKTOP")"
rm -rf "$DEST/app"
cp -r "$SRC/app" "$DEST/app"
find "$DEST/app" -name '__pycache__' -prune -exec rm -rf {} +
cp "$SRC/README.md" "$SRC/uninstall.sh" "$DEST/"
chmod +x "$DEST/uninstall.sh"
install -m 755 "$SRC/clipboard-manager" "$LAUNCHER"
install -m 644 "$SRC/clipboard-manager.service" "$UNIT_DIR/clipboard-manager.service"

cat > "$DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Name=Clipboard History
GenericName=Clipboard Manager
Comment=Clipboard history, emoji and symbols (Super+V)
Exec=$LAUNCHER --show
Icon=edit-paste
Terminal=false
Categories=Utility;GTK;
Keywords=clipboard;history;paste;emoji;symbols;
StartupNotify=false
Actions=settings;

[Desktop Action settings]
Name=Settings
Exec=$LAUNCHER --settings
EOF
update-desktop-database "$(dirname "$DESKTOP")" 2>/dev/null || true

# --------------------------------------------------------------- 4. service
step "Enabling the background service (starts at login, restarts on crash)"
systemctl --user daemon-reload
systemctl --user enable clipboard-manager.service
systemctl --user restart clipboard-manager.service

# -------------------------------------------------------------- 5. Super+V
step "Binding Super+V"
python3 "$DEST/app/keybindings.py" install "$LAUNCHER"

sleep 1
if systemctl --user is-active --quiet clipboard-manager.service; then
    step "Done! Press Super+V to open your clipboard history."
else
    echo "The service did not start; see: journalctl --user -u clipboard-manager -n 50" >&2
    exit 1
fi
