"""Live mode collection from one computer in scope.

Ask the computer's Velociraptor client for its event logs, seal every file read-only in the vault and check it
against the SHA-256 the client computed on the computer itself, then parse, detect and load the events exactly
like replay evidence. Nothing on the computer is changed."""
from __future__ import annotations

from . import ingest, velo
from .case import LOCK, Case
from .config import Host


def collect_logs(c: Case, h: Host, package: str = "logs") -> dict:
    client = velo.client_for(h.name, h.address)
    if client is None:
        return {"host": h.name, "error": f"{h.label} does not have the Pocket Responder client (Velociraptor) yet. "
                "The owner's IT person installs it once (README, Live mode). Continue with the other computers."}
    if not client["online"]:
        return {"host": h.name, "error": f"{h.label} is {velo.agent_status(client)}. Ask the owner to turn it on "
                "and connect it to the network, then try again. Continue with the other computers."}

    c.activity("evidence_collect", f"Asking {h.label} for a copy of its event logs…")
    flow = velo.collect(client["client_id"])
    c.journal("collection_requested", {"host": h.name, "client_id": client["client_id"], "flow_id": flow,
                                       "artifact": velo.ARTIFACT})
    velo.wait(client["client_id"], flow, progress=lambda st: c.activity(
        "evidence_collect", f"{h.label}: {st.get('files') or 0} log files received so far…"))
    vault_dir = c.vault / h.name / package
    files = velo.fetch(client["client_id"], flow, vault_dir)
    if not files:
        return {"host": h.name, "events": 0, "note": "The computer sent no event logs."}

    arts = [c.add_artifact(h.name, package, f["path"], source=f"velociraptor:{client['client_id']}/{flow}",
                           name=f["name"], source_sha256=f["client_sha256"]) for f in files]
    bad = [a["name"] for a in arts if not a["matches_source"]]
    c.activity("evidence_collect", f"{h.label}: {len(arts)} log files sealed. " + (
        "Every fingerprint matches the one taken on the computer." if not bad else
        f"Warning: {len(bad)} files changed on the way and are kept apart."))

    loads = []
    for art, f in zip(arts, files):
        out = c.work / h.name / (f["name"] + ".jsonl")
        out.parent.mkdir(parents=True, exist_ok=True)
        if velo.evtx_to_jsonl(f["path"], out):
            loads.append((art["id"], out))
    c.activity("evidence_collect", f"Checking the events from {h.label} against thousands of known attack patterns…")
    det_file = c.work / f"{h.name}_{package}_hayabusa.jsonl"
    ingest.run_hayabusa(vault_dir, det_file)

    ids = [a["id"] for a in arts]
    with LOCK:
        con = c.db_write()
        try:
            ev = {aid: ingest.load_events(con, path, aid) for aid, path in loads}
            det = ingest.load_detections(con, det_file, ids[0], by_file={a["name"]: a["id"] for a in arts})
            per_art = dict(con.execute("SELECT artifact, count(*) FROM detections WHERE list_contains(?, artifact) "
                                       "GROUP BY 1", [ids]).fetchall())
            levels = dict(con.execute("SELECT level, count(*) FROM detections WHERE list_contains(?, artifact) "
                                      "GROUP BY 1", [ids]).fetchall())
            # the evidence came from this computer's own client: older events may carry a name it had before
            # being renamed, so file everything under the scope name (the original stays in raw->>'Hostname')
            con.execute("UPDATE events SET host = ? WHERE list_contains(?, artifact)", [h.name, ids])
            con.execute("UPDATE detections SET host = ? WHERE list_contains(?, artifact)", [h.name, ids])
            span = con.execute("SELECT min(ts), max(ts) FROM events WHERE list_contains(?, artifact)", [ids]).fetchone()
        finally:
            con.close()
    with c.update() as st:
        st["hosts"][h.name]["collected"].append(package)
        for a in st["artifacts"]:
            if a["id"] in ids:
                a.update({"events": ev.get(a["id"], 0), "detections": per_art.get(a["id"], 0)})
    total = sum(ev.values())
    c.journal("evidence_ingested", {"host": h.name, "artifacts": ids, "events": total, "detections": det})
    c.activity("evidence_collect", f"{h.label}: {total:,} events sealed, {det:,} suspicious patterns flagged.")
    return {"host": h.name, "artifact_ids": ids, "files": len(arts), "fingerprints_match": not bad,
            "events": total, "detections": det, "detections_by_level": levels,
            "time_span_utc": [str(span[0]), str(span[1])],
            "next": "Call detections_summary to see what stands out."}
