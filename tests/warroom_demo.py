"""Feed the War Room with a scripted crew conversation on the active case (for testing the view).

Usage, from mcp_server/ with a case open and the War Room showing:
    ../.venv/bin/python ../tests/warroom_demo.py
"""
import sys
import time

sys.path.insert(0, ".")
from pocket_responder.case import Case  # noqa: E402

SCRIPT = [
    ("lead", "working", "Case open. Sealing the event logs of all 4 computers."),
    ("lead", "handoff", "Wave 1: Log Analyst on the timeline, Reverse Engineer on the files, Threat Intel on ATT&CK."),
    ("log", "working", "Reading 131,119 events from the front-office computer."),
    ("reverse", "working", "Looking at the program that started from the Downloads folder."),
    ("intel", "working", "Mapping the critical detections to MITRE ATT&CK."),
    ("log", "found", "02:55 UTC: a file disguised with a reversed name ran on the front-office computer (E0000038)."),
    ("reverse", "found", "The name hides .scr behind a right-to-left trick. It is a program, not a document (E0000038)."),
    ("intel", "found", "Initial access confirmed: user opened a malicious file, T1204.002."),
    ("log", "found", "03:00 UTC: procdump read the memory of LSASS. Passwords were copied (E0089785)."),
    ("reverse", "found", "Decoded the hidden PowerShell: it downloads a second tool and runs it (E0032276)."),
    ("intel", "found", "Extraction stage confirmed: credential dumping T1003.001 on two computers."),
    ("log", "found", "03:09 UTC: remote session from the front-office to the second office computer (E0052393)."),
    ("intel", "question", "Files were packed with rar on NASHUA. No upload seen yet. Lead, check outbound traffic?"),
    ("lead", "working", "Checked: no outbound transfer in the logs. Exfiltration stays not seen."),
    ("log", "done", "Timeline complete: 14 steps across 2 computers."),
    ("reverse", "done", "3 suspicious files explained. Nothing was executed during analysis."),
    ("intel", "done", "5 indicators extracted and verified against the evidence."),
    ("lead", "handoff", "Wave 2: Visual Designer on the diagram titles, Executive Writer on the answer for Rosa."),
    ("designer", "working", "Writing short titles for the 5-stage diagram."),
    ("writer", "working", "Drafting the answer for Rosa in plain words."),
    ("designer", "found", "Titles ready: Hidden file opened by mistake, Passwords copied, Security turned off."),
    ("writer", "done", "Answer ready: what happened, what is at risk, 3 decisions waiting for Rosa."),
    ("designer", "done", "Diagram checked. Nothing cut off."),
    ("lead", "done", "Report sealed and shared with Rosa."),
]

c = Case.active()
print("feeding", c.state["id"])
for agent, kind, msg in SCRIPT:
    c.activity("crew_post", msg, agent, kind)
    print(agent, kind, msg[:60])
    time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 2.5)
