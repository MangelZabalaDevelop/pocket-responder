"""Live mode: Pocket Responder's side of the Velociraptor server that runs on this computer.

scripts/live_setup.sh creates the server, the client installer and live/api.config.yaml, an API key with the
`investigator` role: it can list the connected computers, collect artifacts and read the results. It cannot run
programs on them. The velociraptor binary does all the network and TLS work, so this module has no network code.
Values reach VQL as variables (--env), never pasted into the query text."""
from __future__ import annotations

import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from .config import HOME, tool_path

LIVE = HOME / "live"
API_CONFIG = LIVE / "api.config.yaml"
SERVER_CONFIG = LIVE / "server.config.yaml"
ARTIFACT = "Custom.PocketResponder.EventLogs"
ONLINE_SECONDS = 300           # a client that checked in during the last 5 minutes counts as connected


class VeloError(RuntimeError):
    """A problem described in plain words, safe to show to the investigator."""


def _velo() -> list[str]:
    return [str(tool_path("velociraptor")), "--nobanner"]


def _last_line(text: str) -> str:
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    return lines[-1][-300:] if lines else ""


def query_logged(vql: str, timeout: int = 60, **env) -> tuple[list[dict], list[str]]:
    """Run one VQL query on the local Velociraptor server through its API.
    Returns the rows and the server's messages about them (a refused permission shows up there)."""
    if not API_CONFIG.exists():
        raise VeloError("Live mode is not set up on this computer. Run scripts/live_setup.sh first.")
    cmd = _velo() + ["-v", "--api_config", str(API_CONFIG), "query", "--format", "jsonl"]
    for k, v in env.items():
        cmd += ["--env", f"{k}={v}"]
    try:
        p = subprocess.run(cmd + [vql], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise VeloError("The Velociraptor server did not answer in time.") from e
    if p.returncode != 0:
        raise VeloError("The Velociraptor server is not answering. Start it with "
                        f"'systemctl --user start pocket-responder-velociraptor'. {_last_line(p.stderr)}")
    notes = [ln.split("Z ", 1)[-1].strip() for ln in (p.stdout + "\n" + p.stderr).splitlines()
             if ln.startswith("[") and ("Denied" in ln or "Error" in ln or "error" in ln)]
    return [json.loads(ln) for ln in p.stdout.splitlines() if ln.startswith("{")], notes


def query(vql: str, timeout: int = 60, **env) -> list[dict]:
    return query_logged(vql, timeout, **env)[0]


def _seconds_ago(ts) -> int | None:
    try:
        v = float(ts)
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    while v > 1e11:                      # Velociraptor uses microseconds since 1970
        v /= 1000
    return max(0, int(time.time() - v))


def clients() -> list[dict]:
    """Every computer whose Velociraptor client has enrolled with this server."""
    out = []
    for r in query("SELECT client_id, os_info.hostname AS hostname, os_info.fqdn AS fqdn, last_seen_at, last_ip, "
                   "agent_information.version AS version FROM clients()"):
        ago = _seconds_ago(r.get("last_seen_at"))
        out.append({"client_id": r.get("client_id"),
                    "host": str(r.get("hostname") or r.get("fqdn") or "").split(".")[0].upper(),
                    "ip": str(r.get("last_ip") or "").rsplit(":", 1)[0],
                    "version": r.get("version"), "seen_seconds_ago": ago,
                    "online": ago is not None and ago <= ONLINE_SECONDS})
    return out


def client_for(name: str, address: str = "", known: list[dict] | None = None) -> dict | None:
    """The most recently seen client for a computer in scope: by computer name, else by its address."""
    pool = clients() if known is None else known
    matches = [c for c in pool if c["host"] == name.upper()] or \
              ([c for c in pool if not c["host"] and c["ip"] == address] if address else [])
    return min(matches, key=lambda c: 1e12 if c["seen_seconds_ago"] is None else c["seen_seconds_ago"], default=None)


def agent_status(c: dict | None) -> str:
    if c is None:
        return "not installed"
    if c["online"]:
        return "connected"
    ago = c["seen_seconds_ago"]
    return "installed, not connected" + (f" (last seen {ago // 60} minutes ago)" if ago is not None else "")


def collect(client_id: str, timeout: int = 1800, max_bytes: int = 16 << 30) -> str:
    """Schedule the event log collection on one client. Returns the flow ID."""
    rows, notes = query_logged("SELECT collect_client(client_id=ClientId, artifacts=ArtifactName, urgent=TRUE, "
                               f"timeout={int(timeout)}, max_bytes={int(max_bytes)}).flow_id AS flow_id FROM scope()",
                               ClientId=client_id, ArtifactName=ARTIFACT)
    flow = rows[0].get("flow_id") if rows else None
    if not flow:
        raise VeloError("Velociraptor did not accept the collection request. " + " ".join(notes)[:300])
    return flow


def wait(client_id: str, flow_id: str, timeout: int = 1800, progress=None) -> dict:
    """Poll the collection until the client reports it finished."""
    deadline, last = time.time() + timeout, None
    while True:
        rows = query("SELECT state, status, total_uploaded_files AS files, total_uploaded_bytes AS bytes "
                     "FROM flows(client_id=ClientId, flow_id=FlowId)", ClientId=client_id, FlowId=flow_id)
        if not rows:
            raise VeloError("Velociraptor lost track of the collection.")
        st = rows[0]
        state = str(st.get("state", "")).upper()
        if state in ("FINISHED", "2"):
            return st
        if state in ("ERROR", "3"):
            raise VeloError("The collection failed on the computer: " + str(st.get("status") or "no details"))
        if progress and (st.get("files"), st.get("bytes")) != last:
            last = (st.get("files"), st.get("bytes"))
            progress(st)
        if time.time() > deadline:
            raise VeloError("The computer did not finish sending its logs in time. Is it on and connected?")
        time.sleep(2)


def fetch(client_id: str, flow_id: str, dest: Path) -> list[dict]:
    """Copy the uploaded event logs from the server's file store into `dest`.
    Each file is matched to the SHA-256 the client computed on the computer itself, so the copy can be verified."""
    rows = query("SELECT Name, Size, Mtime, Upload FROM source(client_id=ClientId, flow_id=FlowId, artifact=ArtifactName)",
                 ClientId=client_id, FlowId=flow_id, ArtifactName=ARTIFACT)
    sent = {str(r.get("Name", "")).lower(): r for r in rows if (r.get("Upload") or {}).get("sha256")}
    stored = query("SELECT _Components AS parts FROM uploads(client_id=ClientId, flow_id=FlowId)",
                   ClientId=client_id, FlowId=flow_id)
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for s in stored:
        parts = s.get("parts") or []
        r = sent.pop(str(parts[-1] if parts else "").lower(), None)
        if r is None:
            continue
        target = dest / Path(str(r["Name"])).name
        _copy_out("/" + "/".join(parts), target)
        out.append({"name": target.name, "path": target, "client_sha256": r["Upload"]["sha256"],
                    "size": r.get("Size"), "mtime": r.get("Mtime")})
    if sent:
        raise VeloError(f"Velociraptor reported {len(sent)} files that are not in its file store: "
                        + ", ".join(r["Name"] for r in list(sent.values())[:5]))
    return out


def _copy_out(store_path: str, target: Path) -> None:
    """The server keeps uploads compressed, so read them back through its own file store accessor.
    This runs Velociraptor locally with the server's settings: same computer, same user, no API involved."""
    cmd = _velo() + ["--config", str(SERVER_CONFIG), "query", "--format", "jsonl", "--env", f"P={store_path}",
                     "--env", f"D={target}",
                     "SELECT copy(filename=pathspec(Path=P), accessor='fs', dest=D) AS c FROM scope()"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if p.returncode != 0 or not target.exists():
        raise VeloError(f"Could not read {target.name} from the Velociraptor file store. {_last_line(p.stderr)}")


# --------------------------------------------------------------------------- event logs -> JSON lines
def _iso(v) -> str | None:
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    return str(v) if v else None


def flatten(row: dict) -> dict:
    """One parsed EVTX record -> the flat field layout the events table reads (same names as the replay dataset)."""
    s = row.get("System") or {}
    eid = s.get("EventID")
    out = {"@timestamp": _iso((s.get("TimeCreated") or {}).get("SystemTime")),
           "Hostname": s.get("Computer"), "Channel": s.get("Channel"),
           "EventID": eid.get("Value") if isinstance(eid, dict) else eid,
           "RecordNumber": s.get("EventRecordID"), "SourceName": (s.get("Provider") or {}).get("Name"),
           "Level": s.get("Level"), "Task": s.get("Task"),
           "ExecutionProcessID": (s.get("Execution") or {}).get("ProcessID"),
           "UserID": (s.get("Security") or {}).get("UserID")}
    data = dict(row.get("EventData") or {}) if isinstance(row.get("EventData"), dict) else {}
    ud = row.get("UserData")
    if isinstance(ud, dict):
        for inner in ud.values():
            if isinstance(inner, dict):
                for k, v in inner.items():
                    data.setdefault(k, v)
    for k, v in data.items():
        out[k if k not in out else f"EventData.{k}"] = v
    return out


def evtx_to_jsonl(evtx: Path, out: Path, timeout: int = 3600) -> int:
    """Parse one EVTX file locally with Velociraptor's own parser. Returns the number of events written."""
    cmd = _velo() + ["query", "--format", "jsonl", "--env", f"F={evtx}",
                     "SELECT * FROM parse_evtx(filename=F)"]
    n, start = 0, time.time()
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as p, \
            open(out, "w", encoding="utf-8") as dst:
        for line in p.stdout:
            if not line.startswith("{"):
                continue
            dst.write(json.dumps(flatten(json.loads(line)), default=str) + "\n")
            n += 1
            if time.time() - start > timeout:
                p.kill()
                raise VeloError(f"Reading {evtx.name} took too long.")
    if p.returncode not in (0, None):
        raise VeloError(f"Could not read {evtx.name}.")
    return n
