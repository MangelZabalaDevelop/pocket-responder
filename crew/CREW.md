# Pocket Responder crew: a full incident response team on one Dell Pro Precision with GB10

One portable workstation, one local model, six specialists working the case together. Nothing leaves the device.

## What Perplexity gives us (measured on the GB10, 2026-12-03)

| Fact | Detail |
|---|---|
| Subagent tool | `spawn_subagent(description, label)` and `cancel_subagent(id)`. Each subagent gets a scientist name as its id, runs in the background and sends its result back to the lead as a message. |
| Parallelism | 5 subagents launched in one message ran together and all finished in 66 s (capability test). |
| Tools inside subagents | Every subagent sees the same tools as the lead: all `responder` MCP tools, shell, files and the 11 skills. Specialisation therefore comes from the role skill each one loads, not from a different toolset. |
| Real concurrency limit | The local model (Qwen 3.8 27B, 256K context, vLLM) runs with `--max-num-seqs 4`. Four agents generate at the same time. More can be spawned, but they queue. Plan for the lead plus 3 specialists per wave. |
| Limits | The runtime enforces `max_depth` (subagents of subagents) and a per-session subagent capacity. `submit_result` cancels subagents still running, so the lead must wait for every report. |
| How it looks in the chat | A collapsed "Ran subagents" row that expands to "Running subagent" and "Completed subagent <task>". Functional but plain. The live team view is our own War Room (below). |

## The crew

| Agent | Skill | Job | Main tools |
|---|---|---|---|
| Lead Investigator | `pocket-responder` (crew mode) + `ir-lead` | Opens the case, collects evidence, splits the work, spawns the crew, rules on conflicting reports, is the only one who records findings, IOCs and containment proposals, generates the report. | `case_open`, `hosts_list`, `evidence_collect`, `detections_summary`, `finding_record`, `ioc_record`, `containment_propose`, `report_generate` |
| Log Analyst | `ir-log-analyst` | Builds the timeline of one or more computers from Windows logs and Sigma hits. Returns candidate steps with exact evidence IDs. | `detections_summary`, `events_query`, `evidence_get` |
| Reverse Engineer | `ir-reverse-engineer` | Explains every suspicious file, command line and script: disguises (RTLO, double extensions), encoded PowerShell, droppers, services. Static only, never runs anything. | `events_query`, `evidence_get`, `evidence_decode` |
| Threat Intel | `ir-threat-intel` | Maps each step to MITRE ATT&CK, pulls IOCs (hashes, paths, accounts, IPs) and checks them literally against the evidence, flags the attack stage (access, enumeration, extraction, exfiltration, encryption). | `evidence_get`, `events_query` |
| Visual Designer | `ir-visual-designer` | Writes the 2 to 6 word `plain_title` for every step (they become the boxes of the 5-stage diagram), then checks the rendered diagram and PDF for anything unclear. | reads the report files |
| Executive Writer | `ir-executive-writer` + `humanizer` | Writes the owner-facing text: `plain_explanation`, `plain_reason` and the final answer for a non-technical owner or a C-level reader. | none beyond reading |

## Flow (waves sized to 4 concurrent agents)

1. **Triage (Lead alone).** `case_open`, `hosts_list`, `evidence_collect` on every host (parallel calls), `detections_summary`.
2. **Wave 1, investigation (3 specialists in parallel).** Log Analyst (all hosts with detections), Reverse Engineer (suspicious files and commands found in triage), Threat Intel (ATT&CK mapping and IOCs). Each returns a short report in the crew format below.
3. **Merge (Lead).** Resolve conflicts, then `finding_record` one step at a time, `ioc_record`, `containment_propose`.
4. **Wave 2, communication (2 specialists in parallel).** Visual Designer gives the plain titles (the Lead passes them in `finding_record`) and reviews the visuals after `report_generate`. Executive Writer drafts the owner answer.
5. **Close (Lead).** `report_generate`, share the PDF and the diagram, post the Executive Writer's answer.

## Crew report format (every specialist ends with this)

```
AGENT: <role>
FOUND:
- <time UTC> | <host> | <what happened, one line> | <ATT&CK id> | <evidence IDs>
OPEN QUESTIONS:
- <anything the Lead should check>
CONFIDENCE: high | medium | low
```

The Lead quotes each specialist by role in the chat ("Log Analyst found…", "Reverse Engineer confirmed…"), so the conversation reads as a team at work.

## War Room (live pixel-art view)

Perplexity's own subagent view is a plain list, so the team is shown in a second window next to the chat:

- The `responder` MCP server keeps an activity log for every tool call, plus a `crew_post(agent, kind, message)` tool (kinds: working, found, handoff, done) and the agent's role on every activity line.
- The server serves `http://127.0.0.1:8765/`: a pixel-art incident room with one character per agent at a desk, speech bubbles with what each one just found, a live 5-stage tracker that lights up as stages are confirmed, and evidence counters. Updated live with Server-Sent Events, fully offline (no CDN), NVIDIA black and green.
- `case_open` opens the War Room window automatically on the GB10 desktop, so the demo shows Perplexity on one side and the team working on the other.

## Status

- [x] Perplexity subagents measured (parallel, tools, concurrency, UI)
- [x] Crew roles, flow and report format
- [x] Role skills in `skill/ir-*`, installed in Perplexity and packaged as a plugin
- [x] `crew_post` tool and agent attribution in the MCP server
- [x] War Room pixel-art office, docked as a panel next to the Perplexity chat
- [x] Full crew runs on the replayed APT29 case (runs 7 and 8: 27 and 30 minutes, 12 steps; run 10, Maya's case: 30 minutes, 16 steps; sealed PDF each time)
