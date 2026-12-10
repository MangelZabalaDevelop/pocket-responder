# A real case: run 10, Maya's case

These are the files Pocket Responder wrote for case `CASE-20261208-043629`, recorded on 2026-12-08 on a
Dell Pro Precision with GB10. PPLX 27B ran the whole investigation locally inside Perplexity Portable Computer: 124
model calls, 0.00 cloud credits, 29 min 42 s from Maya's message to the sealed report.

The evidence is the public [OTRF](https://github.com/OTRF/Security-Datasets) recording of the MITRE ATT&CK Evaluations
APT29 emulation. Its computers appear under the names Maya knows (SCRANTON is "the support laptop", NASHUA "the
developers' computer"). Maya and Ruta are fictional.

| File | For whom | What it is |
|---|---|---|
| [`incident_report.pdf`](incident_report.pdf) | Maya, her IT provider, insurer, police | The 9-page report: Part A in plain language, Part B the technical appendix tied to sealed evidence |
| [`owner_report.md`](owner_report.md) | Maya | What happened, what is at risk and the decisions waiting for her |
| [`technician_report.md`](technician_report.md) | Her IT provider | Findings with MITRE ATT&CK techniques, indicators and evidence IDs |
| [`story_map.png`](story_map.png) | Maya | The attack on one picture, in 5 stages |
| [`attack_flow.mmd`](attack_flow.mmd) | Anyone | The same 5 stages as a Mermaid diagram |
| [`perplexity_and_war_room.png`](perplexity_and_war_room.png) | Anyone | Screenshot at the end of the run: Perplexity's answer on the left, the War Room on the right |
| [`war_room_sequence.png`](war_room_sequence.png) | Anyone | Six moments of the War Room, from the first handoff to the coffee break (scripted crew, captured by `tests/warroom_cdp_test.py`) |

Not included: the sealed evidence package (about 14 MB). It is rebuilt from the recorded attack by every run.
