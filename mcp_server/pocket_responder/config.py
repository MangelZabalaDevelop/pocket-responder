"""Configuration: paths, mode and the authorized scope."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

HOME = Path(os.environ.get("POCKET_HOME", Path.home() / "pocket-responder")).expanduser()


@dataclass
class Host:
    name: str            # short NetBIOS-style name, upper case (e.g. SCRANTON)
    label: str           # human name for a non-technical owner
    role: str = "computer"
    address: str = ""    # only used in live mode


@dataclass
class Scope:
    mode: str                         # "dataset" (replay) or "live"
    dataset: Path | None = None       # dataset mode: newline-delimited JSON event file
    timezone: str = "UTC"
    organization: str = ""
    hosts: dict[str, Host] = field(default_factory=dict)

    def host(self, name: str) -> Host | None:
        key = (name or "").split(".")[0].strip().upper()
        if key in self.hosts:
            return self.hosts[key]
        for h in self.hosts.values():          # allow the human label too
            if h.label.lower() == (name or "").strip().lower():
                return h
        return None


def load_scope(path: Path | None = None) -> Scope:
    path = Path(os.environ.get("POCKET_SCOPE", path or HOME / "config" / "scope.yaml"))
    if not path.is_absolute():
        path = HOME / path
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    hosts = {}
    for name, h in (raw.get("hosts") or {}).items():
        key = name.split(".")[0].upper()
        hosts[key] = Host(name=key, label=h.get("label", key), role=h.get("role", "computer"),
                          address=h.get("address", ""))
    ds = raw.get("dataset")
    return Scope(mode=raw.get("mode", "dataset"),
                 dataset=(HOME / ds) if ds and not Path(ds).is_absolute() else (Path(ds) if ds else None),
                 timezone=raw.get("timezone", "UTC"), organization=raw.get("organization", ""), hosts=hosts)


def tool_path(name: str) -> Path:
    return {"hayabusa": HOME / "tools" / "hayabusa" / "hayabusa",
            "velociraptor": HOME / "tools" / "velociraptor" / "velociraptor"}[name]
