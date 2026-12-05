"""Facts with provenance. Every property fact is either sourced or explicitly unknown."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SOURCES_PATH = Path(__file__).resolve().parent.parent / "sources.json"

KNOWN = "known"
UNKNOWN = "unknown"
CONFLICT = "conflict"


def load_sources(path: Path = SOURCES_PATH) -> dict[str, dict]:
    return {s["id"]: s for s in json.loads(Path(path).read_text())}


@dataclass
class Fact:
    key: str
    label: str
    value: Any
    status: str  # known | unknown | conflict
    source_id: str | None = None
    query_url: str | None = None
    retrieved_at: str | None = None
    record_id: str | None = None
    vintage: str | None = None
    note: str | None = None
    flags: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.status not in (KNOWN, UNKNOWN, CONFLICT):
            raise ValueError(f"bad status {self.status}")
        if self.status == KNOWN and (self.value is None or not self.source_id):
            raise ValueError(f"fact {self.key}: a known fact needs a value and a source")
        if self.status == UNKNOWN and self.value is not None:
            raise ValueError(f"fact {self.key}: an unknown fact must not carry a value")

    @classmethod
    def unknown(cls, key: str, label: str, note: str, **kw) -> "Fact":
        return cls(key=key, label=label, value=None, status=UNKNOWN, note=note, **kw)

    def to_dict(self) -> dict:
        return asdict(self)
