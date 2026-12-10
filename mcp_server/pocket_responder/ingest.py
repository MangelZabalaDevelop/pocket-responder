"""Ingestion: raw Windows event JSON -> normalized DuckDB `events`; Hayabusa (Sigma) -> `detections`."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .config import tool_path

LEVELS = {"crit": 4, "critical": 4, "high": 3, "med": 2, "medium": 2, "low": 1, "info": 0, "informational": 0}

SCHEMA = """
CREATE SEQUENCE IF NOT EXISTS ev_seq START 1;
CREATE SEQUENCE IF NOT EXISTS det_seq START 1;
CREATE TABLE IF NOT EXISTS events (
  id VARCHAR PRIMARY KEY, ts TIMESTAMP, host VARCHAR, channel VARCHAR, event_id INTEGER,
  record_number BIGINT, "user" VARCHAR, image VARCHAR, parent_image VARCHAR, command_line VARCHAR,
  parent_command_line VARCHAR, target VARCHAR, src_ip VARCHAR, dest_ip VARCHAR, dest_port INTEGER,
  logon_type INTEGER, hashes VARCHAR, message VARCHAR, artifact VARCHAR, raw JSON);
CREATE TABLE IF NOT EXISTS detections (
  id VARCHAR PRIMARY KEY, ts TIMESTAMP, host VARCHAR, level VARCHAR, level_num INTEGER, rule VARCHAR,
  rule_id VARCHAR, mitre_tactics VARCHAR, mitre_tags VARCHAR, channel VARCHAR, event_id INTEGER,
  record_id BIGINT, event_ref VARCHAR, details VARCHAR, artifact VARCHAR, raw JSON);
"""


def extract_host_events(dataset: Path, host: str, out: Path) -> int:
    """Dataset (replay) mode: copy one host's events from the recorded dataset, byte for byte."""
    n = 0
    prefix = host.upper()
    with open(dataset, "rb") as src, open(out, "wb") as dst:
        for line in src:
            try:
                h = json.loads(line).get("Hostname", "")
            except ValueError:
                continue
            if h.split(".")[0].upper() == prefix:
                dst.write(line)
                n += 1
    return n


def load_events(con, path: Path, artifact: str) -> int:
    con.execute(SCHEMA)
    before = con.execute("SELECT count(*) FROM events").fetchone()[0]
    con.execute(f"""
    INSERT INTO events
    SELECT 'E' || lpad(nextval('ev_seq')::VARCHAR, 7, '0'),
      try_cast(left(replace(replace(j->>'@timestamp','T',' '),'Z',''), 26) AS TIMESTAMP),
      upper(split_part(j->>'Hostname', '.', 1)),
      j->>'Channel', try_cast(j->>'EventID' AS INTEGER), try_cast(j->>'RecordNumber' AS BIGINT),
      coalesce(j->>'User', j->>'TargetUserName', j->>'SubjectUserName'),
      coalesce(j->>'Image', j->>'NewProcessName', j->>'SourceImage'),
      coalesce(j->>'ParentImage', j->>'ParentProcessName'),
      coalesce(j->>'CommandLine', j->>'ProcessCommandLine'),
      j->>'ParentCommandLine',
      coalesce(j->>'TargetFilename', j->>'TargetObject', j->>'TargetImage', j->>'ImageLoaded',
               j->>'ServiceName', j->>'TaskName', j->>'ShareName', j->>'DestinationHostname', j->>'QueryName'),
      coalesce(j->>'SourceIp', j->>'IpAddress'), j->>'DestinationIp', try_cast(j->>'DestinationPort' AS INTEGER),
      try_cast(j->>'LogonType' AS INTEGER), j->>'Hashes', j->>'Message', ?, j
    FROM (SELECT json AS j FROM read_ndjson_objects(?, maximum_object_size=20000000))
    """, [artifact, str(path)])
    return con.execute("SELECT count(*) FROM events").fetchone()[0] - before


def run_hayabusa(source: Path, out: Path) -> None:
    """Sigma + Hayabusa rules over the collected events. Minimum level: low.
    source: a JSON lines file (replay mode) or a folder of .evtx event logs (live mode)."""
    inp = ["-d", str(source)] if source.is_dir() else ["-J", "-f", str(source)]
    cmd = [str(tool_path("hayabusa")), "dfir-timeline", *inp, "-o", str(out),
           "-t", "jsonl", "-p", "verbose", "-m", "low", "-w", "-q", "-Q", "-C", "-O"]
    subprocess.run(cmd, check=True, cwd=tool_path("hayabusa").parent,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)


def load_detections(con, path: Path, artifact: str, by_file: dict[str, str] | None = None) -> int:
    """by_file (live mode): {event log file name: artifact ID}, so every hit points to the sealed file it came from."""
    con.execute(SCHEMA)
    if not path.exists() or path.stat().st_size == 0:
        return 0
    before = con.execute("SELECT count(*) FROM detections").fetchone()[0]
    lvl = " ".join(f"WHEN '{k}' THEN {v}" for k, v in LEVELS.items())
    con.execute(f"""
    INSERT INTO detections
    SELECT 'D' || lpad(nextval('det_seq')::VARCHAR, 7, '0'),
      try_cast(left(replace(replace(j->>'Timestamp','T',' '),'Z',''), 26) AS TIMESTAMP),
      upper(split_part(j->>'Computer', '.', 1)),
      j->>'Level', CASE lower(j->>'Level') {lvl} ELSE 0 END,
      j->>'RuleTitle', j->>'RuleID', (j->'MitreTactics')::VARCHAR, (j->'MitreTags')::VARCHAR,
      j->>'Channel', try_cast(j->>'EventID' AS INTEGER), try_cast(j->>'RecordID' AS BIGINT), NULL,
      (j->'Details')::VARCHAR, ?, j
    FROM (SELECT json AS j FROM read_ndjson_objects(?, maximum_object_size=20000000))
    """, [artifact, str(path)])
    arts = [artifact]
    for name, aid in (by_file or {}).items():
        con.execute("UPDATE detections SET artifact = ? WHERE artifact = ? AND ends_with(lower(raw->>'EvtxFile'), ?)",
                    [aid, artifact, "/" + name.lower()])
        arts.append(aid)
    # link each detection to the exact source event (same file, host, record number and event id)
    con.execute("""
    UPDATE detections SET event_ref = m.eid FROM (
      SELECT d.id did, min(e.id) eid FROM detections d JOIN events e
        ON e.artifact = d.artifact AND e.host = d.host AND e.record_number = d.record_id AND e.event_id = d.event_id
      WHERE list_contains(?, d.artifact) GROUP BY d.id) m
    WHERE detections.id = m.did""", [arts])
    return con.execute("SELECT count(*) FROM detections").fetchone()[0] - before
