"""Live-mode check over stdio, the way Perplexity talks to the responder server. No AI model involved.

Lists the computers in the live scope with the state of their Pocket Responder client, answers the permission form
with "Allow" for the computers named on the command line, collects their event logs and shows what was sealed and
flagged. With no computer named it only lists them.

    POCKET_HOME=$PWD .venv/bin/python tests/live_client.py [CASHIER-PC ...]
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from mcp import types
from mcp.client.client import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[1]
HOSTS = sys.argv[1:]
forms: list[str] = []


async def allow(context, params) -> types.ElicitResult:
    forms.append(params.message)
    return types.ElicitResult(action="accept", content={"decision": "Allow"})


def data(res) -> dict:
    text = "".join(getattr(c, "text", "") for c in res.content)
    try:
        return json.loads(text)
    except ValueError:
        return {"_text": text}


async def main() -> int:
    env = dict(os.environ)
    env.setdefault("POCKET_HOME", str(ROOT))
    env.setdefault("POCKET_SCOPE", "config/scope.live.yaml")
    env.setdefault("POCKET_WARROOM_OPEN", "0")
    params = StdioServerParameters(command=sys.executable, args=["-m", "pocket_responder.server"],
                                   cwd=str(ROOT / "mcp_server"), env=env)
    ok = True
    async with Client(params, read_timeout_seconds=3600, elicitation_callback=allow) as cl:
        call = lambda name, args={}: cl.call_tool(name, args)  # noqa: E731
        r = data(await call("case_open", {"story": "Live-mode check of the Rosa's Bakery lab."}))
        print("case:", r.get("case_id"), "mode:", r.get("mode"))
        r = data(await call("hosts_list"))
        for h in r.get("hosts", []):
            print(f"  {h['host']:<11} {h.get('client', '?'):<40} {h['label']}")
        if r.get("next"):
            print("  next:", r["next"])
        for host in HOSTS:
            r = data(await call("access_authorize", {"host": host}))
            print(f"\n{host}: permission form shown: {bool(forms)}, authorized: {r.get('authorized')} ({r.get('by') or r.get('note') or r.get('error')})")
            if not r.get("authorized"):
                ok = False
                continue
            t = time.time()
            r = data(await call("evidence_collect", {"host": host}))
            print(f"  evidence_collect ({time.time() - t:.0f}s):", json.dumps({k: v for k, v in r.items() if k != "next"})[:900])
            ok = ok and "error" not in r and r.get("fingerprints_match") is True
            s = data(await call("detections_summary", {"host": host, "min_level": "medium", "top": 8}))
            print("  totals by level:", s.get("totals_by_level"))
            for rule in s.get("rules", []):
                print(f"    {rule['level']:<5} {rule['count']:>5}  {rule['rule'][:80]}  e.g. {rule['sample_event_ids'][:1]}")
        st = data(await call("case_status"))
        print("\ncase:", st.get("case_id"), "events:", st.get("events"), "detections:", st.get("detections"),
              "journal intact:", st.get("journal_intact"))
        ok = ok and st.get("journal_intact") is True
    return 0 if ok else 1


sys.exit(asyncio.run(main()))
