"""Deterministic state screening and rule references. No approval or eligibility conclusions.

Rule text status:
* ``verified`` means a human compared the paraphrase with the official text and recorded it here.
  Until then every rule carries ``verified: False`` and the report says so.
* Local rules are listed as references only. No local exception is applied automatically.
"""
from __future__ import annotations

from .screening import state_size_screen

PROJECT_TYPES = ("detached", "attached", "internal")
GFA_PROVENANCE = ("owner_measured", "architect_plans", "permit_record", "assessor_record", "other")

STATE_RULES = [
    {"id": "STATE-SIZE", "source_id": "ma_adu", "verified": False, "applied": True,
     "text": "A protected use ADU may not exceed one-half of the gross floor area of the principal "
             "dwelling or 900 square feet, whichever is smaller (paraphrase carried from handoff "
             "screening helper)."},
    {"id": "STATE-DISTRICT", "source_id": "ma_adu", "verified": False, "applied": False,
     "text": "State protections apply to ADUs in single-family residential zoning districts. Whether "
             "this parcel's district qualifies is not determined by BuildCheck (paraphrase, requires review)."},
    {"id": "STATE-ONE-PER-LOT", "source_id": "ma_adu", "verified": False, "applied": False,
     "text": "State protection covers one ADU per lot; additional ADUs depend on local zoning "
             "(paraphrase, requires review)."},
    {"id": "STATE-LOCAL-REGS", "source_id": "ma_faq", "verified": False, "applied": False,
     "text": "Municipalities may still apply some reasonable regulations (for example site plan review, "
             "dimensional, design, historic-district and health/septic requirements) within limits set by "
             "the regulation (paraphrase, requires review)."},
]

LOCAL_RULES = {
    "NEWTON": [
        {"id": "NEWTON-ADU", "source_id": "newton_adu", "verified": False, "applied": False,
         "text": "Newton's local ADU provisions (Newton Zoning Ordinance, Chapter 30) have not yet been "
                 "reviewed by BuildCheck. Local rules may be more permissive than state minimums."},
    ],
    "CAMBRIDGE": [
        {"id": "CAMBRIDGE-ADU", "source_id": "cambridge_zoning_ordinance", "verified": False, "applied": False,
         "text": "Cambridge's local ADU provisions (Cambridge Zoning Ordinance) have not yet been reviewed "
                 "by BuildCheck. Local rules may be more permissive than state minimums."},
    ],
}

NEXT_STEPS = {
    "NEWTON": [
        "Confirm the zoning district and any overlays with the City of Newton Planning & Development "
        "Department before design work.",
        "Ask Newton Inspectional Services which permits (building, and any site plan review) an ADU of "
        "this type requires.",
    ],
    "CAMBRIDGE": [
        "Confirm the zoning district with the Cambridge Community Development Department (zoning staff).",
        "Ask Cambridge Inspectional Services which permits an ADU of this type requires.",
    ],
}
COMMON_STEPS = [
    "Have the principal dwelling's gross floor area measured as defined in 760 CMR 71.00 "
    "(assessor living area is not the regulatory figure).",
    "Check the deed and any recorded restrictions, easements or condominium documents at the "
    "Middlesex South Registry of Deeds.",
    "For anything other than an internal conversion, confirm setbacks and lot coverage with a "
    "surveyor or architect.",
]


def validate_inputs(project_type: str | None, proposed_gfa, principal_gfa, gfa_provenance: str | None):
    if project_type not in PROJECT_TYPES:
        raise ValueError(f"project type must be one of {PROJECT_TYPES}")
    for name, v in (("proposed size", proposed_gfa), ("principal dwelling GFA", principal_gfa)):
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v != v
                              or v in (float("inf"), float("-inf")) or v <= 0):
            raise ValueError(f"{name} must be a finite positive number")
    if principal_gfa is not None and gfa_provenance not in GFA_PROVENANCE:
        raise ValueError(f"principal GFA needs a provenance, one of {GFA_PROVENANCE}")
    if principal_gfa is None and gfa_provenance is not None:
        raise ValueError("GFA provenance given without a principal GFA value")


def size_screen(proposed_gfa, principal_gfa, gfa_provenance) -> dict:
    out = state_size_screen(principal_gfa, proposed_gfa)
    out["principal_gfa_provenance"] = gfa_provenance
    out["basis"] = "regulatory_gfa_supplied"
    if principal_gfa is None:
        out["basis"] = "missing_principal_gfa"
    elif gfa_provenance == "assessor_record":
        # Never let an assessor figure stand in for regulatory GFA.
        out["indicative_result"] = out["size_screen"]
        out["indicative_threshold_sqft"] = out["state_size_threshold_sqft"]
        out["state_size_threshold_sqft"] = None
        out["size_screen"] = "unknown"
        out["basis"] = "assessor_area_not_regulatory"
    return out
