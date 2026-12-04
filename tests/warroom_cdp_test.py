"""Drive the War Room in headless Chrome over CDP and save frames while a scripted crew works (dev tool, used for docs/img/war_room.gif).
Needs google-chrome. It opens a new test case (which becomes the active case) and saves frames to /tmp/wr.
From mcp_server/ of an installed checkout:
    POCKET_WARROOM_PORT=8799 POCKET_WARROOM_OPEN=0 ../.venv/bin/python ../tests/warroom_cdp_test.py"""
import base64, json, os, socket, struct, subprocess, sys, threading, time, urllib.request
sys.path.insert(0, ".")
from pocket_responder import warroom
from pocket_responder.case import Case

OUT = "/tmp/wr"; os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
old = Case.active()
c = Case.create("War Room visual test", "offline", old.state["hosts"] if old else {})
warroom.start()

chrome = subprocess.Popen(["google-chrome", "--headless=new", "--remote-debugging-port=9333", "--no-first-run",
                           "--user-data-dir=/tmp/wrchrome", "--window-size=667,1016", "--hide-scrollbars",
                           f"http://127.0.0.1:{warroom.PORT}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(50):
    try:
        tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9333/json")); break
    except Exception: time.sleep(0.2)
ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]

class WS:
    def __init__(self, url):
        host, rest = url[5:].split("/", 1); h, p = host.split(":")
        self.s = socket.create_connection((h, int(p)))
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.send(f"GET /{rest} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                    f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        buf = b""
        while b"\r\n\r\n" not in buf: buf += self.s.recv(1)
        self.n = 0
    def send(self, obj):
        data = json.dumps(obj).encode(); mask = os.urandom(4)
        hdr = bytes([0x81]); L = len(data)
        hdr += bytes([0x80 | L]) if L < 126 else bytes([0x80 | 126]) + struct.pack(">H", L) if L < 65536 else bytes([0x80 | 127]) + struct.pack(">Q", L)
        self.s.send(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
    def recvall(self, n):
        b = b""
        while len(b) < n: b += self.s.recv(n - len(b))
        return b
    def recv(self):
        h = self.recvall(2); L = h[1] & 127
        if L == 126: L = struct.unpack(">H", self.recvall(2))[0]
        elif L == 127: L = struct.unpack(">Q", self.recvall(8))[0]
        return json.loads(self.recvall(L))
    def call(self, method, **params):
        self.n += 1; self.send({"id": self.n, "method": method, "params": params})
        while True:
            m = self.recv()
            if m.get("id") == self.n: return m.get("result", {})

ws = WS(ws_url)
ws.call("Emulation.setDeviceMetricsOverride", width=667, height=1016, deviceScaleFactor=1, mobile=False)
time.sleep(2.5)
shot_n = [0]
def shot(tag=""):
    r = ws.call("Page.captureScreenshot", format="png")
    shot_n[0] += 1
    open(f"{OUT}/f{shot_n[0]:02d}{tag}.png", "wb").write(base64.b64decode(r["data"]))

SCRIPT = [
    ("lead", "working", "Case opened for Rosa's Bakery. Starting triage."),
    (None, None, None),
    ("lead", "handoff", "Wave 1: Log Analyst on the timeline, Reverse Engineer on the files, Threat Intel on ATT&CK."),
    ("log", "working", "Reading 131,119 events from the front-office computer."),
    ("reverse", "working", "Looking at the program that started from the Downloads folder."),
    ("intel", "working", "Mapping the critical detections to MITRE ATT&CK."),
    (None, None, None),
    ("log", "found", "02:55 UTC: a file disguised with a reversed name ran on the front-office computer (E0000038)."),
    (None, None, None),
    ("reverse", "found", "The name hides .scr behind a right-to-left trick (E0000038)."),
    ("intel", "question", "Files were packed with rar. No upload seen yet. Lead, check outbound traffic?"),
    (None, None, None),
    ("log", "done", "Timeline complete: 14 steps across 2 computers."),
    ("reverse", "done", "3 suspicious files explained."),
    ("intel", "done", "5 indicators extracted."),
    (None, None, None),
    ("lead", "handoff", "Wave 2: Visual Designer on the diagram, Executive Writer on the answer for Rosa."),
    ("designer", "working", "Writing short titles for the 5-stage diagram."),
    ("writer", "working", "Drafting the answer for Rosa in plain words."),
    (None, None, None),
    ("designer", "done", "Diagram checked. Nothing cut off."),
    ("writer", "done", "Answer ready for Rosa."),
    ("lead", "done", "Report sealed and shared with Rosa."),
]
for agent, kind, msg in SCRIPT:
    if agent: c.activity("crew_post", msg, agent, kind)
    for i in range(3):
        time.sleep(0.6); shot("_" + (agent or "wait"))
with c.update() as st: st["reports"].append({"file": "x.pdf"})
for i in range(8):
    time.sleep(0.8); shot("_ready")
ws.s.close(); chrome.terminate()
if old: (Case.active().dir.parent.parent / "ACTIVE").write_text(old.state["id"])
print("frames", shot_n[0])
