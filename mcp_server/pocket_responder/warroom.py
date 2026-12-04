"""War Room: a live pixel-art view of the Pocket Responder crew, served by the MCP server on localhost.

GET /              the pixel-art page (assets/warroom.html), fully offline
GET /api/state     JSON snapshot of the active case: crew activity, counters, hosts, the 5 attack stages
GET /api/stream    Server-Sent Events: a new snapshot every time the case changes

Read-only. Binds to 127.0.0.1 only. Runs in a daemon thread next to the stdio MCP server.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .case import ACTIVE, Case

PORT = int(os.environ.get("POCKET_WARROOM_PORT", "8765"))
URL = f"http://127.0.0.1:{PORT}/"
PAGE = Path(__file__).with_name("assets") / "warroom.html"
_started = False
_window: subprocess.Popen | None = None


def _stamp() -> tuple:
    """Changes whenever the active case (or which case is active) changes."""
    try:
        c = Case.active()
        if c is None:
            return ("none", ACTIVE.stat().st_mtime if ACTIVE.exists() else 0)
        return (c.state["id"], c.state_file.stat().st_mtime_ns)
    except Exception:
        return ("err", time.time())


def snapshot() -> dict:
    c = Case.active()
    if c is None:
        return {"case": None}
    from . import report                          # late import: report imports heavy modules
    s = c.state
    arts = s.get("artifacts", [])
    hosts = []
    found_hosts = {f["host"] for f in s["findings"]}
    for name, h in s["hosts"].items():
        status = ("compromised" if name in found_hosts else "checked" if h.get("collected") else "waiting")
        hosts.append({"name": name, "label": h["label"], "role": h.get("role", ""), "status": status})
    try:
        st = report.stages(c)
    except Exception:
        st = {"stages": [], "stealth": []}
    try:
        org = report._org()
    except Exception:
        org = ""
    return {
        "case": s["id"], "organization": org, "story": s.get("story", ""), "opened_at": s.get("opened_at"),
        "counts": {"events": sum(a.get("events", 0) for a in arts),
                   "detections": sum(a.get("detections", 0) for a in arts),
                   "findings": len(s["findings"]), "iocs": len(s["iocs"]),
                   "decisions": sum(1 for p in s["proposals"] if p["status"] == "awaiting_owner_approval")},
        "hosts": hosts, "stages": st["stages"], "stealth": st["stealth"],
        "activity": [{**a, "agent": a.get("agent", "lead"), "kind": a.get("kind", "working")}
                     for a in s.get("activity", [])[-80:]],
        "report_ready": bool(s.get("reports")),
    }


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):                      # keep the MCP stdio channel clean
        pass

    def _send(self, code, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/warroom"):
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/state":
            self._send(200, json.dumps(snapshot(), default=str).encode(), "application/json")
        elif path == "/api/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            last, beat = None, time.time()
            try:
                while True:
                    cur = _stamp()
                    if cur != last:
                        last = cur
                        data = json.dumps(snapshot(), default=str)
                        self.wfile.write(f"event: state\ndata: {data}\n\n".encode())
                        self.wfile.flush()
                        beat = time.time()
                    elif time.time() - beat > 15:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
                        beat = time.time()
                    time.sleep(0.5)
            except (BrokenPipeError, ConnectionResetError, OSError):
                return
        else:
            self._send(404, b"not found", "text/plain")


def start() -> bool:
    """Start the War Room web server once. If the port is taken (another Pocket Responder instance), reuse that one."""
    global _started
    if _started or os.environ.get("POCKET_WARROOM", "1") == "0":
        return _started
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), _Handler)
    except OSError:
        return False
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, name="warroom", daemon=True).start()
    _started = True
    return True


def open_window() -> str:
    """Open the War Room in its own app window on this device's screen (once per server run)."""
    global _window
    start()
    if os.environ.get("POCKET_WARROOM_OPEN", "1") == "0":
        return URL
    if _window is not None and _window.poll() is None:
        _dock_later()                                     # new case, same window: put it back in place
        return URL
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":1")
    browser = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    try:
        if browser:
            profile = Path.home() / ".cache" / "pocket-responder-warroom"
            _window = subprocess.Popen(
                [browser, f"--app={URL}", f"--user-data-dir={profile}", "--no-first-run",
                 "--no-default-browser-check", "--window-size=680,1000", "--window-position=1240,32"],
                env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)
        elif shutil.which("xdg-open"):
            _window = subprocess.Popen(["xdg-open", URL], env=env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass
    _dock_later()
    return URL


def _dock_later() -> None:
    """Dock the War Room next to the Perplexity chat once its window shows up (background, best effort)."""
    if os.environ.get("POCKET_WARROOM_DOCK", "1") == "0":
        return

    def run():
        try:
            from . import dock
            dock.dock()
        except Exception:
            pass
    threading.Thread(target=run, name="warroom-dock", daemon=True).start()


if __name__ == "__main__":                          # standalone: python -m pocket_responder.warroom
    start()
    print(f"War Room on {URL}", flush=True)
    while True:
        time.sleep(3600)
