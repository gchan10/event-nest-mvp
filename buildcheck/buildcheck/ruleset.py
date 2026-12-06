"""Versioned regulatory rulesets (rules/*.json): loading, validation and deterministic evaluation.

A pathway evaluation reports only: whether the project type is covered, the arithmetic size
result (within / above / unknown), and the status of each condition. It never concludes that a
project is eligible or approved.
"""
from __future__ import annotations

import json
from pathlib import Path

from .provenance import load_sources

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"
SCHEMA_VERSION = "1.1"
STATUSES = ("draft", "not_configured", "source_supported_unreconciled", "reviewed", "approved", "retired")
EVALUATORS = ("district_classification", "gfa_provenance", "not_in_public_data", "not_evaluated",
              "not_encoded", "overlay_or_unknown")
SIZE_TYPES = ("lesser_of", "absolute")
DISPLAY = ("full", "suppressed")  # suppressed: no size comparison is computed or shown to customers
EXCEPTION_KINDS = ("mapped_exposure_only",)
PROJECT_TYPES = ("detached", "attached", "internal")
REGULATORY_PROVENANCE = ("owner_measured", "architect_plans", "permit_record")
FILES = {"MA": "ma_state.json", "NEWTON": "newton.json", "CAMBRIDGE": "cambridge.json"}


class RulesetError(ValueError):
    pass


def validate(rs: dict, sources: dict | None = None) -> dict:
    sources = sources if sources is not None else load_sources()
    where = rs.get("ruleset_id", "?")
    for k in ("schema_version", "ruleset_id", "jurisdiction", "level", "version", "status", "approved_for_release",
              "verification", "citations", "pathways", "requirements"):
        if k not in rs:
            raise RulesetError(f"{where}: missing '{k}'")
    if rs["schema_version"] != SCHEMA_VERSION:
        raise RulesetError(f"{where}: unsupported schema_version {rs['schema_version']}")
    if rs["status"] not in STATUSES:
        raise RulesetError(f"{where}: bad status {rs['status']}")
    if rs["approved_for_release"] and rs["status"] != "approved":
        raise RulesetError(f"{where}: approved_for_release requires status 'approved'")
    if rs["status"] == "approved" and not (rs["verification"].get("reviewed_by") and rs["verification"].get("reviewed_at")):
        raise RulesetError(f"{where}: an approved ruleset needs reviewed_by and reviewed_at")
    cites = {}
    for c in rs["citations"]:
        if c.get("source_id") not in sources:
            raise RulesetError(f"{where}: citation {c.get('id')} references unknown source {c.get('source_id')}")
        cites[c["id"]] = c
    ids = set()
    for p in rs["pathways"]:
        if p["id"] in ids:
            raise RulesetError(f"{where}: duplicate pathway {p['id']}")
        ids.add(p["id"])
        if not set(p["project_types"]) <= set(PROJECT_TYPES):
            raise RulesetError(f"{p['id']}: bad project types")
        sl = p["size_limit"]
        if sl["type"] not in SIZE_TYPES or not isinstance(sl["max_sqft"], (int, float)) or sl["max_sqft"] <= 0:
            raise RulesetError(f"{p['id']}: bad size_limit")
        if sl["type"] == "lesser_of" and not sl.get("max_pct_principal_gfa"):
            raise RulesetError(f"{p['id']}: lesser_of needs max_pct_principal_gfa")
        for item in [p] + p["conditions"] + p["exceptions"]:
            if item.get("citation") not in cites:
                raise RulesetError(f"{p['id']}: uncited item {item.get('id')}")
        for c in p["conditions"]:
            if c["evaluator"] not in EVALUATORS:
                raise RulesetError(f"{p['id']}: unknown evaluator {c['evaluator']}")
        if p.get("customer_display") not in DISPLAY:
            raise RulesetError(f"{p['id']}: customer_display must be one of {DISPLAY}")
        if any(c["evaluator"] == "not_encoded" for c in p["conditions"]) and p["customer_display"] != "suppressed":
            # A size comparison must never stand in for unreconciled qualifying conditions.
            raise RulesetError(f"{p['id']}: a pathway with not_encoded conditions must be suppressed")
        if p["customer_display"] == "suppressed" and not p.get("suppression_reason"):
            raise RulesetError(f"{p['id']}: suppressed pathway needs suppression_reason")
        for e in p["exceptions"]:
            if e.get("kind") not in EXCEPTION_KINDS:
                raise RulesetError(f"{p['id']}: exception {e.get('id')} needs kind in {EXCEPTION_KINDS}")
    for r in rs["requirements"]:
        if r.get("citation") not in cites:
            raise RulesetError(f"{where}: uncited requirement {r.get('id')}")
    for fd in rs.get("findings", []):
        if fd.get("citation") not in cites or not fd.get("provenance"):
            raise RulesetError(f"{where}: research finding {fd.get('id')} needs a citation and provenance")
    if rs["status"] in ("reviewed", "approved", "source_supported_unreconciled") and not rs["pathways"]:
        raise RulesetError(f"{where}: status {rs['status']} needs at least one pathway")
    return rs


def load(jurisdiction: str, rules_dir: Path = RULES_DIR) -> dict | None:
    name = FILES.get(jurisdiction)
    if not name or not (rules_dir / name).exists():
        return None
    return validate(json.loads((rules_dir / name).read_text()))


def _size(p: dict, proposed, gfa, prov) -> dict:
    sl = p["size_limit"]
    out = {"type": sl["type"], "max_sqft": sl["max_sqft"], "max_pct_principal_gfa": sl.get("max_pct_principal_gfa"),
           "limit_sqft": None, "result": "unknown", "basis": None, "note": sl.get("note")}
    if p["customer_display"] == "suppressed":
        out["result"] = "not_compared"
        out["basis"] = f"size comparison withheld: {p['suppression_reason']}"
        return out
    if sl["type"] == "absolute":
        out["limit_sqft"] = sl["max_sqft"]
        out["basis"] = "absolute cap"
    elif gfa is None:
        out["basis"] = "principal GFA not supplied"
    elif prov not in REGULATORY_PROVENANCE:
        out["basis"] = f"principal GFA source '{prov}' is not regulatory GFA"
        out["indicative_limit_sqft"] = min(sl["max_sqft"], gfa * sl["max_pct_principal_gfa"] / 100)
        if proposed is not None:
            out["indicative_result"] = "within" if proposed <= out["indicative_limit_sqft"] else "above"
    else:
        out["limit_sqft"] = min(sl["max_sqft"], gfa * sl["max_pct_principal_gfa"] / 100)
        out["basis"] = f"lesser of {sl['max_sqft']} sq ft or {sl['max_pct_principal_gfa']}% of {gfa:g} sq ft"
    if out["limit_sqft"] is not None and proposed is not None:
        out["result"] = "within" if proposed <= out["limit_sqft"] else "above"
    elif proposed is None:
        out["basis"] = (out["basis"] + "; " if out["basis"] else "") + "proposed size not supplied"
        out["result"] = "unknown"
    return out


def _condition(c: dict, ctx: dict) -> dict:
    ev, out = c["evaluator"], {"id": c["id"], "text": c["text"], "citation": c["citation"]}
    if ev == "district_classification":
        out["status"], out["detail"] = "needs_review", (
            f"Official district(s): {ctx.get('districts') or 'unknown'}. District classification for state "
            "protections has not been reviewed.")
    elif ev == "gfa_provenance":
        prov = ctx.get("gfa_provenance")
        if ctx.get("principal_gfa") is None:
            out["status"], out["detail"] = "unknown", "principal GFA not supplied"
        elif prov in REGULATORY_PROVENANCE:
            out["status"], out["detail"] = "supplied", f"customer-supplied ({prov}); not independently verified"
        else:
            out["status"], out["detail"] = "not_regulatory", f"GFA source '{prov}' is not regulatory GFA"
    elif ev == "not_in_public_data":
        out["status"], out["detail"] = "unknown", "not available from the public datasets used"
    elif ev == "not_encoded":
        out["status"], out["detail"] = "not_evaluated", "condition not yet encoded; requires review"
    elif ev == "not_evaluated":
        out["status"], out["detail"] = "not_evaluated", "site-specific; not determinable from public GIS data"
    elif ev == "overlay_or_unknown":
        hits = [h for o in c.get("overlays", []) for h in ctx.get("overlays", {}).get(o, [])]
        if hits:
            out["status"], out["detail"] = "triggered", f"parcel intersects: {', '.join(map(str, hits))}"
        else:
            out["status"], out["detail"] = "unknown", (
                "no historic district in the published layer; individual historic-structure status is not "
                "available from public GIS data")
    return out


def evaluate(rs: dict, project_type: str, proposed, gfa, prov, ctx: dict) -> list[dict]:
    cites = {c["id"]: c for c in rs["citations"]}
    ctx = {**ctx, "principal_gfa": gfa, "gfa_provenance": prov}
    out = []
    for p in rs["pathways"]:
        exc = []
        for e in p["exceptions"]:
            hit = [h for o in e.get("triggers", []) for h in ctx.get("overlays", {}).get(o, [])]
            exc.append({"id": e["id"], "text": e["text"], "citation": e["citation"], "kind": e["kind"],
                        "status": "mapped_exposure" if hit else "not_mapped_in_published_data",
                        "detail": (f"parcel intersects {', '.join(map(str, hit))}; whether a municipal overlay "
                                   "requirement applies has not been verified") if hit else None})
        out.append({
            "ruleset_id": rs["ruleset_id"], "ruleset_version": rs["version"], "ruleset_status": rs["status"],
            "pathway_id": p["id"], "name": p["name"], "level": rs["level"], "review": p["review"],
            "customer_display": p["customer_display"], "suppression_reason": p.get("suppression_reason"),
            "project_type_covered": project_type in p["project_types"],
            "size": _size(p, proposed, gfa, prov),
            "conditions": [_condition(c, ctx) for c in p["conditions"]],
            "exceptions": exc,
            "citation": cites[p["citation"]],
            "determination": "not_determined",
        })
    return out
