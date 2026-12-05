"""Commercial release gate. Fail-closed: an order is accepted only if every check passes.

Checks for a municipality:
1. supported (not excluded, not unknown);
2. every data source the report for that municipality relies on has commercial_reuse == "verified";
3. the state ruleset and the municipal ruleset are both approved_for_release (status 'approved', reviewed);
4. launch condition: at least MIN_APPROVED_SAMPLES reports approved in the review log.

Any error while evaluating (missing file, bad JSON, invalid ruleset) blocks the order.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from . import ruleset
from .address import AddressError, municipality_gate
from .provenance import load_sources
from .review import REVIEWS_PATH, approved_report_ids

MIN_APPROVED_SAMPLES = 3
CORE_SOURCES = ["ma_parcels", "ma_address_locator", "ma_nfhl", "ma_zone2"]
MUNICIPAL_SOURCES = {
    "NEWTON": ["newton_zoning"],
    "CAMBRIDGE": ["cambridge_zoning", "cambridge_overlays", "cambridge_historic", "cambridge_ncd",
                  "cambridge_landmarks"],
}


@dataclass
class GateResult:
    allowed: bool
    municipality: str | None
    checks: list[dict] = field(default_factory=list)

    @property
    def reasons(self) -> list[str]:
        return [c["detail"] for c in self.checks if not c["passed"]]


def required_sources(muni: str) -> list[str]:
    return CORE_SOURCES + MUNICIPAL_SOURCES.get(muni, [])


def check_release(municipality: str, sources_path: Path | None = None, rules_dir: Path | None = None,
                  reviews_path: Path = REVIEWS_PATH) -> GateResult:
    checks: list[dict] = []

    def add(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    try:
        muni, _ = municipality_gate(municipality)
    except AddressError as e:
        add("jurisdiction", False, str(e))
        return GateResult(False, None, checks)
    add("jurisdiction", True, f"{muni.title()} is a supported market")

    try:
        sources = load_sources(sources_path) if sources_path else load_sources()
        for sid in required_sources(muni):
            s = sources.get(sid)
            if s is None:
                add(f"source:{sid}", False, f"required source '{sid}' missing from registry")
            elif s.get("commercial_reuse") != "verified":
                add(f"source:{sid}", False, f"commercial reuse for '{s.get('name', sid)}' is "
                                            f"'{s.get('commercial_reuse', 'unknown')}', not verified")
            else:
                add(f"source:{sid}", True, f"reuse verified for '{s['name']}'")

        kw = {"rules_dir": rules_dir} if rules_dir else {}
        for j in ("MA", muni):
            rs = ruleset.load(j, **kw)
            if rs is None:
                add(f"ruleset:{j}", False, f"no ruleset configured for {j}")
            elif not rs["approved_for_release"]:
                add(f"ruleset:{j}", False, f"{rs['ruleset_id']} v{rs['version']} is '{rs['status']}', "
                                           "not approved for release")
            else:
                add(f"ruleset:{j}", True, f"{rs['ruleset_id']} v{rs['version']} approved")

        n = len(approved_report_ids(reviews_path))
        add("sample_reviews", n >= MIN_APPROVED_SAMPLES,
            f"{n} of {MIN_APPROVED_SAMPLES} required sample reports approved in review")
    except Exception as e:  # fail closed on any configuration error
        add("gate_error", False, f"release gate could not be evaluated: {type(e).__name__}: {e}")

    return GateResult(all(c["passed"] for c in checks), muni, checks)
