# How Pocket Responder works

Pocket Responder has three parts, all on the same Dell Pro Precision with NVIDIA GB10:

1. **Perplexity Portable Computer** is the harness. It runs the agent loop with the local model (PPLX 27B), loads
   skills, spawns subagents and calls MCP tools.
2. **Eight skills** tell the agents how to investigate and how to work as a team (`skill/`).
3. **The `responder` MCP server** (`mcp_server/pocket_responder/`) is the only way the agents reach the evidence. It is a
   small Python server that Perplexity starts over stdio. It owns the case file, the evidence vault, the detection
   engine, the War Room and the report.

The model decides what to look at and what it means. The server decides what is allowed to be written down.

## The 14 tools

| Tool | Kind | What it does |
|---|---|---|
| `case_open` | write | Opens a case from the owner's own words, creates the vault and journal, opens the War Room |
| `hosts_list` | read | Machines in the authorized scope, with human names ("the front-office computer"). In live mode, also whether each one's client is connected |
| `access_authorize` | write | Live mode only: asks the owner's permission for one computer through a form in the chat (MCP elicitation). No password is ever asked |
| `evidence_collect` | write | Seals one machine's event logs in the vault (read-only, SHA-256), runs Hayabusa's Sigma rules, loads events and detections into DuckDB. In live mode the logs come from the computer's Velociraptor client, and each file is checked against the fingerprint taken on the computer |
| `detections_summary` | read | Detections grouped by rule, highest severity first, with sample evidence IDs |
| `events_query` | read | One read-only `SELECT` over the evidence tables. Anything else is rejected |
| `evidence_get` | read | The full record behind up to 5 evidence IDs |
| `evidence_decode` | read | Decodes Base64, gzip and UTF-16 payloads (for example `powershell -enc`) inside one record |
| `finding_record` | write | Records one confirmed attack step, after every guard below passes |
| `ioc_record` | write | Records an indicator of compromise that literally appears in the cited evidence |
| `containment_propose` | write | Records a proposal (isolate a computer, disable an account, block an address) for the owner to approve. Never executes it |
| `report_generate` | write | Builds the PDF, the story map, the owner and technician reports and the sealed evidence package |
| `crew_post` | write | A crew member's update for the War Room |
| `case_status` | read | Counts, findings, pending proposals, journal integrity |

"Write" tools only write inside the case folder. No tool changes anything on an examined computer.

## Guards in `finding_record`

A finding is the unit of the story the owner reads, so it gets the strictest checks:

1. The technique is a valid MITRE ATT&CK ID.
2. Owner-facing text (`plain_title`, `plain_explanation`) has no IP addresses, hashes or SIDs, no em dashes, en
   dashes or semicolons and no stock AI phrases. The agent gets the reason and rewrites it.
3. Every cited evidence ID exists in this case.
4. A claim that data was sent out, uploaded or leaked needs a network record or exfiltration detection at or after
   the moment the data was ready. Run 8 showed why: the model cited a connection from a minute before the archive
   existed as proof that the archive was sent.
5. The same action cannot be recorded twice (same technique on the same machine within 15 minutes, or the same
   story-map title).
6. Soft warnings come back when the cited evidence is from another machine, more than an hour away, or tagged with
   a different technique.

## The crew

Perplexity's `spawn_subagent` runs specialists in parallel. Every subagent sees the same tools, so the role comes
from the skill it loads. The local model serves 4 sequences at a time, so the Lead works in waves of 3 specialists.
See [`crew/CREW.md`](../crew/CREW.md) for the measurements and the report format the specialists use.

## The inference stack on the GB10

Portable Computer serves PPLX 27B with vLLM, in a Docker container it manages, published on `127.0.0.1` only. This is
what we observed on our Dell Pro Precision with GB10 (Portable Computer as of December 2026):

| Setting | Value | What it means for the crew |
|---|---|---|
| Context length | 262,144 tokens | An agent keeps a whole investigation in one conversation |
| Requests at once | 4 | The Lead plus three specialists, which is why the crew works in waves |
| Tokens per scheduler step | 8,192 | Long prompts are processed in chunks while other agents keep generating |
| Memory reserved | 65% of the 128 GB of unified memory | The 27.6 GB of weights plus a cache for about 4.9 million tokens |
| Cache | FP8, prefix caching on | Conversation prefixes that repeat are not computed again (94% hits in run 8) |
| Speculative decoding | DFlash draft model, 7 tokens per step | 3.7 tokens per pass of the 27B model in run 8 |

A second, small model runs next to it: a PII-masking classifier that takes 5% of the memory. Everything else on the
machine (DuckDB, Hayabusa, the `responder` server, the War Room, the desktop) shares the remaining memory with no copy
to a separate graphics card.

[`scripts/inference_stats.py`](../scripts/inference_stats.py) reads the server's Prometheus counters (`/metrics` on
localhost) and prints the numbers quoted in the README. The counters start when the model server starts, so read them
right after a run.

## The War Room

`warroom.py` serves a single offline HTML page (`assets/warroom.html`) on `127.0.0.1:8765` and pushes the case state
with Server-Sent Events. `dock.py` places it as a panel on the right of the Perplexity window through EWMH (X11). The
page draws a pixel-art office on a canvas:

- an agent who has not been called is not in the office: empty desk, monitor off;
- when an agent posts for the first time it runs in through the door and sits down;
- a finding or question sends it walking to the Lead's desk with a sheet of paper;
- the Lead pins a note on the whiteboard for every confirmed step;
- an agent whose part is done goes to the lounge with a coffee, and when the case closes the Lead's monitor shows a
  green check.

## The report

`report.py` gathers the case into one payload and `render_pdf.py` draws it with ReportLab and Cairo, run by the
system Python. Phases (`phases.py`) map every ATT&CK technique to a fixed plain label and colour, so the PDF, the
story map and the chat always use the same words, whatever the model wrote.

## Testing

| Command | What it checks |
|---|---|
| `tests/smoke_client.py` | 19 checks of every tool and guard through a real MCP stdio session, no model needed |
| `tests/warroom_demo.py` | Feeds the War Room a scripted crew conversation |
| `tests/warroom_cdp_test.py` | Drives the War Room in headless Chrome and saves frames (used for the GIF in the README) |
| `tests/agent_loop.py` | A minimal agent loop against the local model's OpenAI-compatible endpoint, without the Perplexity UI |
