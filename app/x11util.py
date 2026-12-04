"""Minimal Xlib helpers (via ctypes) for positioning the XWayland popup window.

GTK4 has no API to move windows, and Mutter would otherwise place the popup in
the top-left corner. Native Wayland windows cannot be positioned at all, which
is one more reason the popup is an XWayland window.
"""
import ctypes
import ctypes.util

_lib = None
_dpy = None


def _xlib():
    global _lib, _dpy
    if _lib is None:
        path = ctypes.util.find_library("X11")
        if not path:
            return None
        _lib = ctypes.CDLL(path)
        _lib.XOpenDisplay.restype = ctypes.c_void_p
        _lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
        _lib.XMoveWindow.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_int]
        _lib.XFlush.argtypes = [ctypes.c_void_p]
        _lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        _lib.XDefaultRootWindow.restype = ctypes.c_ulong
        _lib.XQueryPointer.argtypes = [ctypes.c_void_p, ctypes.c_ulong] + [ctypes.c_void_p] * 7
        _dpy = _lib.XOpenDisplay(None)
    return _lib if _dpy else None


def pointer_position():
    lib = _xlib()
    if not lib:
        return None
    root_ret, child_ret = ctypes.c_ulong(), ctypes.c_ulong()
    rx, ry, wx, wy = ctypes.c_int(), ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
    mask = ctypes.c_uint()
    ok = lib.XQueryPointer(_dpy, lib.XDefaultRootWindow(_dpy), ctypes.byref(root_ret),
                           ctypes.byref(child_ret), ctypes.byref(rx), ctypes.byref(ry),
                           ctypes.byref(wx), ctypes.byref(wy), ctypes.byref(mask))
    return (rx.value, ry.value) if ok else None


def move_window(xid, x, y):
    lib = _xlib()
    if not lib:
        return False
    lib.XMoveWindow(_dpy, xid, int(x), int(y))
    lib.XFlush(_dpy)
    return True


def window_position(xid):
    """Top-left corner of the window in root (screen) coordinates, or None."""
    lib = _xlib()
    if not lib:
        return None
    lib.XTranslateCoordinates.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                                          ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                                          ctypes.c_void_p, ctypes.c_void_p]
    x, y, child = ctypes.c_int(), ctypes.c_int(), ctypes.c_ulong()
    ok = lib.XTranslateCoordinates(_dpy, xid, lib.XDefaultRootWindow(_dpy), 0, 0,
                                   ctypes.byref(x), ctypes.byref(y), ctypes.byref(child))
    return (x.value, y.value) if ok else None
