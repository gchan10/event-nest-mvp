"""HTTP access to public data sources with retries, an audit ledger and record/replay.

Every request made while researching a property is logged (URL, parameters, time,
status, SHA-256 of the body) so a reviewer can reproduce each fact.

Record/replay: with ``record_dir`` set, each response body is saved under a key
derived from the request. With ``replay_dir`` set, responses are served from those
saved files and the network is never touched. Tests run against responses that
were captured from the live services, never hand-written ones.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlencode

import requests

USER_AGENT = "BuildCheck-research/0.1 (public-record property research; low volume)"


class SourceError(Exception):
    """A source could not be read. ``kind`` is network, http, service_error or replay_miss."""

    def __init__(self, kind: str, url: str, detail: str):
        super().__init__(f"{kind}: {url}: {detail}")
        self.kind = kind
        self.url = url
        self.detail = detail


def request_key(method: str, url: str, params: dict | None) -> str:
    canon = json.dumps([method.upper(), url, sorted((params or {}).items())], default=str)
    return hashlib.sha256(canon.encode()).hexdigest()[:24]


def display_url(url: str, params: dict | None) -> str:
    return f"{url}?{urlencode(params)}" if params else url


@dataclass
class LedgerEntry:
    method: str
    url: str
    retrieved_at: str
    status: int | None
    sha256: str | None
    key: str
    replayed: bool = False


@dataclass
class Fetcher:
    timeout: float = 30.0
    retries: int = 3
    backoff: float = 1.5
    record_dir: Path | None = None
    replay_dir: Path | None = None
    clock: Callable[[], datetime] = field(default=lambda: datetime.now(timezone.utc))
    session: Any = None
    ledger: list[LedgerEntry] = field(default_factory=list)

    def __post_init__(self):
        if self.session is None:
            self.session = requests.Session()
            self.session.headers["User-Agent"] = USER_AGENT
        for d in ("record_dir", "replay_dir"):
            v = getattr(self, d)
            if v is not None:
                setattr(self, d, Path(v))

    def now_iso(self) -> str:
        return self.clock().isoformat(timespec="seconds")

    def get_json(self, url: str, params: dict | None = None, method: str = "GET") -> Any:
        key = request_key(method, url, params)
        shown = display_url(url, params)
        if self.replay_dir is not None:
            path = self.replay_dir / f"{key}.json"
            if not path.exists():
                raise SourceError("replay_miss", shown, f"no recorded response {path.name}")
            body = path.read_bytes()
            meta_path = self.replay_dir / f"{key}.meta.json"
            meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
            self.ledger.append(LedgerEntry(method, shown, meta.get("retrieved_at", self.now_iso()),
                                           meta.get("status", 200), hashlib.sha256(body).hexdigest(), key, True))
            return self._decode(body, shown)

        last: Exception | None = None
        for attempt in range(self.retries):
            try:
                if method == "POST":
                    r = self.session.post(url, data=params, timeout=self.timeout)
                else:
                    r = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as e:
                last = SourceError("network", shown, str(e))
            else:
                if r.status_code >= 500 or r.status_code == 429:
                    last = SourceError("http", shown, f"HTTP {r.status_code}")
                elif r.status_code >= 400:
                    self._log(method, shown, r.status_code, r.content, key)
                    raise SourceError("http", shown, f"HTTP {r.status_code}")
                else:
                    self._log(method, shown, r.status_code, r.content, key)
                    if self.record_dir is not None:
                        self.record_dir.mkdir(parents=True, exist_ok=True)
                        (self.record_dir / f"{key}.json").write_bytes(r.content)
                        (self.record_dir / f"{key}.meta.json").write_text(json.dumps(
                            {"url": shown, "method": method, "status": r.status_code,
                             "retrieved_at": self.ledger[-1].retrieved_at}, indent=1))
                    return self._decode(r.content, shown)
            if attempt + 1 < self.retries:
                time.sleep(self.backoff * (2 ** attempt))
        assert last is not None
        raise last

    def _log(self, method, shown, status, body, key):
        self.ledger.append(LedgerEntry(method, shown, self.now_iso(), status,
                                       hashlib.sha256(body).hexdigest(), key))

    @staticmethod
    def _decode(body: bytes, shown: str) -> Any:
        try:
            data = json.loads(body)
        except ValueError as e:
            raise SourceError("service_error", shown, f"non-JSON response: {e}")
        # ArcGIS returns HTTP 200 with an "error" object on failure.
        if isinstance(data, dict) and isinstance(data.get("error"), dict):
            err = data["error"]
            raise SourceError("service_error", shown, f"{err.get('code')} {err.get('message')} {err.get('details')}")
        return data
