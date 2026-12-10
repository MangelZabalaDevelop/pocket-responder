# Pocket Responder plugin for Perplexity

This plugin installs the Pocket Responder crew skills in one step:

| Skill | Role |
|---|---|
| pocket-responder | Case rules: evidence, plain-language answers, report |
| ir-lead | Lead Investigator: runs the waves of subagents and the War Room |
| ir-log-analyst | Timeline from the event logs |
| ir-reverse-engineer | Explains suspicious files and hidden commands |
| ir-threat-intel | MITRE ATT&CK mapping and IOCs |
| ir-visual-designer | Titles and review for the 5-stage attack map |
| ir-executive-writer | The final answer for the owner |
| humanizer | Writing style filter (MIT, see skills/humanizer/LICENSE) |

## The local engine

The skills drive the `responder` MCP server, which runs on the workstation so no evidence leaves the building.
Perplexity plugins only carry remote (HTTPS) connectors, so the server is added once in Local mode:
Settings > MCP servers > Add server, command `/home/<user>/pocket-responder/bin/pocket-responder-mcp`, approvals "Auto".

When a case opens, the server starts the War Room and docks it as a panel on the right of the Perplexity window.


Pocket Responder is an independent community project, Apache License 2.0. It is not an official Dell, NVIDIA or Perplexity product.
