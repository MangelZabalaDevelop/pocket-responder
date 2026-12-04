"""Dock the War Room as a side panel of the Perplexity window (X11, standard library only).

Perplexity keeps the left part of the screen, the War Room takes a column on the right without a title bar,
so the two read as one app: the chat on the left, the crew working on the right.
Uses libX11 through ctypes and EWMH messages, so any EWMH window manager (GNOME/mutter, KDE, XFCE) moves the windows.
Every step is best effort: if something is missing (Wayland, no libX11, no Perplexity window) it returns quietly.
"""
from __future__ import annotations

import ctypes
import ctypes.util
import os
import time

PANEL_RATIO = 0.36          # share of the work area given to the War Room
PANEL_MIN, PANEL_MAX = 560, 760


class _ClientMessage(ctypes.Structure):
    _fields_ = [("type", ctypes.c_int), ("serial", ctypes.c_ulong), ("send_event", ctypes.c_int),
                ("display", ctypes.c_void_p), ("window", ctypes.c_ulong), ("message_type", ctypes.c_ulong),
                ("format", ctypes.c_int), ("data", ctypes.c_long * 5)]


class _XEvent(ctypes.Union):
    _fields_ = [("xclient", _ClientMessage), ("pad", ctypes.c_long * 24)]


class _ClassHint(ctypes.Structure):
    _fields_ = [("res_name", ctypes.c_char_p), ("res_class", ctypes.c_char_p)]


class _X:
    def __init__(self):
        name = ctypes.util.find_library("X11") or "libX11.so.6"
        x = ctypes.CDLL(name)
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XDefaultRootWindow.restype = ctypes.c_ulong
        x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x.XInternAtom.restype = ctypes.c_ulong
        x.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        x.XGetWindowProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_long,
                                         ctypes.c_long, ctypes.c_int, ctypes.c_ulong,
                                         ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_int),
                                         ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
                                         ctypes.POINTER(ctypes.c_void_p)]
        x.XGetClassHint.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(_ClassHint)]
        x.XSendEvent.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_long,
                                 ctypes.POINTER(_XEvent)]
        x.XChangeProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong,
                                      ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
        x.XFree.argtypes = [ctypes.c_void_p]
        x.XFlush.argtypes = [ctypes.c_void_p]
        x.XCloseDisplay.argtypes = [ctypes.c_void_p]
        self.x = x
        self.d = x.XOpenDisplay((os.environ.get("DISPLAY") or ":1").encode())
        if not self.d:
            raise OSError("no X display")
        self.root = x.XDefaultRootWindow(self.d)

    def atom(self, name: str) -> int:
        return self.x.XInternAtom(self.d, name.encode(), 0)

    def prop(self, win: int, name: str, kind: int = 0) -> tuple[list | bytes, int]:
        t, f, n, rest, data = ctypes.c_ulong(), ctypes.c_int(), ctypes.c_ulong(), ctypes.c_ulong(), ctypes.c_void_p()
        if self.x.XGetWindowProperty(self.d, win, self.atom(name), 0, 4096, 0, kind, ctypes.byref(t),
                                     ctypes.byref(f), ctypes.byref(n), ctypes.byref(rest), ctypes.byref(data)) != 0:
            return [], 0
        try:
            if not data.value or n.value == 0:
                return [], 0
            if f.value == 32:                                   # Xlib returns longs for format 32
                return list((ctypes.c_long * n.value).from_address(data.value)), 32
            return ctypes.string_at(data.value, n.value), f.value
        finally:
            if data.value:
                self.x.XFree(data)

    def windows(self) -> list[dict]:
        out = []
        ids, _ = self.prop(self.root, "_NET_CLIENT_LIST")
        for w in ids:
            w &= 0xFFFFFFFF
            name, _ = self.prop(w, "_NET_WM_NAME")
            hint = _ClassHint()
            cls = ""
            if self.x.XGetClassHint(self.d, w, ctypes.byref(hint)):
                cls = (hint.res_class or b"").decode(errors="replace")
            out.append({"id": w, "name": name.decode(errors="replace") if isinstance(name, bytes) else "",
                        "class": cls, "pid": (self.prop(w, "_NET_WM_PID")[0] or [0])[0]})
        return out

    def workarea(self) -> tuple[int, int, int, int]:
        wa, _ = self.prop(self.root, "_NET_WORKAREA")
        if len(wa) >= 4:
            return wa[0], wa[1], wa[2], wa[3]
        geo, _ = self.prop(self.root, "_NET_DESKTOP_GEOMETRY")
        return 0, 0, (geo or [1920])[0], (geo[1:] or [1080])[0]

    def message(self, win: int, kind: str, data: list[int]) -> None:
        ev = _XEvent()
        ev.xclient.type = 33                                    # ClientMessage
        ev.xclient.send_event = 1
        ev.xclient.window = win
        ev.xclient.message_type = self.atom(kind)
        ev.xclient.format = 32
        for i, v in enumerate(data[:5]):
            ev.xclient.data[i] = v
        mask = (1 << 20) | (1 << 19)                            # SubstructureRedirect | SubstructureNotify
        self.x.XSendEvent(self.d, self.root, 0, mask, ctypes.byref(ev))

    def unmaximize(self, win: int) -> None:
        self.message(win, "_NET_WM_STATE", [0, self.atom("_NET_WM_STATE_MAXIMIZED_HORZ"),
                                            self.atom("_NET_WM_STATE_MAXIMIZED_VERT"), 1, 0])

    def move(self, win: int, x: int, y: int, w: int, h: int) -> None:
        flags = 10 | (0xF << 8) | (2 << 12)                     # StaticGravity, x/y/w/h given, sent by a pager
        self.message(win, "_NET_MOVERESIZE_WINDOW", [flags, x, y, w, h])

    def undecorate(self, win: int) -> None:
        hints = (ctypes.c_long * 5)(2, 0, 0, 0, 0)              # MWM_HINTS_DECORATIONS, no decorations
        a = self.atom("_MOTIF_WM_HINTS")
        self.x.XChangeProperty(self.d, win, a, a, 32, 0, ctypes.cast(hints, ctypes.c_void_p), 5)

    def activate(self, win: int) -> None:
        self.message(win, "_NET_ACTIVE_WINDOW", [2, 0, 0, 0, 0])

    def flush(self) -> None:
        self.x.XFlush(self.d)

    def close(self) -> None:
        self.x.XCloseDisplay(self.d)


def _find(wins: list[dict], pred) -> dict | None:
    hits = [w for w in wins if pred(w)]
    return hits[-1] if hits else None


def dock(timeout: float = 12.0, title: str = "War Room") -> dict:
    """Wait for the War Room window, then place it as a right-hand panel and give Perplexity the rest."""
    try:
        X = _X()
    except Exception as e:                                       # Wayland, headless, no libX11
        return {"docked": False, "reason": str(e)}
    try:
        end = time.time() + timeout
        war = per = None
        while time.time() < end:
            wins = X.windows()
            war = _find(wins, lambda w: title in w["name"])
            per = _find(wins, lambda w: w["class"].lower() == "perplexity" and w["name"] == "Perplexity")
            if war:
                break
            time.sleep(0.4)
        if not war:
            return {"docked": False, "reason": "War Room window not found"}
        x, y, w, h = X.workarea()
        panel = max(PANEL_MIN, min(PANEL_MAX, int(w * PANEL_RATIO)))
        X.undecorate(war["id"])
        X.unmaximize(war["id"])
        X.move(war["id"], x + w - panel, y, panel, h)
        if per:
            X.unmaximize(per["id"])
            X.move(per["id"], x, y, w - panel, h)
        X.flush()
        time.sleep(0.3)
        X.move(war["id"], x + w - panel, y, panel, h)            # again, after the frame went away
        if per:
            X.activate(per["id"])                                # keep the chat focused for the owner
        X.flush()
        return {"docked": True, "panel_width": panel, "perplexity": bool(per)}
    finally:
        X.close()


if __name__ == "__main__":
    print(dock())
