<div align="center">

# ClipNest

**A Windows 11 style clipboard history for Linux. Press `Super + V` and paste anything you copied earlier.**

Keeps a history of text and images, with built-in emoji and symbol pickers. Similar to CopyQ, but simple and native to GNOME.

![ClipNest screenshots](docs/screenshots/overview.png)

</div>

---

## Features

- **Clipboard history**: every text and image you copy is saved, including Print Screen screenshots.
- **Super + V popup**: opens a small window. Pick an item and it is **pasted straight into the app you were typing in**.
- **Move it anywhere**: drag the popup out of the way. It remembers where you put it.
- **Pin favourites**: pinned items stay at the top and are never deleted automatically.
- **Search**: just start typing to filter your history.
- **Emoji and symbols**: pick from tabs. Your clipboard is restored afterwards.
- **Private by design**: everything stays on your computer, readable only by you. Deleted items are wiped from the database, and you can have old items forgotten automatically. Passwords that a password manager marks as secret are skipped **when the desktop passes that mark along**; GNOME on Wayland currently doesn't, so **pause history before copying passwords** (see [Privacy](#privacy)).
- **Lightweight**: one small Python/GTK4 background service. It starts when you log in and restarts itself if it crashes.
- **No duplicates**: copying the same thing again moves it to the top.

## Requirements

| | |
|---|---|
| **Distro** | Ubuntu 24.04 or newer, Debian 13, or a distro based on them that uses `apt` (Linux Mint 22, Zorin OS 18, Pop!_OS 24.04…) |
| **Desktop** | **GNOME** (Wayland or X11). The `Super + V` shortcut is set up automatically for GNOME. |
| **Needs** | Python 3, GTK 4.12+, libadwaita 1.4+. The installer installs these for you. |

> On other desktops (KDE, XFCE…), the app still runs, but you have to add the `Super + V` shortcut yourself ([see below](#other-desktops-kde-xfce)).

---

## Installation (step by step)

### Step 1: Open a terminal

Press **`Ctrl + Alt + T`**, or search for **Terminal** in your apps menu.

### Step 2: Install git (skip if you already have it)

```bash
sudo apt update
sudo apt install -y git
```

Type your password when asked. Nothing shows on screen while you type it; that is normal.

### Step 3: Download ClipNest

```bash
git clone https://github.com/Adetayo224/clipnest.git
cd clipnest
```

### Step 4: Run the installer

```bash
./install.sh
```

The installer will:

1. Ask whether to enable **automatic pasting** (see the note below).
2. Install the packages it needs (`python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`, plus `python3-evdev` for auto-paste). This asks for your password.
3. If you said yes to auto-paste: allow it with a small `udev` rule for `/dev/uinput`.
4. Copy the app to `~/.local/share/clipboard-manager/`.
5. Start a background service that runs every time you log in.
6. Bind **`Super + V`** to the clipboard popup.

> **About automatic pasting:** to paste into the window you were using, ClipNest needs a virtual keyboard (`/dev/uinput`). Allowing that lets **any** program running as you simulate key presses in any window, not only ClipNest. If you say no, picking an item copies it and you press `Ctrl + V` yourself. You can change your mind later with `./install.sh --auto-paste` or `./install.sh --no-auto-paste`.

When it finishes you will see:

```
==> Done! Press Super+V to open your clipboard history.
```

### Step 5: Log out and back in (recommended)

If you enabled automatic pasting, this makes sure it works. Until you do, ClipNest copies the item and shows a *"Copied, press Ctrl+V"* notification instead.

### Step 6: Try it

1. Copy a few things (`Ctrl + C`).
2. Press **`Super + V`** (the **Windows key** + **V**).
3. Click an item, or move with the arrow keys and press **Enter**. It is pasted where your cursor was.

You can also open it from your apps menu: search for **Clipboard History**.

> **Tip:** you can delete the downloaded `clipnest` folder after installing. The app has been copied to your home folder.

---

## How to use

| Action | How |
|---|---|
| Open / close | **Super + V** (or *Clipboard History* in the apps menu) |
| Move the popup | click and drag it anywhere (the bar at the top, empty space or an item). It opens in the same place next time. |
| Move between items | **↑ / ↓** |
| Paste an item | **Enter** or click it |
| Delete an item | **Delete** key or the trash button |
| Clear history | **Clear all**, then click again within 4 seconds to confirm (pinned items stay) |
| Pin / unpin | pin button or **Ctrl + P** |
| Search | just start typing |
| Close | **Esc** or click outside |
| Emoji / symbols | the **Emoji** and **Symbols** tabs |
| Settings | the gear button |

<p align="center">
  <img src="docs/screenshots/clipboard.png" width="250" alt="Clipboard history">
  &nbsp;
  <img src="docs/screenshots/emoji.png" width="250" alt="Emoji picker">
  &nbsp;
  <img src="docs/screenshots/settings.png" width="250" alt="Settings">
</p>

### Settings

Click the gear button in the popup to:

- **Pause history**: stop recording for a while (e.g. when copying sensitive data).
- **Paste automatically**: turn auto-paste on or off.
- **Paste with**: `Ctrl+V` (default), `Ctrl+Shift+V` (best if you mostly paste into **terminals**) or `Shift+Insert`.
- **History limit**: how many items to keep (default 100; pinned items don't count). If you lower it, the extra items are removed when the popup closes.
- **Forget after (days)**: delete items you haven't used for this many days (default 0 = never; pinned items are kept).
- **Position**: click **Center** to put the popup back in the middle of the screen after you have moved it.

### Command line

```bash
clipboard-manager --show       # open the popup
clipboard-manager --toggle     # open/close the popup
clipboard-manager --settings   # open settings
clipboard-manager --status     # is the background service running?
clipboard-manager --restart    # restart the service
clipboard-manager --log        # show recent log messages
```

If `clipboard-manager` is "not found", run `~/.local/bin/clipboard-manager` instead, or log out and back in.

---

## Updating

```bash
cd clipnest            # the folder you cloned (clone it again if you deleted it)
git pull
./install.sh
```

Your history and settings are kept.

## Uninstalling

```bash
~/.local/share/clipboard-manager/uninstall.sh            # remove the app, keep your history
~/.local/share/clipboard-manager/uninstall.sh --purge    # remove everything, including history
```

This stops the service, removes the app, and gives `Super + V` back to GNOME.

---

## Other desktops (KDE, XFCE…)

The installer's package and service steps work anywhere `apt` and `systemd` are available, but the automatic `Super + V` binding is GNOME-only. On other desktops, open your system's **Keyboard Shortcuts** settings and add a custom shortcut:

- **Command:** `~/.local/bin/clipboard-manager --toggle`
- **Shortcut:** `Super + V`

## Troubleshooting

<details>
<summary><b>Super + V does nothing</b></summary>

```bash
clipboard-manager --status
clipboard-manager --restart
```

Then check **Settings → Keyboard → Keyboard Shortcuts → Custom Shortcuts** for a *Clipboard history* entry. If it is missing, run `./install.sh` again.
</details>

<details>
<summary><b>Items are copied but not pasted automatically</b></summary>

Log out and back in once after installing. Open Settings (gear button) and check **Auto-paste status**. It should say *"Working"*.
</details>

<details>
<summary><b>Pasting into the terminal doesn't work</b></summary>

Terminals use `Ctrl + Shift + V`. Change **Paste with** in Settings.
</details>

<details>
<summary><b>Something else is wrong</b></summary>

```bash
clipboard-manager --log
```

Open an [issue](https://github.com/Adetayo224/clipnest/issues) and include the output.
</details>

---

## Where things are stored

| What | Path |
|---|---|
| App | `~/.local/share/clipboard-manager/app/` |
| History database | `~/.local/share/clipboard-manager/data/history.db` |
| Saved images | `~/.local/share/clipboard-manager/data/images/` |
| Settings | `~/.config/clipboard-manager/config.json` |
| Background service | `~/.config/systemd/user/clipboard-manager.service` |

Only your user can read these folders and files. Settings that have no switch in the popup can be changed in `config.json` (restart with `clipboard-manager --restart` afterwards):

| Key | Default | Meaning |
|---|---|---|
| `max_text_bytes` | 1048576 (1 MiB) | longer texts are not saved |
| `max_image_bytes` | 20971520 (20 MiB) | larger images (as PNG) are not saved |
| `max_image_storage_mb` | 500 | total space for images; the oldest unpinned images are removed first |

## Privacy

- Your history never leaves your computer. The data and settings folders are readable only by you (`700`/`600`).
- Deleted items are overwritten in the database (`secure_delete`), not just unlinked. Image files are deleted normally; on SSDs nothing can guarantee they are physically erased.
- **Passwords:** KeePassXC and some other password managers mark copied passwords as secret, and ClipNest skips anything marked this way. On **GNOME Wayland** the compositor strips that mark before ClipNest sees it (checked on Ubuntu 24.04), so **pause history** in Settings before copying passwords (the **Resume** button turns it back on), or delete them afterwards with the **Delete** key.
- Set **Forget after (days)** so old items don't pile up.

## How it works (for the curious)

- GNOME on Wayland doesn't let background apps watch the clipboard, so ClipNest runs as an XWayland client (`GDK_BACKEND=x11`). GNOME mirrors the clipboard between Wayland and X11 both ways.
- Wayland apps can't type into other windows, so for auto-paste ClipNest opens a virtual keyboard on `/dev/uinput` (via `python3-evdev`) and presses `Ctrl+V` after the popup closes. Your login session gets access through a `udev` `uaccess` rule.
- Built with Python, GTK 4, libadwaita and SQLite.

## Contributing

Issues and pull requests are welcome! Fork the repo, make your change, and open a PR.

## License

[MIT](LICENSE): free to use, modify and share.
