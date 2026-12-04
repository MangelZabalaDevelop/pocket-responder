<p align="center">
  <img src="docs/img/banner.png" alt="Pocket Responder: your incident response team, in one box" width="100%">
</p>

<p align="center">
  <img alt="Runs 100% on-device" src="https://img.shields.io/badge/inference-100%25%20on--device-76B900?style=for-the-badge">
  <img alt="Perplexity Portable Computer" src="https://img.shields.io/badge/harness-Perplexity%20Portable%20Computer-20808D?style=for-the-badge&logo=perplexity&logoColor=white">
  <img alt="Model PPLX 27B, local" src="https://img.shields.io/badge/model-PPLX%2027B%20%C2%B7%20local-20808D?style=for-the-badge">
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
attack and three decisions that only she can make. Perplexity Portable Computer ran the crew, a 27B model on the
workstation's own GPU did all the thinking, and nothing left the building.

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

## Why it works

Three pieces, each doing the part it is best at:

- **Perplexity Portable Computer runs the crew:** the chat Rosa talks to, the agents, their skills and their tools.
- **PPLX 27B does the thinking:** big enough to investigate with 14 tools over long contexts, small enough to run
  four agents at once.
- **The Dell Pro Precision with GB10 holds all of it in one memory:** the model, four agent contexts and 196,081
  events of evidence, at the same time, on a desk.

### Perplexity Portable Computer is the platform

Pocket Responder does not ship an agent framework, a chat app or a model server. Portable Computer already runs all
of that on the workstation, so this repository only adds what is specific to incident response: seven skills of our
own (333 lines of instructions), the humanizer skill and one MCP server (about 2,300 lines of Python).

| What a response team needs | What Portable Computer provides | How Pocket Responder uses it |
|---|---|---|
| A way for the owner to ask | The desktop chat, in Local mode | Rosa writes what she saw in her own words. The answer and the files come back in the same chat |
| A brain that stays in the building | On-device models served by vLLM, chosen in **Settings > Local Inference** | PPLX 27B runs on the GB10's GPU |
| A team, not one bot | Subagents (`spawn_subagent`) that run in parallel | A Lead and five specialists, in two waves |
| Know-how written down | Skills, packaged as a plugin | One skill per role, the case procedure and the humanizer writing rules |
| Safe hands on the evidence | Local MCP servers over stdio, used only in Local mode, with approvals per server and per tool | The `responder` server: 14 tools, the only way the agents reach the evidence |
| Deliverables the owner can open | Files shared into the chat | The PDF report and the story map arrive as file cards |
| Control over what leaves the device | Separate switches for web search, web connectors and cloud models | An investigation needs none of them ([see below](#everything-stays-on-the-desk)) |

### PPLX 27B is the right size for the GB10

The GB10 puts a 20-core Arm CPU (10 Cortex-X925 and 10 Cortex-A725 cores) and a Blackwell GPU on one chip, with
**128 GB of LPDDR5x memory that both share**, at about 273 GB/s
([NVIDIA GB10 whitepaper](https://www.nvidia.com/content/dam/en-zz/Solutions/dgx-spark/nvidia-gb10-superchip-whitepaper.pdf)).
The model, the agents' memory and the evidence database live in the same pool, so nothing has to squeeze into a
separate graphics card. This is how that memory is split during an investigation:

```
128 GB of unified memory on the GB10
├── 65 %  PPLX 27B in vLLM ......... 27.6 GB of weights + cache for about 4.9 million tokens (FP8)
├──  5 %  a small PII-masking model that Portable Computer also runs on-device
└── 30 %  everything else .......... DuckDB with 196,081 events, Hayabusa, the responder server,
                                     the War Room and the desktop
```

Why this size fits, with numbers from run 8:

- **Room for the whole crew.** Portable Computer serves up to four requests at once, each with up to 256K tokens of
  context. Four full contexts need about 1 million tokens of cache and the GB10 holds 4.9 million, so the Lead and
  three specialists think in parallel and nobody waits for memory: 0 preemptions in 149 model calls.
- **Long memory is cheap.** Every agent re-reads its whole conversation on every turn: 8.8 million prompt tokens in
  run 8, about 59,000 per call. Prefix caching served 94% of them from memory, so only about 490,000 tokens had to be
  computed.
- **Fast enough on one chip.** Writing text is limited by memory speed, because each new token reads all of the
  model's weights. Portable Computer adds speculative decoding: a small draft model proposes 7 tokens and PPLX 27B
  checks them in one pass. In run 8 that gave 3.7 tokens per pass instead of 1.
- **Smart enough for the job.** Portable Computer describes PPLX 27B as optimized for local and hybrid agentic tasks
  and recommends it for this machine. It follows 333 lines of skills, drives 14 tools and keeps a 59,000-token
  investigation together. Where a model this size still slips, the server's guards catch it
  ([Built to be trusted](#built-to-be-trusted)).

### Everything stays on the desk

- **The model** runs in vLLM, inside a Docker container that Portable Computer manages, and listens on `127.0.0.1`
  only.
- **The agents** run inside Portable Computer, in Local mode, on the same workstation.
- **The tools** are a child process that Portable Computer talks to over stdio. The `responder` server has no
  networking code. Its only socket is the War Room page, bound to `127.0.0.1`.
- **The evidence** stays read-only in a SHA-256 sealed vault in the case folder, and the agents reach it only through
  the 14 tools.
- **The report** is drawn by local Python (ReportLab and Cairo) and written to the case folder.

Why that matters when the problem is a break-in:

1. **Evidence is the most sensitive data a business has.** Event logs hold user names, command lines, customer files
   and payroll paths. Uploading them to find out whether you were breached can turn into a second breach.
2. **Chain of custody.** Evidence that never left the machine, sealed with SHA-256 and logged in a hash-chained
   journal, is easier to defend in front of an insurer or the police.
3. **No meter running.** Run 8 pushed 8.8 million prompt tokens through the model. On the GB10 that costs
   electricity, not credits: 0 cloud credits were used.
4. **The owner stays in control.** Nothing on any computer changes without her yes, and nothing leaves the
   workstation unless she allows it.

> [!TIP]
> **Strictly on-device.** Portable Computer has three switches for what may leave the device, in
> **Settings > Local Inference**: *Allow external web search*, *Allow web connectors* and *Allow cloud models*.
> Pocket Responder needs none of them, and its skills already forbid sending logs or personal data to web search.
> Set all three to **Never allow** to close those paths for the whole investigation.

Pocket Responder itself uses the network only once, in `install.sh`, to download Python packages, the Hayabusa
detection engine and the public recorded attack used by the demo.

## Local inference, measured

The model rows come from the model server's own counters, read with
[`scripts/inference_stats.py`](scripts/inference_stats.py) right after run 8 (the server had started 7 minutes before
the run).

| Measured on a Dell Pro Precision with GB10 | Run 8, 2026-12-03 |
|---|---|
| Model | PPLX 27B (27.6 GB), served by Portable Computer with vLLM: 256K context, up to 4 requests at once |
| Agents | 6 (Lead + 5 specialists), in waves so that at most 4 generate at the same time |
| Model calls | 149, none failed, about 59,000 tokens of context per call |
| Prompt tokens | 8.85 million, 94% served from the prefix cache |
| Generated tokens | 40,288, at 3.7 tokens per model pass thanks to speculative decoding |
| Memory | 65% of the 128 GB for the model and its cache (4.9 million tokens, FP8), 0 preemptions |
| Evidence processed | 196,081 Windows events from 4 computers, 43,971 Sigma detections |
| Result | 12 confirmed attack steps, 7 indicators, 3 decisions for the owner, 8-page PDF |
| Time | about 30 minutes, start to sealed report |
| Cloud credits used | **0** |
| Data sent off the device during the investigation | **none** (no `perplexity_ask`, no web search, no outside model) |

```
$ python3 scripts/inference_stats.py
On-device model server at http://127.0.0.1:18080/metrics  (counters since it started)
  ...
  model calls............. 149 (0 failed)
  prompt tokens........... 8,848,566 (94% served from the prefix cache)
  average context......... 59,386 tokens per call
  generated tokens........ 40,288
  speculative decoding.... 3.7 tokens per model pass (38% of drafted tokens accepted)
  cache................... room for 4,912,128 tokens (fp8_e4m3), 65% of memory reserved
  preemptions............. 0 (requests paused for lack of memory)
  latency................. 5.3 s to first token, 24.7 s per call on average
```

## How it works

```mermaid
flowchart LR
    Rosa(["Rosa<br/>describes what she saw"]) --> PPC

    subgraph GB10["Dell Pro Precision with NVIDIA GB10 · everything below runs on-device"]
        direction LR
        PPC["Perplexity<br/>Portable Computer<br/>(harness)"] <--> LLM["PPLX 27B in vLLM<br/>127.0.0.1 only"]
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

**You need:** a Dell Pro Precision with GB10 (Ubuntu 24.04, aarch64) with
[Perplexity Portable Computer](https://www.perplexity.ai/hub/products/portable-computer#setup) installed and its
recommended local model, PPLX 27B, downloaded, plus about 2 GB of free disk. The installer and the self-test also run
on x86-64 Linux, but the model needs a machine that Portable Computer supports for local inference.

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

For a strictly on-device run, first set the three switches in **Settings > Local Inference** to **Never allow**
([why](#everything-stays-on-the-desk)).

The War Room opens and docks on the right within seconds. The case files (PDF, story map, evidence package) land in
`cases/CASE-<date>-<time>/reports/`. A finished example (run 7: PDF, story map, owner report) is in [`samples/`](samples).
Right after the run, `python3 scripts/inference_stats.py` shows what the local model did: calls, tokens, cache hits
and speculative decoding.

Want to see the War Room without running a case? While a case is open,
`cd mcp_server && ../.venv/bin/python ../tests/warroom_demo.py` feeds it a scripted crew conversation.

## Repository layout

```
pocket-responder/
├── install.sh                  one-command install + self-test
├── bin/pocket-responder-mcp    stdio launcher that Perplexity runs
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
├── scripts/                    plugin builder, local model stats (inference_stats.py)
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
  [MCP](https://modelcontextprotocol.io), [DuckDB](https://duckdb.org) and ReportLab. Portable Computer serves the
  local model with [vLLM](https://github.com/vllm-project/vllm).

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
