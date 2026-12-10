<p align="center">
  <img src="docs/img/banner.png" alt="Pocket Responder: your incident response team, in one box. Six AI investigators work 100% on-device on a Dell Pro Precision with GB10" width="100%">
</p>

<h3 align="center">An incident response team that lives on the desk.</h3>

<p align="center">
Six AI agents investigate a break-in on a <b>Dell Pro Precision with GB10</b>, inside <b>Perplexity Portable Computer</b>,<br>
and explain it to a business owner in plain words. The model, the agents and the evidence never leave the building.
</p>

<p align="center">
  <a href="https://github.com/MangelZabalaDevelop/pocket-responder/actions/workflows/selftest.yml"><img alt="Install and self-test" src="https://github.com/MangelZabalaDevelop/pocket-responder/actions/workflows/selftest.yml/badge.svg"></a>
  <img alt="Inference 100% on-device" src="https://img.shields.io/badge/inference-100%25%20on--device-76B900">
  <img alt="Harness: Perplexity Portable Computer" src="https://img.shields.io/badge/harness-Perplexity%20Portable%20Computer-20808D">
  <img alt="Model: PPLX 27B, local" src="https://img.shields.io/badge/model-PPLX%2027B%20%C2%B7%20local-20808D">
  <img alt="Runs on Dell Pro Precision with GB10" src="https://img.shields.io/badge/runs%20on-Dell%20Pro%20Precision%20with%20GB10-0076CE">
  <img alt="Cloud credits used: 0.00" src="https://img.shields.io/badge/cloud%20credits-0.00-76B900">
  <img alt="License Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-lightgrey">
</p>

<p align="center">
  <b><a href="https://youtu.be/u-gDk-bmURk">▶️ Watch the film (2:53)</a></b> ·
  <b><a href="docs/Pocket_Responder_brief.pdf">📄 One-page brief</a></b> ·
  <b><a href="#quick-start">⚡ Quick start</a></b> ·
  <b><a href="#check-it-in-5-minutes">✅ Check it in 5 minutes</a></b> ·
  <b><a href="#how-it-works">🏗️ How it works</a></b> ·
  <b><a href="#local-inference-measured">📊 Measured on the GB10</a></b> ·
  <b><a href="samples">🗂️ A real case</a></b>
</p>

- **Talk, don't configure.** The owner describes what she saw in her own words. A Lead Investigator opens a case,
  splits the work between five specialists and rules on what the evidence proves.
- **Every claim is checked.** 14 MCP tools are the agents' only way to the evidence. The server rejects invented
  evidence, unproven data theft and technical jargon aimed at the owner.
- **Proof that holds up.** The evidence is sealed with SHA-256 and every action is written to a hash-chained journal.
  The owner gets a PDF report, a one-picture story of the attack and a sealed evidence package.
- **Nothing leaves the desk.** PPLX 27B runs on the GB10's own GPU. Run 10 made 124 model calls and pushed 5.99
  million tokens through the model for **0.00 cloud credits**.

> [!NOTE]
> **Pocket Responder is a community project** built by a Dell Pro Precision Ambassador for the *Dell Pro Precision
> Ambassador Hackathon: Build with Perplexity*. It is **not an official product** of Dell Technologies, NVIDIA or
> Perplexity, and none of them endorse or support it. Product names belong to their owners and are used only to say
> what this project runs on.

## Contents

[Meet Maya](#meet-maya) · [At a glance](#at-a-glance) · [Who it's for](#who-its-for) ·
[What Maya gets](#what-maya-gets) · [Why it works on the GB10](#why-it-works-on-the-gb10) ·
[Local inference, measured](#local-inference-measured) · [How it works](#how-it-works) ·
[Built to be trusted](#built-to-be-trusted) · [Requirements](#requirements) · [Quick start](#quick-start) ·
[Check it in 5 minutes](#check-it-in-5-minutes) · [Live mode](#live-mode-what-to-install-and-how-to-give-access) ·
[Troubleshooting](#troubleshooting) · [Safety and scope](#safety-and-scope) ·
[Repository layout](#repository-layout) · [Roadmap](#roadmap) · [Credits](#credits)

## Meet Maya

<p align="center">
  <a href="https://youtu.be/u-gDk-bmURk"><img src="docs/img/film.jpg" alt="Watch the film on YouTube: Ransomware kidnapped her startup. So we hit rewind. (2:53)" width="720"></a><br>
  <sub><a href="https://youtu.be/u-gDk-bmURk">Watch the 2:53 film on YouTube.</a> Maya and Ruta are fiction. The investigation on screen is run 10 on a real
  Dell Pro Precision with GB10, replaying a public recorded attack.</sub>
</p>

Maya is around thirty. Three years ago she and two friends started **Ruta** at a kitchen table: an app that lets
corner shops deliver, just like the big chains. It worked. Two thousand shops, twelve people, a real office. They
moved fast, and security could wait.

Then one night a black window flashed on the support laptop, and nobody noticed. That is how ransomware begins:
someone slips in, steals the passwords and quietly copies the files. Then comes the lock. Code, customers, orders and
payroll, all encrypted, and a note: pay, or never see them again. Ruta went dark, the shops left, and a few months
later it closed. A company like Ruta has no security team and cannot pay for one.

Now rewind to the same night. This time there is a Dell Pro Precision with GB10 on Maya's desk. Maya does not read
event logs and she will not install anything. She just tells Perplexity what she saw:

> *"Hi, this is Maya from Ruta. Last night a black window flashed on the support laptop, and now it is really slow.
> I am scared someone got in. Can you find out what happened and tell me what to do?"*

**Pocket Responder does the rest on its own.** 30 minutes later Maya has a plain answer, a PDF report, a picture of
the attack and three decisions that only she can make. The crew shows how the intruder got in, which passwords they
took, that data was leaving the network, and that nothing has been encrypted yet. This time, Ruta stays open.

Maya and Ruta are fictional. The attack the crew investigates is real: a public recording of an emulated intrusion
([what ran where](#safety-and-scope)).

<p align="center">
  <img src="docs/img/war_room.gif" alt="The War Room: agents walk in, work at their desks, bring findings to the Lead and take a coffee break when done" width="90%">
  <br><sub><b>The War Room.</b> The crew walks in when called, works at their desks, runs to the Lead with every finding and takes a coffee break when their part is done. The wall screen shows what the run costs: 0.00 cloud credits.</sub>
</p>

## At a glance

| | |
|---|---|
| **For** | Owners of small businesses with no security team, and the IT providers who look after them |
| **Problem** | Something feels wrong on a computer, and the owner has to find out whether it is a break-in, now, without sending her most sensitive data anywhere |
| **What it does** | Seals the evidence, rebuilds the attack step by step, maps it to MITRE ATT&CK and proposes what to do. Nothing is changed without the owner's yes |
| **Harness** | Perplexity Portable Computer, in Local mode: the chat, the agents (`spawn_subagent`), the skills and the MCP tools |
| **Model** | PPLX 27B on the GB10's GPU, served on `127.0.0.1` by Portable Computer |
| **Runs on** | Dell Pro Precision with GB10 (128 GB unified memory) |
| **Leaves the device** | Nothing during an investigation. Installing downloads Python packages, Hayabusa and the public attack recording |
| **Time** | About 30 minutes from the owner's message to a sealed report (run 10: 29 min 42 s) |
| **Outputs** | An answer in the chat, a 9-page PDF report, a story map, an owner report, a technician report and a sealed evidence package ([sample](samples)) |

## Who it's for

Small businesses are the easiest targets and the least protected. Verizon's
[2025 Data Breach Investigations Report](https://www.verizon.com/business/resources/reports/dbir/) found ransomware
in 88% of the breaches at small and midsize businesses, against 39% at large ones. When something feels wrong, an
owner has three bad options: ignore it, wait days for an expensive responder, or upload her logs to a cloud service
she does not understand.

Pocket Responder is a fourth option:

- **Owners who are not technical.** They talk; the agents do every technical step and answer in everyday words.
- **IT providers and managed service providers** who look after many small offices. The first investigation is
  done, sealed and documented before anyone drives over.
- **Insurers, lawyers and the police**, who receive a report where every statement points to sealed evidence, and a
  package whose fingerprints prove it was not changed.

What it guarantees:

- **The evidence stays on-site.** Logs full of passwords, customers and payroll never leave the device.
- **It never acts on its own.** It investigates and proposes. Disconnecting a computer or locking an account waits
  for the owner's yes.
- **It holds up.** A SHA-256 sealed vault, a hash-chained journal, every claim tied to an evidence ID.

## What Maya gets

The War Room docks as a panel next to the Perplexity chat. Maya reads the answer on the left and watches her team work
on the right: who is on it, what they just found, which stage of the attack is confirmed.

<p align="center">
  <img src="docs/img/perplexity_with_war_room.png" alt="Perplexity chat with Maya's final answer on the left, the War Room panel on the right" width="100%">
  <br><sub>Run 10, the end of a real investigation: three decisions wait for Maya's yes, the answer credits the team, the session used 0.00 cloud credits and the crew is on break.</sub>
</p>

| Deliverable | For whom | What it is |
|---|---|---|
| **The answer in the chat** | Maya | What happened, what is at risk and the decisions waiting for her, in everyday words |
| **PDF incident report** (9 pages in run 10) | Maya, her IT provider, insurer, police | Part A in plain language, Part B a technical appendix with every step tied to sealed evidence |
| **Story map** | Maya | The attack on one picture, in 5 stages: initial access, enumeration, extraction, exfiltration, encryption |
| **Sealed evidence package** | Insurer, police | ZIP of the evidence vault with `SHA256SUMS` and a hash-chained journal of every action |

<p align="center">
  <img src="docs/img/report_pages.png" alt="First four pages of the PDF incident report for Ruta" width="100%">
  <br><sub>The first four pages of Maya's report from run 10. The whole report and the other files of that case are in <a href="samples">samples/</a>.</sub>
</p>

<p align="center">
  <img src="docs/img/story_map.png" alt="Story map for Ruta: the attack in 5 stages, 4 of them confirmed by evidence" width="85%">
  <br><sub>Run 10, Maya's case: 4 of the 5 stages confirmed by evidence, no encryption seen.</sub>
</p>

## Why it works on the GB10

Three pieces, each doing the part it is best at:

- **Perplexity Portable Computer runs the crew:** the chat Maya talks to, the agents, their skills and their tools.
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
| A way for the owner to ask | The desktop chat, in Local mode | Maya writes what she saw in her own words. The answer and the files come back in the same chat |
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

Why this size fits, with numbers from run 10:

- **Room for the whole crew.** Portable Computer serves up to four requests at once, each with up to 256K tokens of
  context. Four full contexts need about 1 million tokens of cache and the GB10 holds 4.9 million, so the Lead and
  three specialists think in parallel and nobody waits for memory: 0 preemptions in 124 model calls.
- **Long memory is cheap.** Every agent re-reads its whole conversation on every turn: 5.99 million prompt tokens in
  run 10, about 48,000 per call. Prefix caching served 93% of them from memory, so only about 443,000 tokens had to
  be computed.
- **Fast enough on one chip.** Writing text is limited by memory speed, because each new token reads all of the
  model's weights. Portable Computer adds speculative decoding: a small draft model proposes 7 tokens and PPLX 27B
  checks them in one pass. In run 10 that gave 3.8 tokens per pass instead of 1.
- **Smart enough for the job.** Portable Computer describes PPLX 27B as optimized for local and hybrid agentic tasks
  and recommends it for this machine. It follows 333 lines of skills, drives 14 tools and keeps a 48,000-token
  investigation together. Where a model this size still slips, the server's guards catch it
  ([Built to be trusted](#built-to-be-trusted)).

### Everything stays on the desk

- **The model** runs in vLLM, inside a Docker container that Portable Computer manages, and listens on `127.0.0.1`
  only.
- **The agents** run inside Portable Computer, in Local mode, on the same workstation.
- **The tools** are a child process that Portable Computer talks to over stdio. The `responder` server has no
  networking code. Its only socket is the War Room page, bound to `127.0.0.1`.
- **Live mode** adds a private Velociraptor server on the GB10. The computers on the owner's list connect to it over
  the local network. Its API answers only on `127.0.0.1`, where Pocket Responder reaches it through the Velociraptor
  program.
- **The evidence** stays read-only in a SHA-256 sealed vault in the case folder, and the agents reach it only through
  the 14 tools.
- **The report** is drawn by local Python (ReportLab and Cairo) and written to the case folder.

Why that matters when the problem is a break-in:

1. **Evidence is the most sensitive data a business has.** Event logs hold user names, command lines, customer files
   and payroll paths. Uploading them to find out whether you were breached can turn into a second breach.
2. **Chain of custody.** Evidence that never left the machine, sealed with SHA-256 and logged in a hash-chained
   journal, is easier to defend in front of an insurer or the police.
3. **No meter running.** Run 10 pushed 5.99 million prompt tokens through the model. On the GB10 that costs
   electricity, not credits: Perplexity reported 0.00 cloud credits for the session.
4. **The owner stays in control.** Nothing on any computer changes without her yes, and nothing leaves the
   workstation unless she allows it.

> [!TIP]
> **Strictly on-device.** Portable Computer has three switches for what may leave the device, in
> **Settings > Local Inference**: *Allow external web search*, *Allow web connectors* and *Allow cloud models*.
> Pocket Responder needs none of them, and its skills already forbid sending logs or personal data to web search.
> Set all three to **Never allow** to close those paths for the whole investigation.

Pocket Responder itself uses the internet only to install: `install.sh` downloads Python packages, the Hayabusa
detection engine and the public recorded attack used by the demo, and `scripts/live_setup.sh` downloads Velociraptor.
In [live mode](#live-mode-what-to-install-and-how-to-give-access) the evidence travels only over the local network,
from the computers on the owner's list to the GB10. No outside model or API is called at any point.

## Local inference, measured

The model rows come from the model server's own counters, the same ones
[`scripts/inference_stats.py`](scripts/inference_stats.py) reads. The server was already running before run 10, so
they were saved right before and right after the run, and the numbers below are the difference.

| Measured on a Dell Pro Precision with GB10 | Run 10, 2026-12-08 (Maya's case) |
|---|---|
| Model | PPLX 27B (27.6 GB), served by Portable Computer with vLLM: 256K context, up to 4 requests at once |
| Agents | 6 (Lead + 5 specialists), in waves so that at most 4 generate at the same time |
| Model calls | 124, none failed, about 48,000 tokens of context per call |
| Prompt tokens | 5.99 million, 93% served from the prefix cache |
| Generated tokens | 44,246, at 3.8 tokens per model pass thanks to speculative decoding |
| Memory | 65% of the 128 GB for the model and its cache (4.9 million tokens, FP8), 0 preemptions |
| Evidence processed | 196,081 Windows events from 4 computers, 43,971 Sigma detections |
| Result | 16 confirmed attack steps, 6 indicators, 3 decisions for the owner, 9-page PDF |
| Time | about 30 minutes (29 min 42 s in Perplexity), start to sealed report |
| Cloud credits used | **0.00** (as reported by Perplexity for the session) |
| Data sent off the device during the investigation | **none** (no `perplexity_ask`, no web search, no outside model) |

```
Run 10: model server counters after the run minus before it (fields as printed by scripts/inference_stats.py)
  model calls............. 124 (0 failed)
  prompt tokens........... 5,985,568 (93% served from the prefix cache)
  average context......... 48,271 tokens per call
  generated tokens........ 44,246
  speculative decoding.... 3.8 tokens per model pass (41% of drafted tokens accepted)
  cache................... room for 4,912,128 tokens (fp8_e4m3), 65% of memory reserved
  preemptions............. 0 (requests paused for lack of memory)
  latency................. 5.3 s to first token, 26.7 s per call on average
```

## How it works

```mermaid
flowchart LR
    Maya(["Maya<br/>describes what she saw"]) --> PPC

    subgraph GB10["Dell Pro Precision with GB10 · everything below runs on-device"]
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

1. **Triage (Lead alone).** `case_open` turns Maya's words into a case, `evidence_collect` seals the logs of every
   computer in scope, runs Hayabusa's Sigma rules and loads everything into DuckDB.
2. **Wave 1, investigation (3 specialists in parallel).** The Log Analyst rebuilds the timeline, the Reverse Engineer
   decodes hidden PowerShell and disguised files, Threat Intel maps each step to MITRE ATT&CK and pulls indicators.
3. **Merge (Lead).** The Lead checks conflicting reports against the evidence and is the only one who records
   findings, indicators and containment proposals.
4. **Wave 2, communication (2 specialists).** The Visual Designer writes the plain titles of the story map, the
   Executive Writer drafts the answer for Maya with the `humanizer` rules.
5. **Close.** `report_generate` builds the PDF, the story map and the sealed package, and the Lead answers Maya.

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
| **The owner's yes, per computer** | In live mode nothing is copied from a computer until the owner allows it in a form, and Pocket Responder's key to Velociraptor is refused anything that runs programs |
| **Closed tool list** | The agents reach the evidence only through 14 fixed tools, which limits what prompt injection in a log can do |

Every guard is exercised by the self-test (`tests/smoke_client.py`, 19 checks, no AI model needed). Live mode has
its own check against the lab, `tests/live_client.py`.

## Requirements

| | Full demo with the AI crew | Self-test only (no AI model) |
|---|---|---|
| **Hardware** | Dell Pro Precision with GB10 (128 GB unified memory) | Any Ubuntu 24.04 computer, arm64 or x86-64 |
| **Operating system** | Ubuntu 24.04 (DGX OS), aarch64 | Ubuntu 24.04 |
| **Perplexity** | [Portable Computer](https://www.perplexity.ai/hub/products/portable-computer#setup) installed, PPLX 27B downloaded | Not needed |
| **Disk** | About 2 GB for Pocket Responder, Hayabusa and the recorded attack | The same |
| **Network** | Only while installing | Only while installing |
| **Accounts and keys** | None beyond the Perplexity seat. No API keys | None |

## Quick start

> **Time & risk**
> * **Estimated time:** 5 minutes to install, about 30 minutes for one investigation.
> * **Risks:** the installer asks for `sudo` once, for Ubuntu packages (`./install.sh --no-apt` skips that step).
>   Nothing is installed outside the repository folder except those packages and the 8 skills it copies into
>   Perplexity.
> * **Rollback:** delete the repository folder, remove the `responder` MCP server and the skills in Perplexity.

**1. Install.** On the Dell Pro Precision with GB10:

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
  PASS  evidence_collect seals and scans the support laptop (11s)
  PASS  a 'files were sent out' claim without network proof is rejected
  ...
19/19 checks passed in 13s
```

**2. Connect the tools, once, in the Perplexity app.**

1. **Settings > MCP servers > Add server > Local (stdio).** Name `responder`, command
   `~/pocket-responder/bin/pocket-responder-mcp` (use the full path the installer prints). Set approvals to **Auto**:
   the tools only read evidence or write to the case folder.
2. **Skills.** Already copied by the installer. You can also upload `dist/pocket-responder-plugin.zip` in
   **Plugins > Add custom > Upload**.
3. **Optional, strictly on-device:** set the three switches in **Settings > Local Inference** to **Never allow**
   ([why](#everything-stays-on-the-desk)).

**3. Run the demo.** Start a new **Computer** task, pick the local model (**PPLX 27B**) and paste:

```text
Hi, this is Maya from Ruta. Last night a black window flashed on the support laptop, and now it is really slow.
I am scared someone got in. Can you find out what happened and tell me what to do?
```

The War Room opens and docks on the right within seconds. The case files (PDF, story map, evidence package) land in
`cases/CASE-<date>-<time>/reports/`. The files of run 10 are in [`samples/`](samples) if you want to compare. Right
after the run, `python3 scripts/inference_stats.py` shows what the local model did: calls, tokens, cache hits and
speculative decoding.

Want to see the War Room without running a case? While a case is open,
`cd mcp_server && ../.venv/bin/python ../tests/warroom_demo.py` feeds it a scripted crew conversation.

## Check it in 5 minutes

No GB10 at hand? Everything except the AI model can be checked on any Ubuntu 24.04 computer or virtual machine,
arm64 or x86-64:

```bash
git clone https://github.com/MangelZabalaDevelop/pocket-responder.git && cd pocket-responder
./install.sh
```

The last step replays the recorded attack through all 14 tools and checks every guard, with no AI model. On
2026-12-09 a fresh copy installed and passed 19/19 in 34 s on a clean Ubuntu 24.04 (x86-64), and in 28 s on the GB10
(where the Ubuntu packages were already there). [GitHub Actions](https://github.com/MangelZabalaDevelop/pocket-responder/actions/workflows/selftest.yml)
runs the same `./install.sh` on every push, on x86-64 and on arm64 (the GB10's architecture), and keeps the PDF report
it writes.

What the 19 checks cover:

- **The server and the evidence.** 14 tools exposed. The support laptop's logs sealed and scanned. High-severity
  detections found. A read-only `SELECT` answered, while writes and reads of files outside the evidence are blocked.
- **What may be written down.**
  - Rejected: an invented evidence ID, owner text with AI-style dashes, a repeated step, a "files were sent out"
    claim without network proof, an indicator that is not in the evidence.
  - Accepted: a real step and a real indicator.
- **The owner stays in charge.** Containment waits for the owner's approval.
- **The outputs.** The War Room receives the crew's posts, and the PDF report is written.

## Live mode: what to install and how to give access

> [!NOTE]
> Live mode is connected to the [test lab](#the-test-lab): Pocket Responder collects and seals the event logs of its
> four Windows computers. The demo above runs in replay mode and needs nothing installed on any computer.

Pocket Responder does not scan networks or break into computers, and it never asks for a password. It reaches a
computer only when three things are true: the computer is on the owner's list, it runs the Pocket Responder client,
and the owner says yes in the chat.

| Where | What gets installed | What it does |
|---|---|---|
| The Dell Pro Precision with GB10 | Pocket Responder and a private [Velociraptor](https://docs.velociraptor.app/) server | Runs the crew, receives the evidence and keeps it sealed |
| Every computer that should be reachable | The Pocket Responder client: the open-source Velociraptor service, with the GB10's address and certificate built in | Sends a copy of its event logs when asked, and talks only to the GB10 |
| The router and the internet | Nothing | No ports to open, nothing to upload |

**1. Set up the server on the GB10, once.**

```bash
scripts/live_setup.sh
```

The script downloads Velociraptor 0.77.4 (checksum verified) and keeps everything it creates in `live/`, which is
never committed: the server's keys and certificate, the client installer `live/share/pocket-responder-client.msi` and
Pocket Responder's own key to the server. That key has the *investigator* role: it can collect artifacts and read the
results, and Velociraptor refuses it anything that runs programs. The server runs as a user service. Computers connect
to it on port 8000, and its API and admin page answer only on `127.0.0.1`.

**2. Install the client on each computer.** Whoever looks after the computers runs the installer once on each one, by
hand or with one Group Policy for the whole domain:

```powershell
msiexec /i pocket-responder-client.msi /qn
```

`scripts/live_setup.sh --share` serves the installer and its SHA-256 on the local network for 30 minutes. Each client
then connects to the GB10 on that one port and to nothing else.

**3. List the computers.** Copy [`config/scope.live.yaml`](config/scope.live.yaml) over `config/scope.yaml`, or point
`POCKET_SCOPE` to it, and keep the computers the owner wants examined, with the names she knows them by. Pocket
Responder refuses any computer that is not on the list.

```yaml
mode: live
organization: "Ruta"
hosts:
  CASHIER-PC:
    label: "Maria's computer at the front desk"
    role: workstation
    address: 192.168.0.11
  FS01:
    label: "the shared files server"
    role: file server
    address: 192.168.0.14
```

**4. Maya says yes, one computer at a time.** `hosts_list` shows which clients are connected. Before copying
anything, `access_authorize` shows Maya a form in the chat:

> *Pocket Responder would like to copy the event logs of Maria's computer at the front desk (CASHIER-PC) to look for
> signs of the break-in. It only reads. Nothing on that computer is changed, and the copy stays on this device.*

The form's one question names the computer too ("Copy the event logs of Maria's computer at the front desk
(CASHIER-PC)?"), for chat apps that show only the question. The form is an MCP elicitation, so her answer goes straight
to the `responder` server, and the case journal records it word for word. If the chat app cannot show forms, the owner's list from step 3 counts as her permission and the
journal says so.

**5. What a collection does.** `evidence_collect` asks the computer's client for its event logs: security, Sysmon,
PowerShell, scheduled tasks, remote access, Defender, WMI, BITS, file sharing and the firewall
([the artifact](config/velociraptor/Custom.PocketResponder.EventLogs.yaml)). The client fingerprints every file on the
computer itself. Pocket Responder seals each copy read-only in the vault and records both fingerprints, so anyone can
check that they match. Then it reads the logs with Velociraptor's own parser and runs Hayabusa on the original files.
From there the investigation works exactly as in replay mode.

**6. Stay in charge.** Perplexity's approvals, per server and per tool, decide which calls need a click. Collection
only reads, containment is always a proposal that waits for Maya's yes, and the clients stay under the control of
whoever installed them (`msiexec /x` removes them).

`tests/live_client.py` runs this whole path against the lab without an AI model: it lists the computers, answers the
form with "Allow", collects, and prints what was sealed and flagged.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Perplexity profile not found yet` during install | Perplexity has not been opened on this account | Open Perplexity once and run `./install.sh` again, or upload `dist/pocket-responder-plugin.zip` in **Plugins > Add custom > Upload** |
| No `sudo` on the machine | The first step installs Ubuntu packages | Ask an admin to install `python3-venv python3-reportlab python3-cairo fonts-liberation fonts-dejavu-core unzip curl`, then run `./install.sh --no-apt` |
| A download fails in step 3 or 4 | No internet, or GitHub is unreachable | Run `./install.sh` again. Every step skips what is already there, and the recorded attack is checked against its SHA-256 |
| The agents answer without using the tools | The `responder` server is off, or the task is not in Local mode | Check **Settings > MCP servers** (server `responder` enabled, approvals **Auto**) and pick **PPLX 27B** for the task |
| The War Room window does not appear | No Chrome or Chromium, or no X11 display | Open `http://127.0.0.1:8765/` in any browser on the GB10. Docking next to the chat needs an X11 session |
| Perplexity shows cloud credits used | Web search, web connectors or cloud models were allowed | Set the three switches in **Settings > Local Inference** to **Never allow** |
| `scripts/inference_stats.py` shows small numbers | The model server's counters restart with the server | Save its output right before and right after a run, and compare the two ([details](docs/HOW_IT_WORKS.md)) |

## Safety and scope

Pocket Responder is a **defensive** tool. It contains no attack tools, no exploits and no code that changes a computer.
It was built and tested only in controlled labs, never on a real business.

- **Replay mode (default, what this repo demos).** The investigation runs on the public
  [OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets) recording of the MITRE ATT&CK Evaluations
  APT29 scenario: real Windows logs of an emulated intrusion, captured in a lab by others and published for
  defenders. No live system is touched.
- **The test lab.** For live mode we built a small business's office as five virtual machines on VMware, with
  fictional people and fake data ([next section](#the-test-lab)).
- **Scope file.** Only the machines listed in [`config/scope.yaml`](config/scope.yaml) can be examined.
- **Live mode.** Pocket Responder collects only from computers on the owner's list that run its client, and only
  after the owner says yes in a form in the chat. It never asks for a password, and it only reads
  ([what it needs](#live-mode-what-to-install-and-how-to-give-access)).

### The test lab

Live mode needs real computers to collect from, and nobody's real business should be the test. So we built a
pretend small-business office: a Windows domain with a file server, a billing database and an online store, on the
same network as the GB10. We set it up for the first draft of this project's story, a bakery, so its machine names,
accounts and fake data are a bakery's ([docs/LAB.md](docs/LAB.md)).

<p align="center">
  <img src="docs/img/lab_simple.png" alt="Test lab network, a pretend bakery office: the counter PC, shared files, billing and main server on Windows, the online store on Linux, the router, and the Dell Pro Precision with GB10 running Pocket Responder" width="100%">
</p>

- **We own every machine.** Five virtual machines on one VMware Workstation host, bridged onto the lab network next
  to the GB10.
- **Its people and data are invented.** The domain accounts belong to fictional people, and the 400 documents,
  6,000 invoices and 1,502 web orders were generated with Faker. Scheduled tasks play an employee's workday, so the
  logs look like a business at work.
- **It logs like a well-run office.** Sysmon, full command lines, logons and PowerShell script blocks on every
  Windows machine, Kerberos on the domain controller, file-share access on the servers and auditd on the web store.
- **It is not exposed.** Nothing is reachable from the internet, remote administration answers only the GB10, the
  lab machines and the VMware host, and no attack tools are installed.

**What ran where.** The investigation behind the samples, screenshots and numbers in this README is replay mode: the
recorded APT29 emulation, whose four computers Pocket Responder presents to Maya as Ruta's (SCRANTON is "the
support laptop", NASHUA "the developers' computer"). Live mode is connected to the lab: Pocket Responder collects the
event logs of its four Windows computers (61 files and about 396,000 events in about 90 seconds, every fingerprint
matching the one taken on the computer). The lab has no intrusion, so those logs prove collection, sealing and
parsing, not detection. Full description, with the technical network map: [docs/LAB.md](docs/LAB.md).

## Repository layout

```
pocket-responder/
├── install.sh                  one-command install + self-test
├── bin/pocket-responder-mcp    stdio launcher that Perplexity runs
├── config/scope.yaml           machines the agents are allowed to examine (scope.live.yaml: the lab)
├── config/velociraptor/        the evidence package live mode asks each computer for
├── mcp_server/pocket_responder/
│   ├── server.py               the 14 MCP tools and their guards
│   ├── case.py                 case file, evidence vault, hash-chained journal
│   ├── ingest.py               event extraction, Hayabusa, DuckDB loading
│   ├── live.py, velo.py        live mode: collect, verify and load through Velociraptor
│   ├── phases.py               attack stages for the story map
│   ├── report.py, render_pdf.py   PDF report, story map, evidence package
│   ├── warroom.py, dock.py     live War Room server and side-panel docking
│   └── assets/warroom.html     the pixel-art office (no external files, works offline)
├── skill/                      8 Perplexity skills: pocket-responder, ir-lead, 5 crew roles, humanizer
├── plugin/ + dist/             Perplexity plugin manifest and ready-to-upload zip
├── scripts/                    live-mode setup, plugin builder, local model stats (inference_stats.py)
├── tests/                      self-test, live-mode check, War Room demo feed, headless War Room capture, agent loop
├── samples/                    run 10, Maya's case: PDF report, owner and technician reports, story map, screenshots
├── docs/                       one-page brief, how it works, the test lab (LAB.md), images
└── .github/workflows/          install and self-test on every push, x86-64 and arm64
```

## Roadmap

- **More evidence in live mode:** persistence entries, running programs and network connections, next to the event
  logs.
- **More recorded attacks:** replay other public datasets from OTRF Security-Datasets, so the crew is tested on more
  than one intrusion.
- **Voice:** Maya speaks instead of typing, with an on-device speech model.
- **Her language:** answers and reports in Spanish and other languages.

## Credits

- Recorded attack: [OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets), APT29 day 1, from the
  MITRE ATT&CK Evaluations. Downloaded by the installer, not included in this repository.
- Detection engine and Sigma rules: [Hayabusa](https://github.com/Yamato-Security/hayabusa) by Yamato Security,
  downloaded by the installer under its own license.
- Live-mode collection: [Velociraptor](https://github.com/Velocidex/velociraptor), downloaded by
  `scripts/live_setup.sh` under its own license.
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
