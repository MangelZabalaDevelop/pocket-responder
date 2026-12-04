"""Reports: owner (plain language), technician, Mermaid attack flow, the visual story map + colourful PDF report
(always the same structure), and a hashed evidence package.

Everything here is deterministic: the model only contributes evidence-backed findings; severity, the summary,
the checklist and the layout are computed by code so every case gets the same world-class structure."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .case import Case, now, sha256_file
from .config import HOME
from .phases import BY_KEY, EXFIL, PHASES, STAGES, phase_of, stage_of

RENDER_SCRIPT = Path(__file__).with_name("render_pdf.py")
RENDER_PYTHON = os.environ.get("POCKET_RENDER_PYTHON", "/usr/bin/python3")

# Bidi overrides (e.g. the right-to-left trick in "cod.3aka3.scr") would visually reverse text in a report.
_BIDI = re.compile("[‎‏‪-‮⁦-⁩]")
_CTRL = re.compile("[\x00-\x08\x0b-\x1f\x7f]")


def clean(s) -> str:
    """Make untrusted text safe to display: show hidden direction tricks instead of obeying them."""
    s = _BIDI.sub(lambda m: f"[U+{ord(m.group()):04X}]", str(s))
    return _CTRL.sub("", s)


def _sorted_findings(case: Case) -> list[dict]:
    return sorted(case.state["findings"], key=lambda f: f["time"])


def _label(case: Case, host: str) -> str:
    return case.state["hosts"].get(host, {}).get("label", host)


def _join(items: list[str]) -> str:
    items = list(dict.fromkeys(items))
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _when(ts: str, tz: str) -> dict:
    t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)
    out = {"utc": t.strftime("%Y-%m-%d %H:%M"), "utc_short": t.strftime("%H:%M"),
           "day": t.strftime("%d %b %Y").lstrip("0"), "local": None}
    if tz and tz.upper() != "UTC":
        try:
            from zoneinfo import ZoneInfo
            out["local"] = t.astimezone(ZoneInfo(tz)).strftime("%Y-%m-%d %H:%M %Z")
        except Exception:   # unknown timezone name: keep UTC only
            pass
    return out


# ----------------------------------------------------------------------------------------- analysis (deterministic)
NARRATIVE = {
    "entry": "An intruder first got into {hosts} on {day} at {time} UTC.",
    "execution": "They ran hidden commands on {hosts}.",
    "foothold": "They set up a way to come back automatically on {hosts}.",
    "passwords": "They stole saved passwords on {hosts}.",
    "discovery": "They looked around to learn how your network is organised from {hosts}.",
    "spread": "Using that access they moved on to {hosts}.",
    "data": "They gathered files on {hosts} to take them away.",
    "contact": "Infected computers talked to the intruder's server over the internet from {hosts}.",
    "tracks": "They tried to hide their tracks or switch off protection on {hosts}.",
    "damage": "They damaged or locked data on {hosts}.",
    "other": "Other suspicious activity was seen on {hosts}.",
}

CHECKLIST = [   # (phase key or "*", title, text) in the order they should be done
    ("passwords", "Change passwords from a clean device",
     "Use your phone or a computer that was not affected. Change every password that was used on the affected "
     "computers: email first, then banking, then everything else. Turn on two-step verification."),
    ("foothold", "Have the affected computers wiped and reinstalled",
     "The intruder left a way to come back. Removing single files is not enough: a professional should reinstall "
     "them. The evidence is already sealed, so this can start as soon as you approve."),
    ("spread", "Check every computer, not only the one that showed the problem",
     "The intruder moved between computers. Treat every computer marked as affected in this report the same way."),
    ("data", "Ask your insurer or a lawyer about the files that were gathered",
     "Depending on what those files contain (customer or staff data), you may have to tell customers or "
     "the authorities. This report and the sealed package are the proof they will ask for."),
    ("tracks", "Turn your security protection back on",
     "Make sure Windows security (Defender) is on and up to date on every computer after cleaning."),
    ("damage", "Restore from a backup made before the attack",
     "Do not pay any ransom before speaking to the police and your insurer."),
    ("*", "Tell your bank if banking was used on these computers",
     "They can watch for unusual payments while passwords are being changed."),
    ("*", "Keep this report and the sealed evidence package",
     "Your insurer, IT provider or the police may ask for them. The package's fingerprint (SHA-256) proves it has not "
     "been changed."),
]

ACTION_VERBS = {"isolate_host": "Disconnect {t} from the network", "disable_account": "Lock the account \"{t}\"",
                "block_ip": "Block a suspicious internet address"}

SEVERITY_COLORS = {"Critical": "#B00020", "High": "#E8590C", "Medium": "#E2A100", "No intrusion found": "#76B900"}


def proposal_headline(case: Case, p: dict) -> str:
    target = case.state["hosts"].get(p["target"], {}).get("label", p["target"].split("\\")[-1])
    return ACTION_VERBS.get(p["action"], p["action"]).format(t=clean(target))


def analyse(case: Case) -> dict:
    s = case.state
    tz = _tz()
    findings = _sorted_findings(case)
    keys = [phase_of(f["technique"])["key"] for f in findings]
    present = set(keys)
    compromised = list(dict.fromkeys(f["host"] for f in findings))
    total = len(s["hosts"])

    if not findings:
        severity = "No intrusion found"
    elif "damage" in present or "data" in present or {"passwords", "spread"} <= present:
        severity = "Critical"
    elif present & {"passwords", "spread", "foothold"}:
        severity = "High"
    else:
        severity = "Medium"

    # Plain summary: one sentence per phase, in the order the phases first happened.
    summary, seen = [], []
    first_seen = {}
    for f in findings:
        first_seen.setdefault(f["host"], f["time"])
    if findings and keys[0] != "entry":
        w = _when(findings[0]["time"], tz)
        summary.append(f"An intruder was active on {_label(case, findings[0]['host'])} from {w['day']} at "
                       f"{w['utc_short']} UTC. How they first got in is not shown in the evidence collected.")
    for f, k in zip(findings, keys):
        if k in seen:
            continue
        seen.append(k)
        hosts = [_label(case, x["host"]) for x, kk in zip(findings, keys) if kk == k]
        if k == "spread":   # name the computers they reached, not the one they came from
            reached = [_label(case, h) for h, t in first_seen.items() if h != findings[0]["host"] and t >= f["time"]]
            if reached:
                summary.append(f"Using that access they moved on to {_join(reached)}.")
                continue
        w = _when(f["time"], tz)
        summary.append(NARRATIVE[k].format(hosts=_join(hosts), day=w["day"], time=w["utc_short"]))

    accounts = [clean(i["value"]) for i in s["iocs"] if i["type"] == "account"]
    pending = [p for p in s["proposals"] if p["status"] == "awaiting_owner_approval"]
    exfil = any(f["technique"].upper().split(".")[0] in EXFIL for f in findings)
    kpis = [
        {"title": "Severity", "value": severity, "color": SEVERITY_COLORS[severity]},
        {"title": "Is the intruder still in?",
         "value": ("Possibly: a way back in was found and is not removed yet" if "foothold" in present
                   else "Not confirmed, but the computers are not cleaned yet" if findings else "No signs"),
         "color": "#B00020" if "foothold" in present else "#E8590C" if findings else "#76B900"},
        {"title": "Computers affected", "value": f"{len(compromised)} of {total}",
         "color": "#E8590C" if compromised else "#76B900"},
        {"title": "Passwords",
         "value": ("Stolen" + (f" (accounts: {', '.join(accounts)})" if accounts else "")) if "passwords" in present
         else "No theft found", "color": "#7B2CBF" if "passwords" in present else "#76B900"},
        {"title": "Your files",
         "value": "Taken out of your network" if exfil else "Gathered, possibly taken" if "data" in present
         else "No sign of files taken", "color": "#D6336C" if "data" in present or exfil else "#76B900"},
        {"title": "Evidence", "value": "Sealed and fingerprinted (SHA-256)" if case.verify_journal()
         else "WARNING: journal integrity check failed", "color": "#76B900" if case.verify_journal() else "#B00020"},
    ]
    checklist = [{"title": t, "text": x} for k, t, x in CHECKLIST if k == "*" or k in present] if findings else []
    first = findings[0]["time"] if findings else None
    last = findings[-1]["time"] if findings else None
    return {"severity": severity, "severity_color": SEVERITY_COLORS[severity], "summary": summary,
            "kpis": kpis, "checklist": checklist, "compromised": compromised, "phases_present": seen,
            "pending": len(pending), "window": [first, last]}


def art_label(art: dict) -> str:
    """Short name of an evidence file: the event log channel in live mode, the package in replay mode."""
    name = art.get("name")
    if not name:
        return art["package"]
    return name.removesuffix(".evtx").replace("Microsoft-Windows-", "").replace("%4", "/")


def _tz() -> str:
    try:
        from .config import load_scope
        return load_scope().timezone
    except Exception:
        return "UTC"


def _org() -> str:
    try:
        from .config import load_scope
        return load_scope().organization or "Your business"
    except Exception:
        return "Your business"


def _tools() -> list[str]:
    out = []
    try:
        for line in (HOME / "tools" / "VERSIONS.txt").read_text(encoding="utf-8").splitlines():
            if line.split(" ")[0] in ("velociraptor", "hayabusa") or line.startswith(("duckdb==", "mcp==")):
                out.append(line.strip())
    except OSError:
        pass
    return out


# ----------------------------------------------------------------------------------------- 5-stage view
def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def stages(case: Case) -> dict:
    """The executive answer to 5 questions (how they got in, what they mapped, stole, took out, locked), computed
    from the findings so every report tells it the same way."""
    tz = _tz()
    fs = []
    for n, f in enumerate(_sorted_findings(case), 1):
        fs.append({"n": n, "host": f["host"], "host_label": _label(case, f["host"]), "time": f["time"],
                   "when": _when(f["time"], tz), "phase": phase_of(f["technique"])["key"],
                   "stage": stage_of(f["technique"]), "technique": f["technique"],
                   "title": clean(f.get("plain_title") or phase_of(f["technique"])["label"])})
    # Hidden commands count as part of getting in only until the intruder moves on; later ones are stealth.
    later = [f["time"] for f in fs if f["stage"] not in ("access", "stealth")]
    for f in fs:
        if f["stage"] == "access" and f["phase"] == "execution" and later and f["time"] > min(later):
            f["stage"] = "stealth"
    phases = {f["phase"] for f in fs}
    first_seen: dict[str, str] = {}
    for f in fs:
        first_seen.setdefault(f["host"], f["time"])
    out = []
    for st in STAGES:
        items = [f for f in fs if f["stage"] == st["key"]]
        hosts = list(dict.fromkeys(f["host_label"] for f in items))
        headline, detail = st["none"], ""
        if items:
            if st["key"] == "access":
                f = items[0]
                headline, detail = f["title"], f'{_cap(f["host_label"])}, {f["when"]["utc_short"]} UTC'
            elif st["key"] == "recon":
                spread = [f for f in items if f["phase"] == "spread"]
                if spread:
                    reached = [_label(case, h) for h in first_seen if h != fs[0]["host"]]
                    n = len(reached) or 1
                    headline = f"Reached {n} more computer{'s' if n > 1 else ''}"
                    detail = _cap(_join(reached)) if reached else ""
                else:
                    headline, detail = "Mapped your network", _cap(_join(hosts))
            elif st["key"] == "extract":
                pw, files = "passwords" in {f["phase"] for f in items}, "data" in {f["phase"] for f in items}
                headline = ("Passwords and business files" if pw and files else "Saved passwords" if pw
                            else "Business files")
                detail = _cap(_join(hosts))
            elif st["key"] == "exfil":
                sent = any(f["technique"].upper().split(".")[0] in EXFIL for f in items)
                headline = "Data sent outside" if sent else "Talked to the intruder's server"
                detail = _cap(_join(hosts))
            elif st["key"] == "impact":
                enc = any(f["technique"].upper().startswith("T1486") for f in items)
                headline, detail = ("Files encrypted" if enc else "Data damaged"), _cap(_join(hosts))
        elif st["key"] == "exfil" and "data" in phases:
            headline = "Files were packed, but no transfer was seen"
        out.append({**{k: st[k] for k in ("key", "n", "title", "question", "color")},
                    "status": "confirmed" if items else "not_seen", "headline": clean(headline),
                    "detail": clean(detail),
                    "items": [{"n": f["n"], "title": f["title"], "host_label": f["host_label"]} for f in items]})
    stealth = [{"n": f["n"], "title": f["title"], "host_label": f["host_label"], "phase": f["phase"],
                "color": BY_KEY[f["phase"]]["color"]} for f in fs if f["stage"] == "stealth"]
    return {"stages": out, "stealth": stealth}


# ----------------------------------------------------------------------------------------- text reports
def mermaid(case: Case) -> str:
    """Executive flowchart: the 5 stages left to right, red when confirmed, grey when not seen."""
    sd = stages(case)
    lines = ["flowchart LR"]
    for s in sd["stages"]:
        steps = ", ".join(str(i["n"]) for i in s["items"][:6])
        body = f'{s["n"]}. {s["title"].upper()}<br/><b>{_esc(s["headline"])}</b>'
        if s["detail"]:
            body += f'<br/>{_esc(s["detail"])}'
        if steps:
            body += f'<br/><i>steps {steps}</i>'
        lines.append(f'  S{s["n"]}["{body}"]:::{"hit" if s["status"] == "confirmed" else "miss"}')
    lines.append("  S1 --> S2 --> S3 --> S4 --> S5")
    if sd["stealth"]:
        hid = "<br/>".join(f'{i["n"]}. {_esc(i["title"])}' for i in sd["stealth"][:6])
        lines.append(f'  H["STAYED HIDDEN<br/>{hid}"]:::hide')
        lines.append("  S1 -.- H")
    lines += ["  classDef hit fill:#D7263D,color:#ffffff,stroke:#000000,stroke-width:2px",
              "  classDef miss fill:#F1F3F5,color:#868E96,stroke:#ADB5BD,stroke-dasharray:4 3",
              "  classDef hide fill:#000000,color:#76B900,stroke:#76B900"]
    return "\n".join(lines)


def _esc(s: str) -> str:
    return clean(s).replace('"', "'").replace("\n", " ")


def owner_report(case: Case, a: dict) -> str:
    s = case.state
    out = [f"# What happened (case {s['id']})", "",
           f"**Severity:** {a['severity']}", "",
           f"**What you told us:** \"{clean(s['story'])}\"", "", "## In short", "", " ".join(a["summary"]) or
           "No signs of an intruder were found in the evidence collected.", "",
           "![The attack in 5 stages](story_map.png)", "", "## The attack in 5 stages", ""]
    for st in stages(case)["stages"]:
        mark = st["headline"] + (f" ({st['detail']})" if st["detail"] else "")
        out.append(f"{st['n']}. **{st['title']}: {st['question']}** {mark}.")
    out += ["", "## The story, step by step", ""]
    for n, f in enumerate(_sorted_findings(case), 1):
        out.append(f"{n}. **{f['time'][:16].replace('T', ' ')} UTC, {_label(case, f['host'])}, "
                   f"{phase_of(f['technique'])['label'].lower()}.** {clean(f['plain_explanation'])}")
    if s["proposals"]:
        out += ["", "## What we recommend now (needs your approval)", ""]
        for p in s["proposals"]:
            out.append(f"- **{proposal_headline(case, p)}.** {clean(p['plain_reason'])} "
                       f"*(status: {p['status'].replace('_', ' ')})*")
    if a["checklist"]:
        out += ["", "## Your recovery checklist", ""]
        out += [f"{i}. **{c['title']}.** {c['text']}" for i, c in enumerate(a["checklist"], 1)]
    out += ["", "Every statement above is backed by evidence listed in the technician report."]
    return "\n".join(out)


def technician_report(case: Case, stats: dict) -> str:
    s = case.state
    out = [f"# Technical incident report ({s['id']})", "",
           f"- Opened: {s['opened_at']}  ·  Mode: {s['mode']}  ·  Generated: {now()}",
           f"- Events ingested: {stats.get('events', 0):,}  ·  Sigma/Hayabusa detections: {stats.get('detections', 0):,}",
           f"- Journal hash chain intact: **{case.verify_journal()}**", "",
           "## Findings (chronological)", "", "| ID | Time (UTC) | Host | Tactic | ATT&CK | Finding | Evidence |",
           "|---|---|---|---|---|---|---|"]
    for f in _sorted_findings(case):
        out.append(f"| {f['id']} | {f['time']} | {f['host']} | {phase_of(f['technique'])['tactic']} | {f['technique']} "
                   f"| {clean(f['title'])} | {', '.join(f['evidence_ids'])} |")
    out += ["", "## Indicators of compromise", "", "| Type | Value | Evidence |", "|---|---|---|"]
    for i in s["iocs"]:
        out.append(f"| {i['type']} | `{clean(i['value'])}` | {', '.join(i['evidence_ids'])} |")
    out += ["", "## Containment proposals", ""]
    for p in s["proposals"] or [{"id": "-", "action": "none", "target": "-", "status": "-", "reason": "-"}]:
        out.append(f"- {p['id']}: `{p['action']}` on `{clean(p['target'])}` ({p['status']}). {clean(p['reason'])}")
    out += ["", "## Evidence vault (chain of custody)", "", "| Artifact | Host | Package | SHA-256 | Bytes | Collected |", "|---|---|---|---|---|---|"]
    for art in s["artifacts"]:
        out.append(f"| {art['id']} | {art['host']} | {art_label(art)} | `{art['sha256']}` | {art['bytes']:,} | {art['collected_at']} |")
    out += ["", "## Attack flow", "", "```mermaid", mermaid(case), "```"]
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- visual report
def payload(case: Case, stats: dict, a: dict) -> dict:
    s, tz = case.state, _tz()
    findings = []
    for n, f in enumerate(_sorted_findings(case), 1):
        ph = phase_of(f["technique"])
        findings.append({
            "n": n, "id": f["id"], "time": f["time"], "when": _when(f["time"], tz), "host": f["host"],
            "host_label": _label(case, f["host"]), "technique": f["technique"], "tactic": ph["tactic"],
            "phase": ph["key"], "phase_label": ph["label"], "color": ph["color"],
            "title": clean(f["title"]), "plain_title": clean(f.get("plain_title") or ph["label"]),
            "plain": clean(f["plain_explanation"]), "evidence_ids": f["evidence_ids"],
            "warnings": [clean(w) for w in f.get("warnings", [])]})
    hosts = []
    for name, h in s["hosts"].items():
        status = "compromised" if name in a["compromised"] else "clean" if h.get("collected") else "not_checked"
        hosts.append({"name": name, "label": h["label"], "role": h.get("role", "computer"), "status": status,
                      "first": next((f["time"] for f in findings if f["host"] == name), None),
                      "phases": list(dict.fromkeys(f["phase_label"] for f in findings if f["host"] == name))})
    return {
        "case_id": s["id"], "organization": clean(_org()), "story": clean(s["story"]), "opened_at": s["opened_at"],
        "generated_at": now(), "mode": s["mode"], "timezone": tz, "analysis": a, "findings": findings,
        "hosts": hosts, "phases": [{**BY_KEY[k], "techniques": None} for k in a["phases_present"]],
        **stages(case),
        "all_phases": [{"key": p["key"], "label": p["label"], "color": p["color"]} for p in PHASES],
        "iocs": [{**i, "value": clean(i["value"]), "note": clean(i.get("note", ""))} for i in s["iocs"]],
        "proposals": [{**p, "headline": proposal_headline(case, p), "plain_reason": clean(p["plain_reason"]),
                       "reason": clean(p["reason"])} for p in s["proposals"]],
        "artifacts": [{**art, "label": art_label(art)} for art in s["artifacts"]], "stats": stats, "journal_ok": case.verify_journal(), "tools": _tools(),
    }


def render_visual(case: Case, data: dict) -> dict:
    """Draw the story map (PNG) and the PDF in a separate process (system Python with reportlab + cairo)."""
    rep = case.dir / "reports"
    pj = case.dir / "work" / "report_payload.json"
    pj.write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
    py = RENDER_PYTHON if Path(RENDER_PYTHON).exists() else sys.executable
    try:
        r = subprocess.run([py, "-I", str(RENDER_SCRIPT), str(pj), str(rep)], capture_output=True, text=True,
                           timeout=240)
    except subprocess.TimeoutExpired:
        return {"error": "The PDF renderer timed out."}
    if r.returncode != 0:
        return {"error": (r.stderr or r.stdout).strip()[-800:]}
    return json.loads(r.stdout.strip().splitlines()[-1])


def build(case: Case, stats: dict) -> dict:
    rep = case.dir / "reports"
    rep.mkdir(exist_ok=True)
    a = analyse(case)
    files = {"owner_report.md": owner_report(case, a), "technician_report.md": technician_report(case, stats),
             "attack_flow.mmd": mermaid(case)}
    for name, text in files.items():
        (rep / name).write_text(text, encoding="utf-8")
    visual = render_visual(case, payload(case, stats, a))
    extra = [Path(visual[k]) for k in ("pdf", "story_map") if visual.get(k)]

    # evidence package: vault + case state + journal + reports, with SHA256SUMS
    pkg = rep / f"{case.state['id']}_evidence_package.zip"
    members = [p for p in (case.dir / "vault").rglob("*") if p.is_file()]
    members += [case.state_file, case.journal_file] + [rep / n for n in files] + extra
    sums = "\n".join(f"{sha256_file(p)}  {p.relative_to(case.dir)}" for p in members)
    (rep / "SHA256SUMS").write_text(sums + "\n", encoding="utf-8")
    with zipfile.ZipFile(pkg, "w", zipfile.ZIP_DEFLATED) as z:
        for p in members + [rep / "SHA256SUMS"]:
            z.write(p, p.relative_to(case.dir))
    result = {"severity": a["severity"],
              "pdf_report": visual.get("pdf"), "story_map": visual.get("story_map"),
              "owner_report": str(rep / "owner_report.md"), "technician_report": str(rep / "technician_report.md"),
              "mermaid": str(rep / "attack_flow.mmd"), "evidence_package": str(pkg),
              "evidence_package_sha256": sha256_file(pkg)}
    if visual.get("error"):
        result["visual_report_error"] = visual["error"]
    with case.update() as st:
        st["reports"].append({"time": now(), **result})
    case.journal("report_generated", result)
    return result
