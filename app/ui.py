"""The Win+V style popup: Clipboard / Emoji / Symbols tabs plus a settings page."""
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

from emoji_data import EMOJI_CATEGORIES, SYMBOL_GROUPS  # noqa: E402
from storage import image_path  # noqa: E402

CSS = """
window.clipman, window.clipman > contents { border-radius: 14px; }
.tabbar { padding: 8px 8px 4px 8px; }
.tab { border-radius: 8px; padding: 4px 12px; min-height: 30px; font-weight: 600; }
.tab:checked { background: alpha(@accent_bg_color, 0.16); color: @accent_color;
               box-shadow: inset 0 -2px @accent_color; }
.section-title { font-weight: 700; font-size: 0.9em; opacity: 0.75; margin: 10px 12px 4px 12px; }
list.clip-list { background: none; }
list.clip-list > row { padding: 3px 8px; background: none; outline: none; }
list.clip-list > row .clip-card { padding: 8px 6px 8px 12px; border-radius: 10px;
               background: alpha(currentColor, 0.06); }
list.clip-list > row:hover .clip-card { background: alpha(currentColor, 0.10); }
list.clip-list > row:selected .clip-card { background: alpha(@accent_bg_color, 0.22);
               box-shadow: inset 0 0 0 2px alpha(@accent_color, 0.75); }
.clip-card label.preview { font-size: 0.95em; }
.clip-card picture { border-radius: 6px; }
.clip-card button { min-width: 28px; min-height: 28px; padding: 0; }
.pin-on { color: @accent_color; }
.emoji-btn { font-size: 21px; min-width: 40px; min-height: 40px; padding: 0; border-radius: 8px; }
.symbol-btn { font-size: 17px; min-width: 40px; min-height: 38px; padding: 0; border-radius: 8px; }
.keys button { padding: 2px 6px; font-size: 0.9em; }
.cat-btn { font-size: 16px; min-width: 32px; min-height: 30px; padding: 0 2px; }
flowbox { background: none; }
flowbox > flowboxchild { padding: 0; }
.grip { min-width: 36px; min-height: 4px; border-radius: 2px; margin-top: 6px;
        background: alpha(currentColor, 0.25); }
"""

WIDTH, HEIGHT = 380, 520


def _flowbox():
    fb = Gtk.FlowBox(
        selection_mode=Gtk.SelectionMode.NONE,
        homogeneous=True,
        min_children_per_line=8,
        max_children_per_line=8,
        column_spacing=2,
        row_spacing=2,
        margin_start=8,
        margin_end=8,
    )
    return fb


class ClipRow(Gtk.ListBoxRow):
    def __init__(self, win, item):
        super().__init__()
        self.item = item
        self.search_text = (item.text or "").lower() if item.kind == "text" else None
        card = Gtk.Box(spacing=6, css_classes=["clip-card"])
        if item.kind == "text":
            lines = item.text[:2000].replace("\t", "    ").strip("\n").split("\n")
            text = "\n".join(lines[:3]) + ("…" if len(lines) > 3 else "")
            if not text.strip():
                text = "(whitespace)"
            content = Gtk.Label(
                label=text, xalign=0, yalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                lines=3, ellipsize=Pango.EllipsizeMode.END, max_width_chars=36, hexpand=True,
                css_classes=["preview"],
            )
        else:
            content = Gtk.Picture.new_for_filename(image_path(item.thumb))
            content.set_content_fit(Gtk.ContentFit.CONTAIN)
            content.set_can_shrink(True)
            content.set_size_request(-1, 96)
            content.set_hexpand(True)
            content.set_halign(Gtk.Align.START)
        card.append(content)

        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.START)
        pin = Gtk.Button(icon_name="view-pin-symbolic", css_classes=["flat", "circular"],
                         tooltip_text="Unpin" if item.pinned else "Pin", focusable=False)
        if item.pinned:
            pin.add_css_class("pin-on")
        pin.connect("clicked", lambda *_: win.toggle_pin(self))
        delete = Gtk.Button(icon_name="user-trash-symbolic", css_classes=["flat", "circular"],
                            tooltip_text="Delete", focusable=False)
        delete.connect("clicked", lambda *_: win.delete_row(self))
        side.append(pin)
        side.append(delete)
        card.append(side)
        self.set_child(card)


class PopupWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Clipboard", default_width=WIDTH,
                         default_height=HEIGHT, resizable=False, hide_on_close=True)
        self.app = app
        self.add_css_class("clipman")
        self.dirty = True
        self._clear_timer = 0  # set while "Clear all" waits for a second click

        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        # Press and drag anywhere that isn't a button or text field to move the popup.
        # Plain clicks still work as before; only a drag moves the window.
        self.set_content(Gtk.WindowHandle(child=root))
        root.append(Gtk.Box(css_classes=["grip"], halign=Gtk.Align.CENTER,
                            tooltip_text="Drag to move"))
        self._placed = None  # where we last put the window, to notice when it was dragged

        # --- tab bar ---------------------------------------------------
        bar = Gtk.Box(spacing=4, css_classes=["tabbar"])
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                               transition_duration=120, vexpand=True)
        self.tabs = {}
        group = None
        for name, label, icon in (("clipboard", "Clipboard", "edit-paste-symbolic"),
                                  ("emoji", "Emoji", "face-smile-symbolic"),
                                  ("symbols", "Symbols", None)):
            box = Gtk.Box(spacing=6)
            if icon:
                box.append(Gtk.Image(icon_name=icon))
            else:
                box.append(Gtk.Label(label="Ω"))
            box.append(Gtk.Label(label=label))
            btn = Gtk.ToggleButton(child=box, css_classes=["flat", "tab"], focusable=False)
            if group:
                btn.set_group(group)
            group = group or btn
            btn.connect("toggled", self._on_tab_toggled, name)
            bar.append(btn)
            self.tabs[name] = btn
        bar.append(Gtk.Box(hexpand=True))
        gear = Gtk.Button(icon_name="emblem-system-symbolic", css_classes=["flat", "circular"],
                          tooltip_text="Settings", focusable=False)
        gear.connect("clicked", lambda *_: self.show_page("settings"))
        bar.append(gear)
        root.append(bar)

        self.banner = Adw.Banner(title="Clipboard history is paused", button_label="Resume")
        self.banner.connect("button-clicked", lambda *_: self.app.set_paused(False))
        root.append(self.banner)
        root.append(self.stack)

        self.stack.add_named(self._build_clipboard_page(), "clipboard")
        self.stack.add_named(self._build_emoji_page(), "emoji")
        self.stack.add_named(self._build_symbols_page(), "symbols")
        self.stack.add_named(self._build_settings_page(), "settings")

        keys = Gtk.EventControllerKey(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self._on_key)
        self.add_controller(keys)
        self.connect("notify::is-active", self._on_active_changed)
        self.sync_settings()

    # ================================================================ pages
    def _build_clipboard_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.search = Gtk.SearchEntry(placeholder_text="Search clipboard", margin_start=12,
                                      margin_end=12, margin_top=4)
        self.search.connect("search-changed", lambda *_: self._apply_filter())
        self.search.connect("activate", lambda *_: self._activate_first_visible())
        down = Gtk.EventControllerKey()
        down.connect("key-pressed", self._on_search_key)
        self.search.add_controller(down)
        page.append(self.search)

        head = Gtk.Box(margin_start=4, margin_end=8)
        head.append(Gtk.Label(label="Recent", css_classes=["section-title"], hexpand=True, xalign=0))
        self.clear_btn = Gtk.Button(label="Clear all", css_classes=["flat"], focusable=False,
                                    tooltip_text="Remove everything except pinned items")
        self.clear_btn.connect("clicked", lambda *_: self._on_clear_clicked())
        head.append(self.clear_btn)
        page.append(head)

        self.listbox = Gtk.ListBox(css_classes=["clip-list"], activate_on_single_click=True,
                                   selection_mode=Gtk.SelectionMode.SINGLE)
        self.listbox.connect("row-activated", lambda _lb, row: self.app.paste_item(row.item))
        self.listbox.set_filter_func(self._filter_row)
        self.clip_scroller = Gtk.ScrolledWindow(child=self.listbox, vexpand=True,
                                                hscrollbar_policy=Gtk.PolicyType.NEVER)
        self.empty = Adw.StatusPage(icon_name="edit-paste-symbolic", title="Nothing here yet",
                                    description="Copy text or images and they will show up here.",
                                    css_classes=["compact"], vexpand=True)
        self.clip_stack = Gtk.Stack(vexpand=True)
        self.clip_stack.add_named(self.clip_scroller, "list")
        self.clip_stack.add_named(self.empty, "empty")
        page.append(self.clip_stack)
        return page

    def _grid_page(self, sections, css, search_placeholder=None, with_recent=False):
        """Build a scrollable page of FlowBox sections. Returns (page, info)."""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        info = {"sections": []}
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_bottom=8)
        scroller = Gtk.ScrolledWindow(child=content, vexpand=True,
                                      hscrollbar_policy=Gtk.PolicyType.NEVER)
        if search_placeholder:
            entry = Gtk.SearchEntry(placeholder_text=search_placeholder, margin_start=12,
                                    margin_end=12, margin_top=4)
            entry.connect("search-changed", lambda e: self._filter_grid(info, e.get_text()))
            entry.connect("activate", lambda e: self._activate_first_grid(info))
            page.append(entry)
            info["entry"] = entry
            cats = Gtk.Box(spacing=0, margin_start=8, margin_end=8, margin_top=4,
                           homogeneous=True)
            page.append(cats)
            info["cats"] = cats
        if with_recent:
            title = Gtk.Label(label="Recently used", css_classes=["section-title"], xalign=0)
            fb = _flowbox()
            content.append(title)
            content.append(fb)
            info["recent"] = (title, fb)
        for name, icon, entries in sections:
            title = Gtk.Label(label=name, css_classes=["section-title"], xalign=0)
            fb = _flowbox()
            kws = []
            for ch, kw in entries:
                btn = Gtk.Button(label=ch, css_classes=["flat", css])
                btn.connect("clicked", lambda _b, c=ch: self.app.insert_char(c, from_emoji=with_recent))
                child = Gtk.FlowBoxChild(child=btn, focusable=False)
                child.kw = kw
                fb.append(child)
                kws.append(kw)
            fb.set_filter_func(lambda child, i=info: i.get("query", "") in child.kw)
            content.append(title)
            content.append(fb)
            info["sections"].append((title, fb, kws))
            if search_placeholder and icon:
                jump = Gtk.Button(label=icon, css_classes=["flat", "cat-btn"], tooltip_text=name,
                                  focusable=False)
                jump.connect("clicked", lambda _b, t=title: self._scroll_to(scroller, content, t))
                info["cats"].append(jump)
        page.append(scroller)
        info["scroller"] = scroller
        return page, info

    def _build_emoji_page(self):
        page, self.emoji_info = self._grid_page(EMOJI_CATEGORIES, "emoji-btn", "Search emoji",
                                                with_recent=True)
        self.refresh_recent_emoji()
        return page

    def _build_symbols_page(self):
        groups = [(name, None, [(s, f"{name.lower()} {s}") for s in chars.split()])
                  for name, chars in SYMBOL_GROUPS]
        page, self.symbol_info = self._grid_page(groups, "symbol-btn")
        return page

    def _build_settings_page(self):
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title="Settings")
        back = Gtk.Button(icon_name="go-previous-symbolic", css_classes=["flat"],
                          tooltip_text="Back")
        back.connect("clicked", lambda *_: self.show_page("clipboard"))
        group.set_header_suffix(back)

        self.pause_row = Adw.SwitchRow(title="Pause history",
                                       subtitle="Don't save anything new while paused")
        self.pause_row.connect("notify::active", lambda r, _p: self.app.set_paused(r.get_active()))
        group.add(self.pause_row)

        self.autopaste_row = Adw.SwitchRow(title="Paste automatically",
                                           subtitle="Paste into the previous window after choosing")
        self.autopaste_row.connect("notify::active",
                                   lambda r, _p: self.app.set_config("auto_paste", r.get_active()))
        group.add(self.autopaste_row)

        keys_row = Adw.ActionRow(title="Paste with", subtitle="Terminals: Ctrl+⇧+V")
        keys_box = Gtk.Box(css_classes=["linked", "keys"], valign=Gtk.Align.CENTER)
        self.key_buttons = {}
        first = None
        for combo, label in (("ctrl+v", "Ctrl V"), ("ctrl+shift+v", "Ctrl⇧V"),
                             ("shift+insert", "⇧Ins")):
            b = Gtk.ToggleButton(label=label)
            if first:
                b.set_group(first)
            first = first or b
            b.connect("toggled", lambda btn, c=combo: btn.get_active() and self.app.set_config("paste_keys", c))
            keys_box.append(b)
            self.key_buttons[combo] = b
        keys_row.add_suffix(keys_box)
        group.add(keys_row)

        self.limit_row = Adw.SpinRow.new_with_range(5, 2000, 5)
        self.limit_row.set_title("History limit")
        self.limit_row.set_subtitle("Pinned items don't count. Extra items are removed "
                                    "when the popup closes")
        self.limit_row.connect("notify::value",
                               lambda r, _p: self.app.set_config("history_limit", int(r.get_value())))
        group.add(self.limit_row)

        self.expire_row = Adw.SpinRow.new_with_range(0, 365, 1)
        self.expire_row.set_title("Forget after (days)")
        self.expire_row.set_subtitle("Delete items not used for this long. 0 = never. "
                                     "Pinned items are kept")
        self.expire_row.connect("notify::value",
                                lambda r, _p: self.app.set_config("expire_days", int(r.get_value())))
        group.add(self.expire_row)

        self.position_row = Adw.ActionRow(title="Position")
        self.center_btn = Gtk.Button(label="Center", valign=Gtk.Align.CENTER,
                                     tooltip_text="Open in the middle of the screen again")
        self.center_btn.connect("clicked", lambda *_: self._reset_position())
        self.position_row.add_suffix(self.center_btn)
        group.add(self.position_row)

        self.status_row = Adw.ActionRow(title="Auto-paste status")
        group.add(self.status_row)
        page.add(group)
        return page

    # ============================================================ behaviour
    def sync_settings(self):
        cfg = self.app.config
        self.pause_row.set_active(bool(cfg["paused"]))
        self.autopaste_row.set_active(bool(cfg["auto_paste"]))
        self.key_buttons.get(cfg["paste_keys"], self.key_buttons["ctrl+v"]).set_active(True)
        self.limit_row.set_value(cfg["history_limit"])
        self.expire_row.set_value(cfg["expire_days"])
        self.banner.set_revealed(bool(cfg["paused"]))
        moved = cfg["popup_position"] is not None
        self.position_row.set_subtitle("Opens where you last moved it" if moved
                                       else "Drag the popup to move it")
        self.center_btn.set_sensitive(moved)
        if self.app.paster.available:
            self.status_row.set_subtitle("Working (virtual keyboard ready)")
        else:
            self.status_row.set_subtitle(f"Unavailable, items are only copied: {self.app.paster.error}")

    def show_page(self, name):
        if name in self.tabs:
            self.tabs[name].set_active(True)
        else:
            for b in self.tabs.values():
                b.set_active(False)
            self.sync_settings()
            self.stack.set_visible_child_name(name)

    def _on_tab_toggled(self, btn, name):
        if not btn.get_active():
            return
        self.stack.set_visible_child_name(name)
        if name == "clipboard":
            self.focus_first_row()
        elif name == "emoji":
            self.emoji_info["entry"].grab_focus()
        else:
            GLib.idle_add(lambda: self.symbol_info["sections"][0][1].child_focus(Gtk.DirectionType.TAB_FORWARD) and False)

    def popup(self):
        self.app.config.load()
        if self.dirty:
            self.rebuild()
        self.search.set_text("")
        self._disarm_clear()
        self.emoji_info["entry"].set_text("")
        self.sync_settings()
        self.tabs["clipboard"].set_active(True)
        self.stack.set_visible_child_name("clipboard")
        self.clip_scroller.get_vadjustment().set_value(0)
        self.set_opacity(0)  # stay invisible until placed, so the window doesn't jump
        self.present()
        GLib.timeout_add(30, self._center)
        self.focus_first_row()

    def _xid(self):
        gi.require_version("GdkX11", "4.0")
        from gi.repository import GdkX11
        return GdkX11.X11Surface.get_xid(self.get_surface())

    def _center(self):
        try:
            import x11util
            surface = self.get_surface()
            xid = self._xid()
            w, h = surface.get_width(), surface.get_height()  # includes the shadow margin
            monitors = [m.get_geometry() for m in self.get_display().get_monitors()]
            saved = self.app.config["popup_position"]
            if saved and any(g.x <= saved[0] + w // 2 < g.x + g.width and
                             g.y <= saved[1] + h // 2 < g.y + g.height for g in monitors):
                x, y = saved  # where the user dragged it last time (still on a screen)
            else:
                geo = monitors[0]
                pos = x11util.pointer_position()
                if pos:
                    for g in monitors:
                        if g.x <= pos[0] < g.x + g.width and g.y <= pos[1] < g.y + g.height:
                            geo = g
                            break
                x, y = geo.x + (geo.width - w) // 2, geo.y + (geo.height - h) // 2
            x11util.move_window(xid, x, y)
            self._placed = (x, y)
        except Exception as ex:  # never let positioning break the popup
            print("positioning failed:", ex, flush=True)
        GLib.timeout_add(40, lambda: (self.set_opacity(1), False)[1])
        return False

    def set_visible(self, visible):
        closing = not visible and self.get_visible()
        if closing:
            self._remember_position()
        super().set_visible(visible)
        if closing:
            self.app.enforce_limits()  # e.g. a lowered History limit takes effect now

    def _remember_position(self):
        """If the user dragged the popup somewhere else, open it there next time."""
        try:
            import x11util
            pos = x11util.window_position(self._xid())
            if pos and self._placed and (abs(pos[0] - self._placed[0]) > 4 or
                                         abs(pos[1] - self._placed[1]) > 4):
                self.app.config["popup_position"] = list(pos)
        except Exception as ex:
            print("could not read window position:", ex, flush=True)

    def _reset_position(self):
        self.app.config["popup_position"] = None
        self.sync_settings()
        self._center()

    def rebuild(self):
        keep = self.listbox.get_selected_row()
        keep_id = keep.item.id if keep else None
        self.listbox.remove_all()
        for item in self.app.storage.items():
            row = ClipRow(self, item)
            self.listbox.append(row)
            if item.id == keep_id:
                self.listbox.select_row(row)
        self.dirty = False
        self._apply_filter()

    def _visible_rows(self):
        rows, i = [], 0
        while (row := self.listbox.get_row_at_index(i)) is not None:
            if row.get_child_visible():
                rows.append(row)
            i += 1
        return rows

    def focus_first_row(self, *_):
        rows = self._visible_rows()
        if rows:
            self.listbox.select_row(rows[0])
            rows[0].grab_focus()
        else:
            self.search.grab_focus()

    def _filter_row(self, row):
        q = self.search.get_text().strip().lower()
        if not q:
            return True
        return row.search_text is not None and q in row.search_text

    def _apply_filter(self):
        self.listbox.invalidate_filter()
        has_rows = self.listbox.get_row_at_index(0) is not None
        self.clip_stack.set_visible_child_name("list" if has_rows else "empty")
        rows = self._visible_rows()
        sel = self.listbox.get_selected_row()
        if rows and (sel is None or sel not in rows):
            self.listbox.select_row(rows[0])

    def _activate_first_visible(self):
        sel = self.listbox.get_selected_row()
        rows = self._visible_rows()
        if sel in rows:
            self.app.paste_item(sel.item)
        elif rows:
            self.app.paste_item(rows[0].item)

    def _on_search_key(self, _ctl, keyval, _code, _state):
        if keyval == Gdk.KEY_Down:
            rows = self._visible_rows()
            if rows:
                self.listbox.select_row(rows[0])
                rows[0].grab_focus()
            return True
        return False

    def _on_key(self, _ctl, keyval, _code, state):
        if keyval == Gdk.KEY_Escape:
            self.set_visible(False)
            return True
        page = self.stack.get_visible_child_name()
        focus = self.get_focus()
        in_entry = isinstance(focus, Gtk.Text) or isinstance(focus, Gtk.Editable)
        if page == "clipboard":
            row = self.listbox.get_selected_row()
            ctrl = state & Gdk.ModifierType.CONTROL_MASK
            if keyval == Gdk.KEY_Delete and row is not None and not in_entry:
                self.delete_row(row)
                return True
            if ctrl and keyval in (Gdk.KEY_p, Gdk.KEY_P) and row is not None:
                self.toggle_pin(row)
                return True
            if not in_entry and not ctrl:
                ch = Gdk.keyval_to_unicode(keyval)
                if ch and chr(ch).isprintable() and keyval not in (Gdk.KEY_space,):
                    # type-to-search, like a search-as-you-type list
                    self.search.grab_focus()
                    self.search.set_text(self.search.get_text() + chr(ch))
                    self.search.set_position(-1)
                    return True
                if keyval == Gdk.KEY_BackSpace and self.search.get_text():
                    self.search.grab_focus()
                    self.search.set_text(self.search.get_text()[:-1])
                    self.search.set_position(-1)
                    return True
        return False

    def _on_active_changed(self, *_):
        # clicking outside (or switching windows) closes the popup, like Windows
        if not self.is_active() and self.get_visible():
            self.set_visible(False)

    # ----------------------------------------------------------- actions
    def toggle_pin(self, row):
        self.app.storage.set_pinned(row.item.id, not row.item.pinned)
        self.listbox.select_row(row)
        self.rebuild()
        sel = self.listbox.get_selected_row()
        if sel:
            sel.grab_focus()

    def delete_row(self, row):
        rows = self._visible_rows()
        idx = rows.index(row) if row in rows else 0
        self.app.storage.delete(row.item.id)
        self.listbox.remove(row)
        self._apply_filter()
        rows = self._visible_rows()
        if rows:
            nxt = rows[min(idx, len(rows) - 1)]
            self.listbox.select_row(nxt)
            nxt.grab_focus()
        else:
            self.search.grab_focus()

    def _on_clear_clicked(self):
        """First click asks for confirmation; a second click within 4 s clears."""
        if self._clear_timer:
            self._disarm_clear()
            self.clear_all()
            return
        self.clear_btn.set_label("Click again to clear")
        self.clear_btn.add_css_class("destructive-action")
        self._clear_timer = GLib.timeout_add(4000, self._clear_timed_out)

    def _clear_timed_out(self):
        self._clear_timer = 0  # this source is finishing; don't remove it again
        return self._disarm_clear()

    def _disarm_clear(self):
        if self._clear_timer:
            GLib.source_remove(self._clear_timer)
            self._clear_timer = 0
        self.clear_btn.set_label("Clear all")
        self.clear_btn.remove_css_class("destructive-action")
        return False

    def clear_all(self):
        self.app.storage.clear_unpinned()
        self.rebuild()
        self.focus_first_row()

    # ---------------------------------------------------------- emoji grid
    def refresh_recent_emoji(self):
        title, fb = self.emoji_info["recent"]
        fb.remove_all()
        recent = self.app.storage.kv_get("recent_emoji", [])
        for ch in recent:
            btn = Gtk.Button(label=ch, css_classes=["flat", "emoji-btn"])
            btn.connect("clicked", lambda _b, c=ch: self.app.insert_char(c, from_emoji=True))
            fb.append(Gtk.FlowBoxChild(child=btn, focusable=False))
        visible = bool(recent) and not self.emoji_info.get("query")
        title.set_visible(visible)
        fb.set_visible(visible)

    def _filter_grid(self, info, text):
        q = text.strip().lower()
        info["query"] = q
        for title, fb, kws in info["sections"]:
            fb.invalidate_filter()
            vis = any(q in k for k in kws)
            title.set_visible(vis and not q)
            fb.set_visible(vis)
        if "recent" in info:
            t, fb = info["recent"]
            vis = not q and fb.get_child_at_index(0) is not None
            t.set_visible(vis)
            fb.set_visible(vis)
        info["scroller"].get_vadjustment().set_value(0)

    def _activate_first_grid(self, info):
        q = info.get("query", "")
        for _t, _fb, kws in info["sections"]:
            for kw, child in zip(kws, _iter_children(_fb)):
                if q in kw:
                    child.get_child().emit("clicked")
                    return

    @staticmethod
    def _scroll_to(scroller, content, widget):
        ok, pt = widget.compute_point(content, _graphene_point(0, 0))
        if ok:
            scroller.get_vadjustment().set_value(pt.y)


def _iter_children(fb):
    i = 0
    while (c := fb.get_child_at_index(i)) is not None:
        yield c
        i += 1


def _graphene_point(x, y):
    gi.require_version("Graphene", "1.0")
    from gi.repository import Graphene
    p = Graphene.Point()
    p.x, p.y = x, y
    return p
