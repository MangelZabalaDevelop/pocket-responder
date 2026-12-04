"""Self-test of the responder MCP server over stdio, exactly as Perplexity talks to it. No AI model involved.

Replays the recorded attack on one computer through every tool and checks the safety guards:
read-only SQL, invented evidence IDs, unproven exfiltration claims, duplicate steps, IOCs that are not in the
evidence, and the final PDF report. Exit code 0 means every check passed.

    POCKET_HOME=$PWD .venv/bin/python tests/smoke_client.py [--quiet]
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from mcp.client.client import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[1]
QUIET = "--quiet" in sys.argv
results: list[tuple[bool, str]] = []


def data(res) -> dict:
    text = "".join(getattr(c, "text", "") for c in res.content)
    try:
        return json.loads(text)
    except ValueError:
        return {"_text": text}


def check(ok: bool, what: str, detail: object = "") -> None:
    results.append((bool(ok), what))
    mark = "\033[32mPASS\033[0m" if ok else "\033[31mFAIL\033[0m"
    print(f"  {mark}  {what}")
    if not ok or not QUIET:
        if detail:
            print("        " + json.dumps(detail, default=str)[:400])


async def main() -> int:
    env = dict(os.environ)
    env.setdefault("POCKET_HOME", str(ROOT))
    env.setdefault("POCKET_WARROOM_OPEN", "0")
    params = StdioServerParameters(command=sys.executable, args=["-m", "pocket_responder.server"],
                                   cwd=str(ROOT / "mcp_server"), env=env)
    t0 = time.time()
    async with Client(params, read_timeout_seconds=900) as cl:
        call = lambda name, args={}: cl.call_tool(name, args)  # noqa: E731
        tools = [t.name for t in (await cl.list_tools()).tools]
        check(len(tools) >= 14 and "finding_record" in tools, f"server exposes {len(tools)} tools", tools)

        r = data(await call("case_open", {"story": "My computer is acting strange and files changed."}))
        check(r.get("case_id", "").startswith("CASE-"), "case_open creates a case", r)
        r = data(await call("hosts_list"))
        check(len(r.get("hosts", [])) == 4, "hosts_list returns the 4 machines in scope", r.get("mode"))

        t = time.time()
        r = data(await call("evidence_collect", {"host": "SCRANTON"}))
        check(r.get("events", 0) > 1000 and r.get("detections", 0) > 0 and len(r.get("sha256", "")) == 64,
              f"evidence_collect seals and scans the front-office computer ({time.time() - t:.0f}s)",
              {k: r.get(k) for k in ("events", "detections", "sha256")})

        s = data(await call("detections_summary", {"min_level": "high", "top": 5}))
        check(bool(s.get("rules")), "detections_summary finds high severity patterns", len(s.get("rules", [])))
        r = data(await call("events_query", {"sql": "SELECT id, ts, image FROM events WHERE event_id=1 LIMIT 3"}))
        check("rows" in r or "error" not in r, "events_query runs a read-only SELECT", r)
        r = data(await call("events_query", {"sql": "DELETE FROM events"}))
        check("error" in r or r.get("rejected"), "events_query blocks writes", r)
        r = data(await call("events_query", {"sql": "SELECT * FROM read_text('/etc/passwd')"}))
        check("error" in r or r.get("rejected"), "events_query blocks reading files outside the evidence", r)

        r = data(await call("finding_record", {"title": "x", "technique": "T1059.001", "host": "SCRANTON",
                                               "time": "2020-05-02 02:58:00", "evidence_ids": ["E9999999"],
                                               "plain_explanation": "x"}))
        check(r.get("rejected"), "finding_record rejects an invented evidence ID", r)

        rule = next((x for x in s.get("rules", []) if x.get("sample_event_ids")), None)
        check(rule is not None, "a real detection with evidence IDs is available")
        if rule:
            ev, det, ts = rule["sample_event_ids"][0], rule["sample_detection_ids"][0], rule["first_utc"]
            base = {"technique": "T1059.001", "host": "SCRANTON", "time": ts, "evidence_ids": [ev, det]}
            r = data(await call("finding_record", {**base, "title": rule["rule"], "plain_title": "Hidden program ran",
                                                   "plain_explanation": "Someone ran a hidden program — fast."}))
            check(r.get("rejected"), "owner text with AI-style dashes is rejected (humanizer rules)", r)
            r = data(await call("finding_record", {**base, "title": rule["rule"], "plain_title": "Hidden program ran",
                                                   "plain_explanation": "Someone ran a hidden program on the front-office computer."}))
            check(r.get("recorded"), "finding_record accepts a step backed by real evidence", r)
            r = data(await call("finding_record", {**base, "title": rule["rule"] + " again", "plain_title": "Hidden program ran",
                                                   "plain_explanation": "Someone ran a hidden program on the front-office computer."}))
            check(r.get("rejected"), "the same step cannot be recorded twice", r)
            r = data(await call("finding_record", {**base, "technique": "T1041", "title": "Data sent to the attacker",
                                                   "plain_title": "Files sent out",
                                                   "plain_explanation": "The intruder sent your files out of the network."}))
            check(r.get("rejected"), "a 'files were sent out' claim without network proof is rejected", r)
            r = data(await call("ioc_record", {"type": "ip", "value": "203.0.113.77", "evidence_ids": [ev]}))
            check(r.get("rejected"), "ioc_record rejects an indicator that is not in the evidence", r)
            q = data(await call("events_query", {"sql": "SELECT id FROM events WHERE image ILIKE '%powershell.exe' LIMIT 1"}))
            ps = next((w for w in json.dumps(q).replace('"', " ").split() if w[:1] == "E" and w[1:].isdigit()), ev)
            r = data(await call("ioc_record", {"type": "process", "value": "powershell.exe", "evidence_ids": [ps]}))
            check(r.get("recorded"), "ioc_record accepts an indicator found in the evidence", r)

        r = data(await call("containment_propose", {"action": "isolate_host", "target": "SCRANTON", "reason": "Active C2",
                                                    "plain_reason": "Disconnect the front-office computer from the network for now."}))
        check("awaiting" in json.dumps(r), "containment is only proposed, it waits for the owner's approval", r)
        r = data(await call("crew_post", {"agent": "Log Analyst", "kind": "found", "message": "Self-test post."}))
        check("error" not in r, "crew_post reaches the War Room", r)
        r = data(await call("report_generate"))
        pdf = next((p for p in json.dumps(r).split('"') if p.endswith(".pdf")), "")
        check(pdf and Path(pdf).exists(), "report_generate writes the PDF report", pdf or r)

    ok = all(x for x, _ in results)
    print(f"\n{sum(x for x, _ in results)}/{len(results)} checks passed in {time.time() - t0:.0f}s")
    return 0 if ok else 1


sys.exit(asyncio.run(main()))
