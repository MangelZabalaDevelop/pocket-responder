"""Case store: case.json (live state for the war room), hash-chained journal,
read-only evidence vault with SHA-256, and the DuckDB evidence database."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import duckdb

from .config import HOME

CASES = HOME / "cases"
ACTIVE = CASES / "ACTIVE"
LOCK = threading.RLock()

ID_RE = re.compile(r"^(E\d{7}|D\d{7}|A\d{3})$")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Case:
    def __init__(self, case_dir: Path):
        self.dir = case_dir
        self.state_file = case_dir / "case.json"
        self.journal_file = case_dir / "journal.jsonl"
        self.vault = case_dir / "vault"
        self.work = case_dir / "work"
        self.db_path = case_dir / "evidence.duckdb"
        self.state = json.loads(self.state_file.read_text(encoding="utf-8"))

    # ---------- lifecycle ----------
    @classmethod
    def create(cls, story: str, mode: str, hosts: dict) -> "Case":
        with LOCK:
            CASES.mkdir(parents=True, exist_ok=True)
            case_id = "CASE-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
            d = CASES / case_id
            for sub in ("vault", "work", "reports"):
                (d / sub).mkdir(parents=True, exist_ok=True)
            state = {
                "id": case_id, "opened_at": now(), "story": story, "mode": mode, "status": "investigating",
                "hosts": hosts, "artifacts": [], "findings": [], "iocs": [], "proposals": [],
                "reports": [], "activity": [],
            }
            (d / "case.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
            ACTIVE.write_text(case_id, encoding="utf-8")
            c = cls(d)
            c.journal("case_open", {"story": story, "mode": mode})
            return c

    @classmethod
    def active(cls) -> "Case | None":
        if not ACTIVE.exists():
            return None
        d = CASES / ACTIVE.read_text(encoding="utf-8").strip()
        return cls(d) if (d / "case.json").exists() else None

    # ---------- persistence ----------
    def save(self) -> None:
        with LOCK:
            tmp = self.state_file.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(self.state, indent=2, default=str), encoding="utf-8")
            os.replace(tmp, self.state_file)

    @contextmanager
    def update(self):
        """Atomic read-modify-write of case.json. Tools can run in parallel threads, so every change
        reloads the latest state under the lock, applies the change and saves before releasing it."""
        with LOCK:
            self.state = json.loads(self.state_file.read_text(encoding="utf-8"))
            yield self.state
            self.save()

    def journal(self, action: str, data: dict) -> str:
        """Append a hash-chained entry. Each entry commits to the previous one."""
        with LOCK:
            prev, seq = "0" * 64, 0
            if self.journal_file.exists():
                lines = self.journal_file.read_text(encoding="utf-8").splitlines()
                if lines:
                    last = json.loads(lines[-1])
                    prev, seq = last["hash"], last["seq"] + 1
            entry = {"seq": seq, "time": now(), "action": action, "data": data, "prev": prev}
            entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True, default=str).encode()).hexdigest()
            with open(self.journal_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
            return entry["hash"]

    def verify_journal(self) -> bool:
        prev = "0" * 64
        for line in self.journal_file.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            h = e.pop("hash")
            if e["prev"] != prev or hashlib.sha256(json.dumps(e, sort_keys=True, default=str).encode()).hexdigest() != h:
                return False
            prev = h
        return True

    def activity(self, tool: str, summary: str, agent: str = "lead", kind: str = "working") -> None:
        """Short human-readable line for the War Room: which crew member did what."""
        with self.update() as st:
            st["activity"].append({"time": now(), "tool": tool, "summary": summary, "agent": agent, "kind": kind})
            st["activity"] = st["activity"][-200:]

    # ---------- evidence vault ----------
    def add_artifact(self, host: str, package: str, file: Path, source: str, name: str = "",
                     source_sha256: str = "") -> dict:
        """Seal one evidence file. source_sha256: the fingerprint taken where the file came from (live mode:
        on the computer itself), recorded next to the vault fingerprint so anyone can check the copy."""
        with LOCK:
            digest = sha256_file(file)
            os.chmod(file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)   # read-only in the vault
            self.state = json.loads(self.state_file.read_text(encoding="utf-8"))
            art_id = f"A{len(self.state['artifacts']) + 1:03d}"
            art = {"id": art_id, "host": host, "package": package, "file": str(file.relative_to(self.dir)),
                   "sha256": digest, "bytes": file.stat().st_size, "collected_at": now(), "source": source}
            if name:
                art["name"] = name
            if source_sha256:
                art.update(source_sha256=source_sha256.lower(), matches_source=digest == source_sha256.lower())
            self.state["artifacts"].append(art)
            self.save()
            self.journal("evidence_collected", art)
            return art

    # ---------- database ----------
    def db_write(self) -> duckdb.DuckDBPyConnection:
        return duckdb.connect(str(self.db_path))

    def db_read(self) -> duckdb.DuckDBPyConnection:
        """Read-only, no file/network access, configuration locked: safe for model-written SQL."""
        return duckdb.connect(str(self.db_path), read_only=True,
                              config={"enable_external_access": "false", "lock_configuration": "true"})

    def has_db(self) -> bool:
        return self.db_path.exists()

    # ---------- evidence-ID validation (anti-hallucination) ----------
    def resolve_ids(self, ids: list[str]) -> tuple[dict, list[str]]:
        """Return ({id: {host, ts, raw}}, [unknown ids])."""
        found, unknown = {}, []
        ev = [i for i in ids if i.startswith("E")]
        de = [i for i in ids if i.startswith("D")]
        for i in ids:
            if not ID_RE.match(i):
                unknown.append(i)
        for a in self.state["artifacts"]:
            if a["id"] in ids:
                found[a["id"]] = {"host": a["host"], "ts": None, "raw": json.dumps(a)}
        if self.has_db() and (ev or de):
            with LOCK:
                con = self.db_read()
                try:
                    if ev:
                        for r in con.execute("SELECT id, host, ts, raw::VARCHAR FROM events WHERE list_contains(?::VARCHAR[], id)", [ev]).fetchall():
                            found[r[0]] = {"host": r[1], "ts": r[2], "raw": r[3]}
                    if de:
                        for r in con.execute("SELECT id, host, ts, raw::VARCHAR FROM detections WHERE list_contains(?::VARCHAR[], id)", [de]).fetchall():
                            found[r[0]] = {"host": r[1], "ts": r[2], "raw": r[3]}
                finally:
                    con.close()
        unknown += [i for i in ids if ID_RE.match(i) and i not in found]
        return found, unknown
