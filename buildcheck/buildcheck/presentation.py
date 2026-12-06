"""Customer-facing view of a research report: a deterministic translation of the evidence report into plain
English for the homeowner report (four core pages plus a technical appendix).

Rules this module follows (tests enforce them):
- Every statement is derived from the report's facts, issues, pathways or rulesets. Nothing is invented.
- No internal identifiers (ruleset or pathway IDs, issue codes, raw status values) reach customer text.
- No overall eligibility or approval statement. Pathways whose qualifying conditions are not reconciled
  ("suppressed") are named, but no size comparison is shown for them.
- Mapped exposure (for example a FEMA flood zone) is kept separate from verified municipal requirements.
- Nothing is described as "clear" or "unconstrained" because a dataset returned no feature.
"""
from __future__ import annotations

from datetime import datetime

from . import sitemap

PROJECT_LABEL = {
    "detached": "Detached ADU (a separate new building)",
    "attached": "Attached ADU (an addition to the house)",
    "internal": "Internal ADU (created within the existing house)",
}
GFA_SOURCE_LABEL = {
    "owner_measured": "measured by the owner",
    "architect_plans": "from architect's plans",
    "permit_record": "from permit records",
    "assessor_record": "copied from assessor records, which are not the regulatory measurement",
    "other": "other source",
}
REGULATORY_SOURCES = ("owner_measured", "architect_plans", "permit_record")
# District names follow each city's district naming. What each district permits is NOT asserted here.
DISTRICT_NAMES = {
    "NEWTON": {"SR1": "Single Residence 1", "SR2": "Single Residence 2", "SR3": "Single Residence 3",
               "MR1": "Multi Residence 1", "MR2": "Multi Residence 2", "MR3": "Multi Residence 3"},
    "CAMBRIDGE": {"A-1": "Residence A-1", "A-2": "Residence A-2", "B": "Residence B", "C": "Residence C",
                  "C-1": "Residence C-1", "C-1A": "Residence C-1A", "C-2": "Residence C-2"},
}
DEPARTMENTS = {
    "NEWTON": {
        "planning": ("Newton Planning & Development Department",
                     "Zoning district, ADU review process and which local ADU provisions apply",
                     "https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu"),
        "building": ("Newton Inspectional Services Department", "Building permits and construction requirements",
                     "https://www.newtonma.gov"),
        "historic": ("Newton Historical Commission / the commission for the local historic district",
                     "Review of exterior changes in a local historic district (Planning staff can direct you)",
                     "https://www.newtonma.gov"),
    },
    "CAMBRIDGE": {
        "planning": ("Cambridge Community Development Department (zoning staff)",
                     "Zoning district and the current local ADU provisions",
                     "https://www.cambridgema.gov/cdd/zoninganddevelopment/zoning/ordinance"),
        "building": ("Cambridge Inspectional Services Department", "Building permits and existing unit records",
                     "https://www.cambridgema.gov"),
        "historic": ("Cambridge Historical Commission", "Historic district, conservation district and landmark review",
                     "https://www.cambridgema.gov"),
    },
}
FEMA_MSC = "https://msc.fema.gov/portal/home"
SHORT_SOURCE = {"ma_parcels": "MassGIS parcels and assessor records", "newton_zoning": "City of Newton GIS",
                "ma_nfhl": "FEMA flood layer (MassGIS)", "ma_zone2": "MassDEP Zone II (MassGIS)",
                "cambridge_zoning": "Cambridge Open Data", "cambridge_overlays": "Cambridge Open Data",
                "cambridge_historic": "Cambridge Open Data", "cambridge_ncd": "Cambridge Open Data",
                "cambridge_landmarks": "Cambridge Open Data"}


def _n(v) -> str:
    return f"{v:,.0f}" if isinstance(v, (int, float)) else str(v)


def _pct(share: float) -> str:
    return f"{share * 100:.2f}%"


def _fact(r: dict, key: str):
    return next((f for f in r.get("facts", []) if f["key"] == key), None)


def _fval(r, key):
    f = _fact(r, key)
    return f["value"] if f and f["status"] != "unknown" else None


def _issue(r, code):
    return next((i for i in r.get("issues", []) if i["code"] == code), None)


def _pw(r, pid):
    return next((p for p in r.get("pathways", []) if p["pathway_id"] == pid), None)


def _date(iso: str | None) -> str:
    if not iso:
        return "unknown date"
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%B %-d, %Y")
    except ValueError:
        return iso[:10]


# ------------------------------------------------------------------------------------------- site analysis
def _flood(r: dict) -> dict | None:
    hits = ((r.get("zoning") or {}).get("overlays") or {}).get("fema_flood_zones") or []
    hits = [h for h in hits if (h.get("share") or 0) >= 0.01]
    if not hits:
        return None
    segs, sfha, floodway = [], 0.0, 0.0
    for h in sorted(hits, key=lambda h: "FLOODWAY" in (h["code"] or "")):
        a = h["attributes"]
        fw = (a.get("ZONE_SUBTY") or "").upper() == "FLOODWAY"
        is_sfha = a.get("SFHA_TF") == "T"
        sfha += h["share"] if is_sfha else 0
        floodway += h["share"] if fw else 0
        name = f"Zone {a.get('FLD_ZONE')} regulatory floodway" if fw else f"Zone {a.get('FLD_ZONE')}" + (
            " (outside the floodway)" if is_sfha else "")
        segs.append({"label": name, "share": h["share"], "pct": _pct(h["share"]), "floodway": fw, "sfha": is_sfha})
    attrs = hits[0]["attributes"]
    return {"segments": segs, "sfha_share": min(sfha, 1.0), "sfha_pct": _pct(min(sfha, 1.0)),
            "floodway_share": floodway, "floodway_pct": _pct(floodway), "dfirm": attrs.get("DFIRM_ID"),
            "version": attrs.get("VERSION_ID"), "whole_lot": sfha >= 0.995}


def _historic(r: dict) -> list[str]:
    ov = (r.get("zoning") or {}).get("overlays") or {}
    out = []
    for k in ("local_historic_districts", "neighborhood_conservation_districts", "historic_landmarks"):
        for h in ov.get(k, []):
            if h.get("share") is None or h["share"] >= 0.01:
                out.append({"local_historic_districts": f"{h['code']} Local Historic District",
                            "neighborhood_conservation_districts": f"{h['code']} Neighborhood Conservation District",
                            "historic_landmarks": f"historic landmark or preservation easement ({h['code']})"}[k]
                           + (f" ({_pct(h['share'])} of the lot)" if h.get("share") is not None else ""))
    return out


def _districts(r: dict, muni: str) -> list[dict]:
    z = r.get("zoning") or {}
    out = []
    for h in z.get("base", []):
        out.append({"code": h["code"], "name": DISTRICT_NAMES.get(muni, {}).get(str(h["code"])),
                    "share": h.get("share"), "material": h.get("share") is None or h["share"] >= 0.01})
    return out


def _checked_layers(r: dict) -> list[str]:
    names = {"fema_flood_zones": "FEMA flood zones", "city_floodplains": "city floodplain/stream buffer",
             "local_historic_districts": "local historic districts", "village_center_overlay": "village center overlay",
             "zone2_wellhead": "state water-supply protection areas (Zone II)",
             "cambridge_zoning_overlays": "zoning overlay districts",
             "neighborhood_conservation_districts": "neighborhood conservation districts",
             "historic_landmarks": "historic landmarks and preservation easements"}
    return [names.get(k, k) for k in ((r.get("zoning") or {}).get("overlays") or {})]


# ------------------------------------------------------------------------------------------- main builder
def build(r: dict) -> dict:
    req = r["request"]
    muni = (req.get("municipality") or "").upper()
    town = muni.title()
    status = (r.get("meta") or {}).get("status")
    c = {"address": f"{req['address']}, {town}, MA", "town": town, "status": status,
         "report_id": r["meta"].get("report_id"), "generated": _date(r["meta"].get("generated_at")),
         "reviewed": (r.get("review") or {}).get("status") == "approved", "review": r.get("review") or {}}
    c["project"] = _project(req)
    if status not in ("draft_pending_review", "incomplete") or not r.get("resolution") or \
            r["resolution"].get("status") != "resolved":
        c["unavailable"] = _unavailable(r)
        c["appendix"] = _appendix(r)
        return c
    flood, hist, dists = _flood(r), _historic(r), _districts(r, muni)
    c["zoning"] = _zoning_block(r, muni, dists)
    c["headline"] = _headline(r, muni, flood, hist, dists)
    c["flood"] = flood
    c["lists"] = _lists(r, muni, flood, hist, dists)
    c["map"] = _map_block(r)
    c["layers"] = _layers(r)
    c["lot"] = _lot(r)
    c["requirements"] = _requirements(r, muni, flood, hist)
    c["plan"] = _plan(r, muni, flood, hist, dists)
    c["next_steps"] = c["plan"]["top3"]
    c["appendix"] = _appendix(r)
    return c


def _project(req: dict) -> dict:
    gfa, src = req.get("principal_gfa_sqft"), req.get("principal_gfa_provenance")
    return {"type": PROJECT_LABEL.get(req.get("project_type"), req.get("project_type")),
            "proposed": f"{_n(req['proposed_gfa_sqft'])} sq ft" if req.get("proposed_gfa_sqft") else "Not provided",
            "principal_gfa": (f"{_n(gfa)} sq ft ({GFA_SOURCE_LABEL.get(src, src)})" if gfa else "Not provided"),
            "gfa_regulatory": src in REGULATORY_SOURCES}


def _unavailable(r: dict) -> dict:
    res = r.get("resolution") or {}
    st = res.get("status") or r["meta"].get("status")
    msg = {"not_found": "We could not match this address to exactly one property record.",
           "ambiguous": "This address matches more than one property record, so we cannot tell which lot you mean.",
           "source_unavailable": "A required public data source was unavailable when we ran the research.",
           "rejected": "The request could not be processed as entered."}.get(st, "The research could not be completed.")
    return {"message": msg, "detail": "No property findings are reported. Under the proposed refund policy, an "
                                      "order that cannot be completed is refunded in full."}


def _zoning_block(r, muni, dists) -> dict:
    mat = [d for d in dists if d["material"]]
    label = ", ".join(f"{d['code']}" + (f" ({d['name']})" if d["name"] else "") for d in mat) or "Not found"
    contacts = [d for d in dists if not d["material"]]
    z = r.get("zoning") or {}
    return {"label": label, "codes": [d["code"] for d in mat], "multiple": len(mat) > 1,
            "boundary_contacts": [d["code"] for d in contacts],
            "source": "City of Newton zoning map (GIS)" if muni == "NEWTON" else "City of Cambridge zoning districts (open data)",
            "vintage": z.get("vintage")}


def _headline(r, muni, flood, hist, dists) -> dict:
    town = muni.title()
    if flood and flood["floodway_share"] > 0:
        whole = "the entire lot" if flood["whole_lot"] else f"{flood['sfha_pct']} of the lot"
        return {"tone": "flood",
                "title": "FEMA flood maps place this lot in the 1%-annual-chance flood zone, including part of the regulatory floodway",
                "body": (f"FEMA's National Flood Hazard Layer maps {whole} in the Special Flood Hazard Area "
                         f"(Zone AE). {flood['floodway_pct']} of the lot is mapped as regulatory floodway, the channel "
                         "and adjacent land that FEMA designates to carry flood flows."),
                "why": ("Floodways are typically subject to the strictest floodplain-management limits, and building in "
                        "Zone AE can bring elevation, construction and insurance considerations. Where on the lot an ADU "
                        "would sit matters. These are mapped hazards, not a finding that a particular permit is required: "
                        "confirm with the city which provisions apply before design work.")}
    if flood:
        return {"tone": "flood", "title": "FEMA flood maps place part of this lot in a mapped flood hazard zone",
                "body": f"FEMA's National Flood Hazard Layer maps {flood['sfha_pct']} of the lot in the Special Flood Hazard Area.",
                "why": ("Building in a mapped flood zone can bring elevation, construction and insurance considerations. "
                        "Confirm with the city which floodplain provisions, if any, apply to the proposed location.")}
    if hist:
        lhd = hist[0]
        internal = r["request"].get("project_type") == "internal"
        return {"tone": "historic", "title": f"This property is in the {lhd.split(' (')[0]}",
                "body": f"The city's historic district map shows the lot inside the {lhd}.",
                "why": (("Even an ADU built inside the existing house can involve exterior changes, such as a new "
                         "entrance, egress windows, stairs or utility equipment. Exterior changes in a local historic "
                         "district may need review by the historic district commission, so confirm the scope of review "
                         "before design work.") if internal else
                        ("New construction and exterior changes in a local historic district may need review by the "
                         "historic district commission. Confirm the review process and timing before design work."))}
    if _issue(r, "LOCAL_RULES_NOT_CONFIGURED"):
        z = ", ".join(d["code"] for d in dists if d["material"]) or "unknown"
        return {"tone": "incomplete",
                "title": f"Zoned {z}; {town}'s local ADU rules are not yet covered by this report",
                "body": (f"This report includes the state ADU protections only. {town}'s own ADU provisions have not yet "
                         "been researched for BuildCheck, so local requirements, including any that are more permissive "
                         "than the state rules, are not described here."),
                "why": ("The map layers BuildCheck checked found no flood, historic or overlay features on this lot. That "
                        "does not mean the lot has no constraints: dimensional rules such as setbacks, unit records and "
                        "local ADU provisions were not evaluated and can decide what is possible.")}
    if any(d["material"] for d in dists[1:]):
        return {"tone": "standard", "title": "This lot is mapped in more than one zoning district",
                "body": "The official zoning map shows the lot split between districts.",
                "why": "Which district's rules govern an ADU must be confirmed with the city."}
    z = ", ".join(d["code"] for d in dists if d["material"]) or "unknown"
    return {"tone": "standard", "title": f"Zoned {z}; no flood or historic district features were mapped on this lot",
            "body": "The map layers BuildCheck checked found no flood, historic or overlay features on this lot.",
            "why": ("That is not proof that no constraint applies: setbacks, deed restrictions and site conditions were "
                    "not evaluated.")}


def _lists(r, muni, flood, hist, dists) -> dict:
    confirmed, constraints, unresolved = [], [], []
    pid = _fval(r, "parcel_id")
    use = _fval(r, "use")
    yb = _fval(r, "year_built")
    confirmed.append(f"Address matched to one assessor parcel{f' (parcel ID {pid})' if pid else ''}.")
    mat = [d for d in dists if d["material"]]
    if mat:
        confirmed.append("Official zoning map: " + ", ".join(
            f"{d['code']}" + (f" ({_pct(d['share'])} of the lot)" if d["share"] is not None else "") for d in mat) + ".")
    if use:
        confirmed.append(f"Assessor use: {use.split(' ', 1)[-1] if ' ' in use else use}"
                         + (f"; built {yb}" if yb else "") + ".")
    la = r.get("lot_area") or {}
    if la.get("assessor_sqft") and la.get("mapped_sqft"):
        if _issue(r, "LOT_AREA_DISCREPANCY"):
            unresolved.append(f"Lot area: the assessor records {_n(la['assessor_sqft'])} sq ft but the mapped parcel "
                              f"outline measures about {_n(la['mapped_sqft'])} sq ft ({la['difference_pct']:+.1f}%). "
                              "Neither is a survey; a recorded plan or survey settles it.")
        else:
            confirmed.append(f"Lot area about {_n(la['assessor_sqft'])} sq ft (assessor); the mapped outline agrees "
                             f"within {abs(la['difference_pct']):.1f}%.")
    if flood:
        constraints.append(f"FEMA Special Flood Hazard Area (Zone AE): {flood['sfha_pct']} of the lot"
                           + (f", including {flood['floodway_pct']} in the regulatory floodway." if flood["floodway_share"] else "."))
    for h in hist:
        constraints.append(f"Inside the {h}.")
    ov = (r.get("zoning") or {}).get("overlays") or {}
    for h in ov.get("zone2_wellhead", []):
        if (h.get("share") or 0) >= 0.01:
            constraints.append(f"Inside a state Zone II water-supply protection area ({_pct(h['share'])} of the lot).")
    for k, lab in (("village_center_overlay", "village center overlay"), ("cambridge_zoning_overlays", "zoning overlay district"),
                   ("city_floodplains", "city floodplain/stream buffer")):
        for h in ov.get(k, []):
            if (h.get("share") or 0) >= 0.01:
                constraints.append(f"Inside a {lab}: {h['code']}.")
    if not flood and not hist and not any(constraints):
        checked = _checked_layers(r)
        constraints.append("No mapped features were found in the layers checked (" + ", ".join(checked) + "). "
                           "This does not establish that no constraint applies.")
    if _issue(r, "LOCAL_RULES_NOT_CONFIGURED"):
        unresolved.insert(0, f"{muni.title()}'s local ADU provisions are not yet covered by this report.")
    zc = ", ".join(d["code"] for d in dists if d["material"]) or "this district"
    unresolved.append(f"Whether {zc} counts as a “single-family residential zoning district” for the state "
                      "ADU protections is not yet confirmed (see page 3).")
    z = r.get("zoning") or {}
    for d in dists:
        if not d["material"]:
            unresolved.append(f"The {d['code']} boundary touches the lot line on the zoning map (about 0% of the lot); "
                              "confirm the lot's district.")
    if _issue(r, "ADDRESS_UNIT_DESIGNATION"):
        units = _fval(r, "units")
        unresolved.append("State address records list a unit designation (“#1”) at this address"
                          + (f" and the assessor records {units} dwelling unit{'s' if units != 1 else ''}" if units else "")
                          + ". Confirm how many units already exist.")
    if _issue(r, "CONFLICT_UNITS"):
        unresolved.append("The assessor's use code and unit count conflict; confirm how many units already exist.")
    if _issue(r, "MULTI_RECORD_PARCEL"):
        unresolved.append("Several assessor records share this lot (often a condominium); owner or association "
                          "consent may be needed.")
    if not r["request"].get("principal_gfa_sqft") or r["request"].get("principal_gfa_provenance") not in REGULATORY_SOURCES:
        unresolved.append("The main house's gross floor area (regulatory definition) is needed to calculate your "
                          "size limit.")
    if not z.get("vintage") and muni == "NEWTON":
        unresolved.append("Newton's zoning map data is undated; confirm the district against the adopted map.")
    return {"confirmed": confirmed, "constraints": constraints, "unresolved": unresolved}


def _map_block(r) -> dict | None:
    m = r.get("map")
    if not m:
        return None
    ret = _date(m.get("retrieved_at"))
    srcs = r.get("sources", {})
    used = sorted({m["sources"].get("parcel")} | {m["sources"].get(f["layer"]) for f in m["features"]} - {None})
    attrib = "; ".join(dict.fromkeys(srcs.get(s, {}).get("publisher") or s for s in used))
    return {"svg": sitemap.svg(m), "legend": sitemap.legend(m), "date": ret, "attribution": attrib,
            "note": m["note"]}


# ------------------------------------------------------------------------------------------- requirements
def _size_rows(r, muni) -> tuple[list[dict], list[dict]]:
    req = r["request"]
    gfa, src, proposed = req.get("principal_gfa_sqft"), req.get("principal_gfa_provenance"), req.get("proposed_gfa_sqft")
    rows, suppressed = [], []
    for p in r.get("pathways", []):
        sz = p["size"]
        juris = "Massachusetts" if p["level"] == "state" else muni.title()
        if p["customer_display"] == "suppressed":
            if p["project_type_covered"]:
                suppressed.append({"juris": juris, "name": _plain_pathway(p), "max": _n(sz["max_sqft"])})
            continue
        if not p["project_type_covered"]:
            continue
        formula = (f"the lesser of {_n(sz['max_sqft'])} sq ft or {sz['max_pct_principal_gfa']}% of the main house's "
                   "gross floor area" if sz["type"] == "lesser_of" else f"{_n(sz['max_sqft'])} sq ft")
        if sz["result"] in ("within", "above"):
            calc = (f"{sz['max_pct_principal_gfa']}% of {_n(gfa)} sq ft = {_n(gfa * sz['max_pct_principal_gfa'] / 100)} sq ft, "
                    f"so the figure is {_n(sz['limit_sqft'])} sq ft. Your proposed {_n(proposed)} sq ft is "
                    f"{'at or under' if sz['result'] == 'within' else 'over'} that figure.") if sz["type"] == "lesser_of" else (
                    f"Your proposed {_n(proposed)} sq ft is {'at or under' if sz['result'] == 'within' else 'over'} "
                    f"{_n(sz['limit_sqft'])} sq ft.")
            kind = "calculated"
        elif sz.get("indicative_limit_sqft") is not None:
            calc = (f"Rough indication only, using the assessor figure of {_n(gfa)} sq ft: "
                    f"{sz['max_pct_principal_gfa']}% = {_n(gfa * sz['max_pct_principal_gfa'] / 100)} sq ft, so the figure "
                    f"would be {_n(sz['indicative_limit_sqft'])} sq ft"
                    + (f" and your proposed {_n(proposed)} sq ft would be "
                       f"{'at or under' if sz.get('indicative_result') == 'within' else 'over'} it" if proposed else "")
                    + ". Assessor area is not the regulatory measurement, so this is not your actual limit.")
            kind = "indicative"
        else:
            calc = "Not calculated yet: needs the main house's regulatory floor area."
            if proposed and sz["type"] == "lesser_of":
                if proposed > sz["max_sqft"]:
                    calc += f" Your proposed {_n(proposed)} sq ft is over the {_n(sz['max_sqft'])} sq ft cap whatever the house size."
                else:
                    need = proposed * 100 / sz["max_pct_principal_gfa"]
                    calc += (f" Your {_n(proposed)} sq ft is under the {_n(sz['max_sqft'])} sq ft cap and would be within "
                             f"the {sz['max_pct_principal_gfa']}% figure if the house measures at least {_n(need)} sq ft.")
            kind = "needs_input"
        rows.append({"juris": juris, "name": _plain_pathway(p), "formula": formula.capitalize(), "calc": calc,
                     "kind": kind, "source": p["citation"]["label"], "url": p["citation"]["url"]})
    return rows, suppressed


def _plain_pathway(p) -> str:
    return {"MA-PROTECTED-USE": "State protected-use ADU",
            "NEWTON-STANDARD": "Newton standard ADU",
            "NEWTON-CONDITIONAL-1200": "Newton conditional pathway (certain ADUs up to 1,200 sq ft)",
            "NEWTON-SP-1500": "Newton special-permit pathway (detached ADUs up to 1,500 sq ft)"}.get(p["pathway_id"], p["name"])


def _requirements(r, muni, flood, hist) -> dict:
    rows, suppressed = _size_rows(r, muni)
    rs = {x["level"]: x for x in r.get("rulesets", [])}
    state, local = rs.get("state"), rs.get("municipal")
    topics = []
    req_text = {q["id"]: q["text"] for x in r.get("rulesets", []) for q in x.get("requirements", [])}
    if "parking_restricted" in req_text:
        t = "State law restricts parking requirements for protected-use ADUs."
        if "no_additional_parking" in req_text:
            t += " Newton's guidance states that no additional parking is required for an ADU."
        topics.append({"topic": "Parking", "status": "researched", "text": t})
    if "owner_occupancy_restricted" in req_text:
        topics.append({"topic": "Owner occupancy", "status": "researched",
                       "text": "State law restricts municipalities from requiring owner occupancy for protected-use ADUs."})
    if "short_term_rental_restricted" in req_text:
        topics.append({"topic": "Short-term rental", "status": "researched",
                       "text": "Newton restricts short-term rental of ADUs; confirm the exact restriction with the city."})
    topics.append({"topic": "Setbacks, height and lot coverage", "status": "confirm",
                   "text": ("Separate dimensional requirements apply. BuildCheck has not evaluated them; they depend on "
                            "the ADU's location and design and are best checked by a surveyor or architect.")})
    if hist:
        topics.append({"topic": "Historic review", "status": "confirm",
                       "text": (f"The lot is in the {hist[0].split(' (')[0]}. "
                                + ("Newton's ADU provisions note that historic district requirements may apply. "
                                   if muni == "NEWTON" else "")
                                + "Ask the commission which work needs review and how long review takes.")})
    if flood:
        topics.append({"topic": "Flood-related requirements", "status": "confirm",
                       "text": ("The state regulation allows municipalities to require a special permit for ADUs in "
                                "certain floodplain or aquifer protection overlay districts. A mapped FEMA flood zone "
                                "does not by itself establish that such a permit is required; that depends on the "
                                "city's own floodplain provisions, which BuildCheck has not verified. Building-code "
                                "flood provisions may also apply.")})
    if muni == "CAMBRIDGE" or (local and local["status"] == "not_configured"):
        topics.append({"topic": f"{muni.title()} local ADU provisions", "status": "confirm",
                       "text": f"Not yet covered by this report. Ask {muni.title()} zoning staff which local ADU provisions apply."})
    reg_date = None
    for x in r.get("rulesets", []):
        if x["level"] == "state":
            reg_date = x.get("regulation_date")
    return {"rows": rows, "suppressed": suppressed, "topics": topics,
            "regulation_date": _date(reg_date + "T00:00:00") if reg_date else None,
            "sfrzd": ("State ADU protections apply in a single-family residential zoning district. As researched, the "
                      "state regulation defines this to include any district where single-family homes are allowed "
                      "by right or by special permit. That depends on what the district permits, not on how the "
                      "assessor classifies the house.")}


# ------------------------------------------------------------------------------------------- action plan
def _plan(r, muni, flood, hist, dists) -> dict:
    deps = DEPARTMENTS.get(muni, {})
    addr = r["request"]["address"]
    ptype = r["request"].get("project_type")
    zc = ", ".join(d["code"] for d in dists if d["material"]) or "the mapped district"
    gfa_known = r["request"].get("principal_gfa_provenance") in REGULATORY_SOURCES
    proposed = r["request"].get("proposed_gfa_sqft")
    dq = []
    planning_q = [f"Is {addr} wholly in {zc}? Is {zc} a district where single-family homes are allowed by right or by "
                  "special permit (the state ADU definition)?"]
    if any(not d["material"] for d in dists):
        planning_q[0] = (f"The {', '.join(d['code'] for d in dists if not d['material'])} boundary touches this lot on "
                         f"the map. Can you confirm {addr} is wholly in {zc}, and that {zc} allows single-family homes "
                         "by right or by special permit (the state ADU definition)?")
    if muni == "NEWTON":
        planning_q.append(f"Which ADU review process applies to {_a(ptype)} {ptype} ADU"
                          + (f" of about {_n(proposed)} sq ft" if proposed else "") + " on this lot?")
    else:
        planning_q.append(f"Which local ADU provisions currently apply to {_a(ptype)} {ptype} ADU in {zc}?")
    if flood:
        planning_q.append("Do any city floodplain or overlay provisions apply to this lot, and would they affect where "
                          "or whether an ADU can be placed in the mapped Zone AE or floodway areas?")
    if hist:
        planning_q.append("Does historic district review run before or alongside zoning and building review?")
    dq.append({**_dep(deps, "planning"), "questions": planning_q, "priority": 1})
    if hist:
        hq = ["Which kinds of work on this property need commission review (for example new doors, windows, "
              "stairs, roof changes or utility equipment)?"]
        if ptype == "internal":
            hq.insert(0, "If the ADU is created entirely inside the house, does any part of the work still need review?")
        hq.append("What does an application require, and how long does review usually take?")
        dq.append({**_dep(deps, "historic"), "questions": hq, "priority": 2})
    bq = []
    if flood:
        bq.append("What flood-related building requirements apply to new construction in Zone AE on this lot, and is "
                  "an elevation certificate needed?")
    if _issue(r, "ADDRESS_UNIT_DESIGNATION") or _issue(r, "CONFLICT_UNITS"):
        bq.append("How many dwelling units are legally recorded at this address?")
    bq.append(f"Which permits does {_a(ptype)} {ptype} ADU need, and what drawings are required?")
    dq.append({**_dep(deps, "building"), "questions": bq, "priority": 3})

    documents = ["Deed and any recorded plan for the lot (registry of deeds)",
                 "Floor plans or a measurement of the main house's gross floor area" + (
                     "" if gfa_known else " (needed to calculate your size limit)"),
                 "Any existing survey or certified plot plan",
                 "Records of past building permits for the house"]
    if flood:
        documents.insert(2, "Any existing elevation certificate or flood insurance documentation")
    if hist:
        documents.append("Current photos of every side of the house (for historic review)")
    if _issue(r, "MULTI_RECORD_PARCEL"):
        documents.append("Condominium master deed and bylaws")

    before_design = []
    if flood:
        before_design.append("Confirm with the city which floodplain provisions apply and where on the lot an ADU could be placed.")
    if hist:
        before_design.append("Ask the historic district commission which parts of your plan need review.")
    before_design.append(f"Confirm the zoning district and the ADU review process with {deps.get('planning', ('the planning department',))[0]}.")
    if not gfa_known:
        before_design.append("Have the main house's gross floor area measured as the state regulation defines it.")
    if _issue(r, "LOT_AREA_DISCREPANCY") or ptype != "internal":
        before_design.append("Locate the lot lines from a recorded plan or survey before siting the ADU.")
    before_permit = ["Have a designer check setbacks, height and lot coverage against the current ordinance.",
                     "Confirm which permits and drawings are required."]
    if flood:
        before_permit.append("Obtain elevation information from a surveyor if the city requests it.")
    if hist:
        before_permit.append("Submit any required historic review application.")
    before_construction = ["Obtain all permits and approvals in writing.",
                           "Check your deed and any recorded restrictions or easements for limits on building."]
    if flood:
        before_construction.append("Review flood insurance implications with your insurer.")
    top3 = []
    for t in before_design[:3]:
        top3.append(t)
    return {"departments": dq, "documents": documents, "before_design": before_design,
            "before_permit": before_permit, "before_construction": before_construction, "top3": top3,
            "fema": FEMA_MSC if flood else None}


def _dep(deps, key):
    name, role, url = deps.get(key, (key.title(), "", ""))
    return {"name": name, "role": role, "url": url}


# ------------------------------------------------------------------------------------------- appendix
def _appendix(r) -> dict:
    srcs = r.get("sources", {})
    facts = []
    for f in r.get("facts", []):
        s = srcs.get(f.get("source_id") or "", {})
        facts.append({"label": f["label"], "value": "unknown" if f["status"] == "unknown" else f["value"],
                      "note": f.get("note"), "source": SHORT_SOURCE.get(f.get("source_id") or "", s.get("name", f.get("source_id") or "")),
                      "record": f.get("record_id"), "retrieved": (f.get("retrieved_at") or "")[:16].replace("T", " "),
                      "currency": f.get("vintage")})
    limitations = list(r.get("limitations", []))
    notes = [n for n in (_customer_note(i) for i in r.get("issues", [])) if n]
    rules = []
    for x in r.get("rulesets", []):
        juris = "Massachusetts" if x["level"] == "state" else x["jurisdiction"].title()
        if x["status"] == "not_configured":
            st = "Not yet researched for BuildCheck; no local rule is applied in this report."
        elif x["status"] == "approved":
            st = f"Reviewed by {x['verification'].get('reviewed_by')}."
        else:
            st = "Researched from official sources; not yet reviewed by a licensed professional."
        rules.append({"juris": juris, "status": st, "date": x.get("regulation_date"),
                      "sources": [{"label": c["label"], "url": c["url"]} for c in x["citations"]],
                      "findings": [fd["text"] for fd in x.get("findings", [])]})
    ledger = [{"method": e["method"], "url": _short_url(e["url"]), "retrieved": e["retrieved_at"][:19].replace("T", " "),
               "status": e["status"], "hash": (e.get("sha256") or "")[:12]} for e in r.get("ledger", [])]
    sources = [{"name": s.get("name"), "publisher": s.get("publisher"), "attribution": s.get("attribution"),
                "url": s.get("url"), "disclaimer": s.get("disclaimer")} for s in srcs.values()]
    method = ("Overlap percentages are the share of the mapped parcel area covered by each feature, computed from the "
              "parcel polygon and the feature polygons returned by each source. Shares under 1% are treated as "
              "boundary contact, typically a mapping artefact. Areas use a local projection accurate to within about "
              "1%. Percentages describe the parcel, not any proposed building footprint.")
    return {"facts": facts, "limitations": limitations, "notes": notes, "rules": rules, "ledger": ledger,
            "sources": sources, "method": method}


# Issue codes whose text is internal (reviewer or ruleset diagnostics) are not shown to customers; the rest are
# rewritten or passed through. Unknown codes are passed through only if their text has no reviewer language.
_HIDDEN = ("RULESET_UNRECONCILED", "LOCAL_PATHWAY_SIZE", "DISTRICT_CLASSIFICATION_UNREVIEWED",
           "LOCAL_RULES_NOT_CONFIGURED", "OVERLAY_")
_REWRITE = {
    "ZONING_VINTAGE_UNKNOWN": "The city's zoning map service publishes no edit date, so the district should be "
                              "confirmed against the adopted zoning map.",
    "GFA_FROM_ASSESSOR": "The main house floor area supplied came from assessor records, which are not the regulatory "
                         "measurement; size figures based on it are indicative only.",
}


def _customer_note(i: dict) -> str | None:
    code, text = i["code"], i["text"]
    if code.startswith(_HIDDEN) or i["severity"] == "blocker":
        return None
    if code in _REWRITE:
        return _REWRITE[code]
    if code == "ZONING_SLIVER":
        return text.replace("; likely a mapping artefact, reviewer to confirm.",
                            "; probably a mapping artefact. The city can confirm the lot's district.")
    if "reviewer" in text.lower():
        return None
    return text


def _short_url(url: str, keep: int = 150) -> str:
    """Readable request line for the appendix; the full request URL is kept in the JSON report."""
    if len(url) <= keep:
        return url
    base, _, query = url.partition("?")
    return f"{base}?{query[:max(20, keep - len(base))]}… (full request in the JSON report)"


def _a(word: str | None) -> str:
    return "an" if (word or "x")[0].lower() in "aeiou" else "a"


_LAYER_NAMES = {"fema_flood_zones": "FEMA flood zones", "city_floodplains": "City floodplain / stream buffer",
                "local_historic_districts": "Local historic districts", "village_center_overlay": "Village center overlay",
                "zone2_wellhead": "State Zone II water-supply areas", "cambridge_zoning_overlays": "Zoning overlay districts",
                "neighborhood_conservation_districts": "Neighborhood conservation districts",
                "historic_landmarks": "Historic landmarks and preservation easements"}


def _layers(r: dict) -> list[dict]:
    z = r.get("zoning") or {}
    srcs, msrc = r.get("sources", {}), (r.get("map") or {}).get("sources", {})
    out = []
    base = [h for h in z.get("base", []) if h.get("share") is None or h["share"] >= 0.01]
    if base:
        out.append({"name": "Zoning district", "found": True,
                    "result": "; ".join(f"{h['code']}" + (f" {_pct(h['share'])}" if h.get("share") is not None
                                                          else "") for h in base),
                    "source": srcs.get(z.get("source_id", ""), {}).get("publisher", "")})
    for name, hits in (z.get("overlays") or {}).items():
        mat = [h for h in hits if h.get("share") is None or h["share"] >= 0.01]
        result = "; ".join(str(h['code']).replace(" (Special Flood Hazard Area)", "")
                           + (f" {_pct(h['share'])}" if h.get("share") is not None else "")
                           for h in mat) if mat else "None mapped"
        out.append({"name": _LAYER_NAMES.get(name, name), "found": bool(mat), "result": result,
                    "source": srcs.get(msrc.get(name, ""), {}).get("publisher") or msrc.get(name, "")})
    return out


def _lot(r: dict) -> dict | None:
    la = r.get("lot_area") or {}
    if not la.get("mapped_sqft"):
        return None
    flagged = bool(_issue(r, "LOT_AREA_DISCREPANCY"))
    return {"assessor": _n(la["assessor_sqft"]) if la.get("assessor_sqft") else "not recorded",
            "mapped": _n(la["mapped_sqft"]),
            "diff": f"{la['difference_pct']:+.1f}%" if la.get("difference_pct") is not None else "n/a",
            "flagged": flagged,
            "note": ("The two figures differ by more than 5%. BuildCheck does not treat either as authoritative: the "
                     "assessor figure is a tax record and the mapped figure is measured from approximate parcel "
                     "lines. A recorded plan or a survey establishes the lot's actual area and dimensions."
                     if flagged else
                     "The two figures broadly agree. Neither is a survey; a recorded plan or survey establishes the "
                     "lot's actual area and dimensions.")}
