"""Owner-friendly attack phases. Every ATT&CK technique maps to one phase with a fixed label and colour, so the
story map, the PDF and the owner report always speak the same plain language whatever the model wrote."""
from __future__ import annotations

# Order = the usual order of an intrusion. Colours are fixed so every report looks the same.
PHASES: list[dict] = [
    {"key": "entry", "label": "Got in", "tactic": "Initial Access", "color": "#D7263D",
     "techniques": ["T1566", "T1204", "T1189", "T1190", "T1133", "T1195", "T1091", "T1200", "T1078"]},
    {"key": "execution", "label": "Ran hidden commands", "tactic": "Execution / Defense Evasion", "color": "#F46036",
     "techniques": ["T1059", "T1027", "T1036", "T1140", "T1218", "T1106", "T1129", "T1047", "T1620", "T1001"]},
    {"key": "foothold", "label": "Set up a way back in", "tactic": "Persistence / Privilege Escalation", "color": "#E2A100",
     "techniques": ["T1543", "T1547", "T1053", "T1546", "T1548", "T1134", "T1055", "T1574", "T1136", "T1098",
                    "T1037", "T1197", "T1505"]},
    {"key": "passwords", "label": "Stole passwords", "tactic": "Credential Access", "color": "#7B2CBF",
     "techniques": ["T1003", "T1555", "T1552", "T1056", "T1110", "T1558", "T1539", "T1556", "T1557"]},
    {"key": "discovery", "label": "Looked around", "tactic": "Discovery", "color": "#2A9D8F",
     "techniques": ["T1082", "T1083", "T1087", "T1018", "T1016", "T1057", "T1069", "T1033", "T1049", "T1135",
                    "T1012", "T1007", "T1124", "T1120", "T1518", "T1482", "T1615"]},
    {"key": "spread", "label": "Spread to other computers", "tactic": "Lateral Movement", "color": "#1F6FEB",
     "techniques": ["T1021", "T1570", "T1569", "T1563", "T1072", "T1550", "T1210", "T1534"]},
    {"key": "data", "label": "Gathered your files", "tactic": "Collection / Exfiltration", "color": "#D6336C",
     "techniques": ["T1560", "T1005", "T1039", "T1025", "T1074", "T1113", "T1115", "T1119", "T1114", "T1125",
                    "T1123", "T1041", "T1048", "T1567", "T1020", "T1030", "T1537"]},
    {"key": "contact", "label": "Talked to the intruder's server", "tactic": "Command and Control", "color": "#00897B",
     "techniques": ["T1071", "T1105", "T1095", "T1572", "T1090", "T1102", "T1219", "T1132", "T1573", "T1008",
                    "T1571", "T1568"]},
    {"key": "tracks", "label": "Hid its tracks", "tactic": "Defense Evasion", "color": "#495867",
     "techniques": ["T1070", "T1562", "T1112", "T1564", "T1497"]},
    {"key": "damage", "label": "Damaged or locked data", "tactic": "Impact", "color": "#8B0000",
     "techniques": ["T1486", "T1485", "T1490", "T1489", "T1491", "T1561", "T1529", "T1565"]},
]
OTHER = {"key": "other", "label": "Other suspicious activity", "tactic": "Other", "color": "#868E96", "techniques": []}
BY_KEY = {p["key"]: p for p in PHASES + [OTHER]}
_INDEX = {t: p for p in PHASES for t in p["techniques"]}
EXFIL = {"T1041", "T1048", "T1567", "T1020", "T1030", "T1537"}


def phase_of(technique: str) -> dict:
    return _INDEX.get((technique or "").strip().upper().split(".")[0], OTHER)


# The executive view: every attack told as the same 5 stages. Persistence and cover-up go in a separate band
# ("stayed hidden") because they run through the whole attack.
STAGES: list[dict] = [
    {"key": "access", "n": 1, "title": "Initial access", "question": "How did they get in?", "color": "#D7263D",
     "phases": ["entry", "execution"], "none": "Not visible in the logs collected"},
    {"key": "recon", "n": 2, "title": "Enumeration", "question": "What did they map and reach?", "color": "#1F6FEB",
     "phases": ["discovery", "spread"], "none": "No mapping or spreading seen"},
    {"key": "extract", "n": 3, "title": "Extraction", "question": "What did they steal?", "color": "#7B2CBF",
     "phases": ["passwords", "data"], "none": "No theft seen"},
    {"key": "exfil", "n": 4, "title": "Exfiltration", "question": "What left the network?", "color": "#D6336C",
     "phases": ["contact"], "none": "No data transfer seen"},
    {"key": "impact", "n": 5, "title": "Encryption", "question": "Did they lock or destroy data?", "color": "#8B0000",
     "phases": ["damage"], "none": "No encryption or damage seen"},
]
STEALTH = {"key": "stealth", "title": "Stayed hidden", "phases": ["foothold", "tracks", "other"]}
_STAGE_OF_PHASE = {ph: s["key"] for s in STAGES for ph in s["phases"]}


def stage_of(technique: str) -> str:
    if (technique or "").strip().upper().split(".")[0] in EXFIL:
        return "exfil"
    return _STAGE_OF_PHASE.get(phase_of(technique)["key"], "stealth")
