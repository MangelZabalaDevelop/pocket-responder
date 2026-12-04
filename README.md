<p align="center">
  <img src="docs/img/banner.png" alt="Pocket Responder: your incident response team, in one box" width="100%">
</p>

<p align="center">
  <img alt="Runs 100% on-device" src="https://img.shields.io/badge/inference-100%25%20on--device-76B900?style=for-the-badge">
  <img alt="Perplexity Portable Computer" src="https://img.shields.io/badge/harness-Perplexity%20Portable%20Computer-20808D?style=for-the-badge&logo=perplexity&logoColor=white">
  <img alt="Dell Pro Precision with GB10" src="https://img.shields.io/badge/Dell%20Pro%20Precision-GB10-0076CE?style=for-the-badge&logo=dell&logoColor=white">
  <img alt="NVIDIA Grace Blackwell" src="https://img.shields.io/badge/NVIDIA-Grace%20Blackwell-76B900?style=for-the-badge&logo=nvidia&logoColor=white">
  <img alt="License Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-lightgrey?style=for-the-badge">
</p>

> [!NOTE]
> **Pocket Responder is a community project** built by a Dell Pro Precision Ambassador for the *Dell Pro Precision
> Ambassador Hackathon: Build with Perplexity*. It is **not an official product** of Dell Technologies, NVIDIA or
> Perplexity, and none of them endorse or support it. Product names and logos belong to their owners and are used
> only to say what this project runs on.

## Meet Rosa

Rosa owns a small bakery. Last night a black window flashed on the front-office computer, then everything got slow.
She is scared someone got in. She cannot afford a security company, she does not know what an IP address is, and
she will not install anything. She can only describe what she saw.

So she tells the Dell workstation in the back office, in her own words:

> *"Hi, this is Rosa from Rosa's Bakery. Something is wrong with our office computers. Last night a black window
> flashed on the front-office computer, then it got really slow, and now I am scared someone got in. I do not know
> anything about computers. Can you find out what happened and tell me what to do?"*

**Pocket Responder does the rest on its own.** A Lead Investigator opens a case, seals the evidence of every computer,
calls in five specialists, and 30 minutes later Rosa has a plain answer, a colourful PDF report, a picture of the
attack and three decisions that only she can make. Every word was produced by a 27B model running on the
workstation itself. Nothing left the building.

<p align="center">
  <img src="docs/img/war_room.gif" alt="The War Room: agents walk in, work at their desks, bring findings to the Lead and take a coffee break when done" width="90%">
  <br><sub><b>The War Room.</b> The crew walks in when called, works at their desks, runs to the Lead with every finding and takes a coffee break when their part is done.</sub>
</p>

## What Rosa sees

The War Room docks itself as a panel next to the Perplexity chat. Rosa reads the answer on the left and watches her
team work on the right: who is on it, what they just found, which stage of the attack is confirmed.

<p align="center">
  <img src="docs/img/perplexity_with_war_room.png" alt="Perplexity chat with the final answer on the left, the War Room panel on the right" width="100%">
  <br><sub>Run 8, the end of a real investigation: the answer credits the team, nothing was changed without Rosa's yes, and the crew is on break.</sub>
</p>

What she gets at the end:

| Deliverable | For whom | What it is |
|---|---|---|
| **The answer in the chat** | Rosa | What happened, what is at risk and the decisions waiting for her, in everyday words |
| **PDF incident report** (8 to 10 pages) | Rosa, her IT person, insurer, police | Part A in plain language, Part B technical appendix with every step tied to sealed evidence |
| **Story map** | Rosa | The attack on one picture, in 5 stages: initial access, enumeration, extraction, exfiltration, encryption |
| **Sealed evidence package** | Insurer, police | ZIP of the evidence vault with `SHA256SUMS` and a hash-chained journal of every action |

<p align="center">
  <img src="docs/img/report_pages.png" alt="First four pages of the PDF incident report" width="100%">
</p>

<p align="center">
  <img src="docs/img/story_map.png" alt="Story map: the attack in 5 stages" width="85%">
</p>

## Why this matters

Small businesses are the easiest targets and the least protected. When something feels wrong they have three bad
options: ignore it, call an expensive responder who arrives days later, or upload their logs to a cloud service
they do not understand. Pocket Responder is a fourth option. A workstation in the back office runs a full incident
response team that:

- **works for people who are not technical.** The owner talks, the agents do every technical step.
- **keeps the evidence on-site.** Logs with passwords, customers and payroll never leave the device.
- **never acts on its own.** It investigates and proposes. Disconnecting a computer or locking an account waits for
  the owner's yes.
- **produces evidence that holds up.** SHA-256 sealed vault, hash-chained journal, every claim tied to an evidence ID.

## Local inference, measured

Everything the agents think runs on the GB10. Perplexity Portable Computer is the harness, the local model does the
work, and the `responder` tools run on the same box.

| Measured on a Dell Pro Precision with GB10 (run 8, 2026-12-03) | |
|---|---|
| Model | PPLX 27B, local, served by Portable Computer (vLLM, 256K context) |
| Agents | 6 (Lead + 5 specialists), up to 4 generating at the same time |
| Evidence processed | 196,081 Windows events from 4 computers, 43,971 Sigma detections |
| Result | 12 confirmed attack steps, 7 indicators, 3 decisions for the owner, 8-page PDF |
| Time | about 30 minutes, start to sealed report |
| Cloud credits used | **0** |
| Data sent off the device during the investigation | **none** (no `perplexity_ask`, no web search, no outside model) |

The only network traffic is during `install.sh`: Python packages, the Hayabusa detection engine and the public
recorded attack used by the demo.

## How it works

```mermaid
flowchart LR
    Rosa(["Rosa<br/>describes what she saw"]) --> PPC

    subgraph GB10["Dell Pro Precision with NVIDIA GB10 · everything below runs on-device"]
        direction LR
        PPC["Perplexity<br/>Portable Computer<br/>(harness)"] <--> LLM["PPLX 27B<br/>local model"]
        PPC --> Lead["Lead Investigator<br/>skill: ir-lead"]
        Lead -- spawn_subagent --> Crew["Log Analyst · Reverse Engineer<br/>Threat Intel · Visual Designer<br/>Executive Writer"]
        Lead & Crew <-- "MCP (stdio)" --> BB["responder MCP server<br/>14 tools"]
        BB --> Vault[("Evidence vault<br/>SHA-256 + journal")]
        BB --> DB[("DuckDB<br/>events + detections")]
        BB --> HB["Hayabusa<br/>Sigma rules"]
        BB --> WR["War Room<br/>live panel"]
        BB --> Rep["PDF report · story map<br/>evidence package"]
    end

    Logs["Windows event logs<br/>(recorded APT29 attack)"] --> BB
```

1. **Triage (Lead alone).** `case_open` turns Rosa's words into a case, `evidence_collect` seals the logs of every
   computer in scope, runs Hayabusa's Sigma rules and loads everything into DuckDB.
2. **Wave 1, investigation (3 specialists in parallel).** The Log Analyst rebuilds the timeline, the Reverse Engineer
   decodes hidden PowerShell and disguised files, Threat Intel maps each step to MITRE ATT&CK and pulls indicators.
3. **Merge (Lead).** The Lead checks conflicting reports against the evidence and is the only one who records
   findings, indicators and containment proposals.
4. **Wave 2, communication (2 specialists).** The Visual Designer writes the plain titles of the story map, the
   Executive Writer drafts the answer for Rosa with the `humanizer` rules.
5. **Close.** `report_generate` builds the PDF, the story map and the sealed package, and the Lead answers Rosa.

More detail, including the full tool catalog: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

### The crew

| | Agent | Skill | Job |
|---|---|---|---|
| 🟩 | Lead Investigator | [`ir-lead`](skill/ir-lead/SKILL.md) + [`pocket-responder`](skill/pocket-responder/SKILL.md) | Runs the case, splits the work, rules on disagreements, records findings, writes the report |
| 🟦 | Log Analyst | [`ir-log-analyst`](skill/ir-log-analyst/SKILL.md) | Timeline from Windows, Sysmon and PowerShell logs |
| 🟥 | Reverse Engineer | [`ir-reverse-engineer`](skill/ir-reverse-engineer/SKILL.md) | Explains suspicious files and commands, statically, never runs them |
| 🟪 | Threat Intel | [`ir-threat-intel`](skill/ir-threat-intel/SKILL.md) | MITRE ATT&CK mapping, indicators, which attack stages are proven |
| 🟧 | Visual Designer | [`ir-visual-designer`](skill/ir-visual-designer/SKILL.md) | Plain titles for the story map, checks the visuals |
| 🟨 | Executive Writer | [`ir-executive-writer`](skill/ir-executive-writer/SKILL.md) + [`humanizer`](skill/humanizer/SKILL.md) | The answer for the owner, in words a person would use |

## Built to be trusted

A small local model will make mistakes. Pocket Responder does not rely on the model being right: the server checks every
claim before it reaches the report.

| Guard | What it stops |
|---|---|
| **Evidence IDs or nothing** | `finding_record` and `ioc_record` reject any evidence ID that does not exist, and an indicator must literally appear in the evidence it cites |
| **No unproven exfiltration** | A step that says data was sent out is rejected unless a network record or exfiltration detection happened after the data was packed |
| **One action, one step** | The same action cannot be recorded twice, and every story-map title must be different |
| **Read-only evidence** | `events_query` accepts a single `SELECT` on the evidence tables only. Writes and file reads are blocked |
| **Plain words for the owner** | Owner-facing text with IP addresses, hashes, em dashes or stock AI phrases is rejected (humanizer rules) |
| **Propose, never act** | `containment_propose` only records a proposal. Nothing on any computer is changed without the owner's yes |
| **Chain of custody** | Evidence is stored read-only with SHA-256, and every action goes into a hash-chained journal the report verifies |
| **Closed tool list** | The agents reach the evidence only through 14 fixed tools, which limits what prompt injection in a log can do |

Every guard is exercised by the self-test (`tests/smoke_client.py`, 19 checks, no AI model needed).

## Safety and scope

Pocket Responder is a **defensive** tool. It contains no attack tools, no exploits and no code that changes a computer.

- **Replay mode (default, what this repo demos).** The investigation runs on the public
  [OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets) recording of the MITRE ATT&CK Evaluations
  APT29 scenario: real Windows logs of an emulated intrusion, captured in a lab. No live system is touched.
- **Scope file.** Only the machines listed in [`config/scope.yaml`](config/scope.yaml) can be examined.
- **Live mode (roadmap).** Collecting from real computers through Velociraptor needs the owner's one-time
  authorization through a secure form, and the password goes to the `responder` server, never to the model or the
  chat. The form is wired (`access_authorize`), live collection is switched off in this build.

## Quick start

**You need:** a Dell Pro Precision with GB10 (Ubuntu 24.04, aarch64) or a Linux workstation with an NVIDIA RTX GPU
with 24 GB or more, [Perplexity Portable Computer](https://www.perplexity.ai/hub/products/portable-computer#setup)
installed with the local model downloaded, and about 2 GB of free disk.

```bash
git clone https://github.com/MangelZabalaDevelop/pocket-responder.git ~/pocket-responder
cd ~/pocket-responder
./install.sh
```

The installer sets up the Python environment, downloads Hayabusa and the recorded attack (checksum verified),
copies the 8 skills into Perplexity and finishes with the self-test:

```
==> 6/6  Self-test (no AI model needed): replay the attack through every tool
  PASS  server exposes 14 tools
  PASS  evidence_collect seals and scans the front-office computer (11s)
  PASS  a 'files were sent out' claim without network proof is rejected
  ...
19/19 checks passed in 13s
```

Then, once, in the Perplexity app:

1. **Settings > MCP servers > Add server > Local (stdio).** Name `responder`, command `~/pocket-responder/bin/pocket-responder-mcp`
   (use the full path the installer prints). Set approvals to **Auto**: the tools only read evidence or write to the
   case folder.
2. **Skills.** Already copied by the installer. You can also upload `dist/pocket-responder-plugin.zip` in
   **Plugins > Add custom > Upload**.

## Run the demo

Start a new **Computer** task, pick the local model (**PPLX 27B**) and paste:

```text
Hi, this is Rosa from Rosa's Bakery. Something is wrong with our office computers. Last night a black window
flashed on the front-office computer, then it got really slow, and now I am scared someone got in. I do not know
anything about computers. Can you find out what happened and tell me what to do?
```

The War Room opens and docks on the right within seconds. The case files (PDF, story map, evidence package) land in
`cases/CASE-<date>-<time>/reports/`. A finished example (run 7: PDF, story map, owner report) is in [`samples/`](samples).

Want to see the War Room without running a case? While a case is open,
`cd mcp_server && ../.venv/bin/python ../tests/warroom_demo.py` feeds it a scripted crew conversation.

## Repository layout

```
pocket-responder/
├── install.sh                  one-command install + self-test
├── bin/pocket-responder-mcp            stdio launcher that Perplexity runs
├── config/scope.yaml           machines the agents are allowed to examine
├── mcp_server/pocket_responder/
│   ├── server.py               the 14 MCP tools and their guards
│   ├── case.py                 case file, evidence vault, hash-chained journal
│   ├── ingest.py               event extraction, Hayabusa, DuckDB loading
│   ├── phases.py               attack stages for the story map
│   ├── report.py, render_pdf.py   PDF report, story map, evidence package
│   ├── warroom.py, dock.py     live War Room server and side-panel docking
│   └── assets/warroom.html     the pixel-art office (no external files, works offline)
├── skill/                      8 Perplexity skills: pocket-responder, ir-lead, 5 crew roles, humanizer
├── plugin/ + dist/             Perplexity plugin manifest and ready-to-upload zip
├── tests/                      self-test, War Room demo feed, headless War Room capture, agent loop
├── samples/                    a real run: PDF report, story map, screenshots
└── docs/                       how it works, images
```

## Roadmap

- **Live mode:** collect from the owner's real computers through Velociraptor, after one-time authorization.
- **Voice:** Rosa speaks instead of typing, with an on-device speech model.
- **Her language:** answers and reports in Spanish and other languages.

## Credits

- Recorded attack: [OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets), APT29 day 1, from the
  MITRE ATT&CK Evaluations. Downloaded by the installer, not included in this repository.
- Detection engine and Sigma rules: [Hayabusa](https://github.com/Yamato-Security/hayabusa) by Yamato Security,
  downloaded by the installer under its own license.
- [`humanizer`](skill/humanizer) skill by Siqi Chen, MIT License (see its `LICENSE`).
- Built with [Perplexity Portable Computer](https://www.perplexity.ai/hub/products/portable-computer),
  [MCP](https://modelcontextprotocol.io), [DuckDB](https://duckdb.org) and ReportLab.

<p align="center">
  <img src="docs/img/dell_nvidia_lockup.png" alt="Dell Technologies and NVIDIA" width="360">
</p>

## License and trademarks

Code and skills: [Apache License 2.0](LICENSE), except third-party parts that keep their own license (listed above).

Dell, Dell Technologies and Dell Pro Precision are trademarks of Dell Inc. NVIDIA, Grace Blackwell and GB10 are
trademarks of NVIDIA Corporation. Perplexity is a trademark of Perplexity AI, Inc. MITRE ATT&CK is a trademark of
The MITRE Corporation. All other names belong to their owners. This is an independent community project and is not
affiliated with, sponsored by or endorsed by any of these companies.

<p align="center"><sub>Made by Miguel Zabala, Dell Pro Precision Ambassador, for the Build with Perplexity hackathon.</sub></p>
