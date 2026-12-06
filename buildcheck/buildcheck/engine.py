"""Orchestrates one property research run and returns a structured, source-cited report dict."""
from __future__ import annotations

import hashlib
from dataclasses import asdict
from datetime import date, datetime, timezone

from . import parcels as parcels_mod
from . import rules, ruleset, sitemap, zoning
from .address import AddressError, municipality_gate, split_assessor_street
from .http import Fetcher, SourceError
from .provenance import CONFLICT, KNOWN, Fact, load_sources

ENGINE_VERSION = "0.3.0"
LOT_AREA_TOLERANCE = 0.05  # mapped vs assessor lot area difference above this share is surfaced
LAYER_STALE_DAYS = 400       # parcel service not edited for > this many days -> stale
SOCRATA_STALE_DAYS = 365
SINGLE_FAMILY_CODES = {"101", "1010"}
SQFT_PER_ACRE = 43_560
SQFT_PER_M2 = 10.763910417


def ma_fiscal_year(d: date) -> int:
    """Massachusetts fiscal year N runs 1 July N-1 to 30 June N."""
    return d.year + 1 if d.month >= 7 else d.year


def _yyyymmdd(v) -> str | None:
    s = str(v or "")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if len(s) == 8 and s.isdigit() else None


def check_parcel_freshness(layer_meta: dict, records: list[dict], today: date) -> tuple[str, list[dict]]:
    """Return (vintage text, list of staleness issues)."""
    issues = []
    edit_ms = (layer_meta.get("editingInfo") or {}).get("lastEditDate")
    edit_date = datetime.fromtimestamp(edit_ms / 1000, timezone.utc).date() if edit_ms else None
    if edit_date is None:
        issues.append({"code": "STALE_PARCEL_UNKNOWN", "severity": "warning",
                       "text": "Parcel service publishes no edit date; data currency cannot be confirmed."})
    elif (today - edit_date).days > LAYER_STALE_DAYS:
        issues.append({"code": "STALE_PARCEL_LAYER", "severity": "warning",
                       "text": f"Parcel service last edited {edit_date}, more than {LAYER_STALE_DAYS} days ago."})
    fys = sorted({r.get("FY") for r in records if r.get("FY")})
    cur = ma_fiscal_year(today)
    if not fys:
        issues.append({"code": "STALE_ASSESSOR_FY_UNKNOWN", "severity": "warning",
                       "text": "Assessor record carries no fiscal year; currency unknown."})
    elif max(fys) < cur - 1:
        issues.append({"code": "STALE_ASSESSOR_FY", "severity": "warning",
                       "text": f"Assessor data is FY{max(fys)}; current fiscal year is FY{cur}. "
                               "Building data may be out of date."})
    elif max(fys) == cur - 1:
        issues.append({"code": "PRIOR_FY_ASSESSOR", "severity": "info",
                       "text": f"Assessor data is FY{max(fys)} (current is FY{cur}); recent changes may be missing."})
    vintage = f"service edited {edit_date or 'unknown'}; assessor FY{'/'.join(map(str, fys)) or '?'}"
    return vintage, issues


def research(address: str, municipality: str, project_type: str, proposed_gfa=None,
             principal_gfa=None, principal_gfa_provenance=None, fetcher: Fetcher | None = None,
             today: date | None = None) -> dict:
    f = fetcher or Fetcher()
    today = today or f.clock().date()
    sources = load_sources()
    req = {"address": address, "municipality": municipality, "project_type": project_type,
           "proposed_gfa_sqft": proposed_gfa, "principal_gfa_sqft": principal_gfa,
           "principal_gfa_provenance": principal_gfa_provenance}
    report = {"meta": {"engine_version": ENGINE_VERSION, "generated_at": f.now_iso(),
                       "status": None, "report_id": None},
              "request": req, "facts": [], "issues": [], "missing": [], "zoning": None,
              "screening": None, "rulesets": [], "pathways": [], "overlay_hits": {},
              "next_steps": [], "resolution": None, "ledger": [], "sources": {},
              "limitations": LIMITATIONS,
              "review": {"status": "pending", "reviewer": None, "reviewed_at": None, "minutes": None,
                         "checklist": REVIEW_CHECKLIST}}
    report["meta"]["report_id"] = hashlib.sha256(
        f"{address}|{municipality}|{report['meta']['generated_at']}".encode()).hexdigest()[:12]

    def finish(status: str) -> dict:
        report["meta"]["status"] = status
        seen, uniq = set(), []
        for i in report["issues"]:
            if (i["code"], i["text"]) not in seen:
                seen.add((i["code"], i["text"]))
                uniq.append(i)
        report["issues"] = uniq
        report["ledger"] = [asdict(e) for e in f.ledger]
        used = {x.get("source_id") for x in report["facts"]} \
            | {c["source_id"] for rs in report["rulesets"] for c in rs["citations"]}
        if report["zoning"]:
            used.add(report["zoning"]["source_id"])
        if report["resolution"]:
            used |= {"ma_address_locator", "ma_parcels"}
        report["sources"] = {k: sources[k] for k in sorted(used) if k in sources}
        report["interpretation"] = None
        if status in ("draft_pending_review", "incomplete"):
            try:
                report["interpretation"] = interpret(report)
            except Exception as e:  # never block the evidence report on the summary layer
                report["interpretation"] = {"provider": None, "status": "error", "errors": [f"{type(e).__name__}: {e}"],
                                            "output": None}
        return report

    # 1. Input validation and the supported-town gate (server-side gate reuses this).
    try:
        rules.validate_inputs(project_type, proposed_gfa, principal_gfa, principal_gfa_provenance)
        muni, cfg = municipality_gate(municipality)
    except (ValueError, AddressError) as e:
        report["issues"].append({"code": "INPUT_REJECTED", "severity": "blocker", "text": str(e)})
        return finish("rejected")
    try:
        state_rs, local_rs = ruleset.load("MA"), ruleset.load(muni)
    except ruleset.RulesetError as e:
        report["issues"].append({"code": "RULESET_INVALID", "severity": "blocker", "text": f"Ruleset invalid: {e}"})
        return finish("rejected")
    report["rulesets"] = [_rs_summary(rs) for rs in (state_rs, local_rs) if rs]
    report["_rulesets_full"] = [rs for rs in (state_rs, local_rs) if rs]

    # 2. Parcel resolution.
    try:
        res = parcels_mod.resolve(f, address, muni, cfg["town_id"])
        layer_meta = f.get_json(parcels_mod.PARCELS, {"f": "json"}) if res.status == "resolved" else {}
    except AddressError as e:
        report["issues"].append({"code": "INPUT_REJECTED", "severity": "blocker", "text": str(e)})
        return finish("rejected")
    except SourceError as e:
        report["issues"].append({"code": "SOURCE_UNAVAILABLE", "severity": "blocker",
                                 "text": f"Parcel/address source unavailable ({e.kind}): {e.detail}. "
                                         "No property facts were produced."})
        return finish("source_unavailable")
    report["resolution"] = {"status": res.status, "reason": res.reason, "loc_id": res.loc_id,
                            "point": res.point, "candidates": res.candidates, "notes": res.notes,
                            "query_urls": res.query_urls}
    if res.status != "resolved":
        report["issues"].append({"code": f"PARCEL_{res.status.upper()}", "severity": "blocker",
                                 "text": f"Parcel {res.status.replace('_', ' ')}: {res.reason}. "
                                         "BuildCheck does not guess between parcels."})
        return finish(res.status)

    parcel_q = res.query_urls[-1]
    retrieved = next((e.retrieved_at for e in f.ledger if e.url == parcel_q), f.now_iso())
    vintage, fresh_issues = check_parcel_freshness(layer_meta, res.records, today)
    report["issues"].extend(fresh_issues)
    facts = report["facts"]

    def pfact(key, label, value, rec, note=None, status=KNOWN, flags=None):
        if value is None or value == "":
            facts.append(Fact.unknown(key, label, note or "not recorded in assessor data",
                                      source_id="ma_parcels", query_url=parcel_q, retrieved_at=retrieved,
                                      record_id=rec.get("PROP_ID"), vintage=vintage))
        else:
            facts.append(Fact(key, label, value, status, "ma_parcels", parcel_q, retrieved,
                              rec.get("PROP_ID"), vintage, note, flags or []))

    unit_cands = [c for c in res.candidates if c.get("type") == "Subaddress" and (c.get("city") or "").upper() == muni
                  and res.point and round(c["x"], 6) == res.point["x"] and round(c["y"], 6) == res.point["y"]]
    if unit_cands:
        report["issues"].append({"code": "ADDRESS_UNIT_DESIGNATION", "severity": "warning",
                                 "text": "State address-point records list a unit designation at this address ("
                                         + "; ".join(sorted({str(c["match_addr"]) for c in unit_cands}))
                                         + "). Confirm how many dwelling units already exist on the property."})
    lot_sqft_assessor = None
    multi = len(res.records) > 1
    if multi:
        report["issues"].append({"code": "MULTI_RECORD_PARCEL", "severity": "high",
                                 "text": f"{len(res.records)} assessor records share this parcel (likely a "
                                         "condominium). ADU rights usually require all owners/association "
                                         "consent; facts below are listed per record."})
    for i, rec in enumerate(sorted(res.records, key=lambda r: r.get("PROP_ID") or "")):
        sfx = f" [record {i + 1}: {rec.get('PROP_ID')}]" if multi else ""
        street, village = split_assessor_street(rec.get("FULL_STR") or "")
        pfact("site_addr" + sfx, "Assessor site address" + sfx, (rec.get("SITE_ADDR") or "").strip() or None, rec,
              note=f"assessor village code {village}" if village else None)
        pfact("parcel_id" + sfx, "Assessor parcel ID" + sfx, rec.get("PROP_ID"), rec)
        pfact("loc_id" + sfx, "MassGIS parcel LOC_ID" + sfx, rec.get("LOC_ID"), rec)
        pfact("use" + sfx, "Assessor use code" + sfx,
              f"{rec.get('USE_CODE')} {rec.get('USE_DESC') or ''}".strip() if rec.get("USE_CODE") else None, rec)
        units = rec.get("UNITS")
        sf = (rec.get("USE_CODE") or "") in SINGLE_FAMILY_CODES
        if units in (None, 0):
            pfact("units" + sfx, "Dwelling units (assessor)" + sfx, None, rec,
                  note="units not recorded (0 or blank in assessor data)")
        elif sf and units > 1:
            pfact("units" + sfx, "Dwelling units (assessor)" + sfx, units, rec, status=CONFLICT,
                  note="conflicts with single-family use code", flags=["conflict"])
            report["issues"].append({"code": "CONFLICT_UNITS", "severity": "high",
                                     "text": f"Assessor use code is single-family but UNITS={units}. Existing "
                                             "unit count must be confirmed (a second unit may already exist)."})
        else:
            pfact("units" + sfx, "Dwelling units (assessor)" + sfx, units, rec)
        if not sf and rec.get("USE_CODE"):
            report["issues"].append({"code": "NOT_SINGLE_FAMILY_USE", "severity": "high",
                                     "text": f"Assessor use is '{rec.get('USE_DESC') or rec.get('USE_CODE')}', not "
                                             "single-family. State ADU protections centre on single-family "
                                             "dwellings; local review needed."})
        pfact("year_built" + sfx, "Year built (assessor)" + sfx, rec.get("YEAR_BUILT") or None, rec)
        res_area, bld_area = rec.get("RES_AREA") or None, rec.get("BLD_AREA") or None
        pfact("res_area" + sfx, "Residential living area, sq ft (assessor RES_AREA)" + sfx, res_area, rec,
              note="assessor living area; NOT regulatory gross floor area")
        pfact("bld_area" + sfx, "Building area, sq ft (assessor BLD_AREA)" + sfx, bld_area, rec,
              note="assessor gross building area; definition differs from 760 CMR 71.00 GFA")
        if res_area and bld_area and res_area > bld_area:
            report["issues"].append({"code": "CONFLICT_AREA", "severity": "warning",
                                     "text": f"Assessor living area ({res_area}) exceeds building area ({bld_area})."})
        pfact("style" + sfx, "Building style (assessor)" + sfx, rec.get("STYLE"), rec)
        pfact("stories" + sfx, "Stories (assessor)" + sfx, rec.get("STORIES"), rec)
        lot, lu = rec.get("LOT_SIZE"), (rec.get("LOT_UNITS") or "").lower()
        if lot and not multi:
            lot_sqft_assessor = round(lot * SQFT_PER_ACRE) if lu.startswith("acre") else (
                round(lot) if lu.startswith(("sq", "sf", "square")) else None)
        if lot and lu.startswith("acre"):
            pfact("lot_size" + sfx, "Lot size (assessor)" + sfx,
                  f"{lot:.4f} acres (= {round(lot * SQFT_PER_ACRE):,} sq ft)", rec,
                  note="assessor figure; not a survey")
        elif lot:
            pfact("lot_size" + sfx, "Lot size (assessor)" + sfx, f"{lot} {lu or 'units unstated'}", rec)
        else:
            pfact("lot_size" + sfx, "Lot size (assessor)" + sfx, None, rec)
        pfact("assessor_zoning" + sfx, "Zoning attribute in assessor record" + sfx, rec.get("ZONING"), rec,
              note="assessor attribute, informational only; official zoning layer governs")
        pfact("fy" + sfx, "Assessor fiscal year" + sfx, rec.get("FY"), rec)

    # Mapped area from geometry (local projection), never the Web Mercator Shape__Area.
    pg = zoning.esri_to_shapely(res.geometry)
    area_sqft = round(zoning.to_local_metres(pg, pg.centroid.y).area * SQFT_PER_M2)
    facts.append(Fact("mapped_area", "Mapped parcel area, sq ft (GIS, approximate)", area_sqft, KNOWN,
                      "ma_parcels", parcel_q, retrieved, res.loc_id, vintage,
                      "computed from MassGIS parcel polygon; parcel maps are not survey-grade"))
    report["lot_area"] = {"assessor_sqft": lot_sqft_assessor, "mapped_sqft": area_sqft, "difference_pct": None,
                          "tolerance_pct": LOT_AREA_TOLERANCE * 100}
    if lot_sqft_assessor:
        diff = (area_sqft - lot_sqft_assessor) / lot_sqft_assessor
        report["lot_area"]["difference_pct"] = round(diff * 100, 1)
        if abs(diff) > LOT_AREA_TOLERANCE:
            report["issues"].append({"code": "LOT_AREA_DISCREPANCY", "severity": "warning",
                                     "text": f"Mapped parcel area ({area_sqft:,} sq ft) differs from the assessor lot "
                                             f"size ({lot_sqft_assessor:,} sq ft) by {diff:+.1%}. Neither figure is a "
                                             "survey; a recorded plan or survey is needed for an authoritative area."})

    # 3. Official zoning.
    try:
        z = zoning.ADAPTERS[cfg["zoning_adapter"]](f, res.geometry)
    except SourceError as e:
        report["issues"].append({"code": "ZONING_UNAVAILABLE", "severity": "blocker",
                                 "text": f"Official zoning source unavailable ({e.kind}): {e.detail}. "
                                         "Zoning district is unknown."})
        facts.append(Fact.unknown("zoning_district", "Official zoning district", "zoning source unavailable",
                                  source_id=sources.get(f"{muni.lower()}_zoning", {}).get("id")))
        return _complete(report, muni, proposed_gfa, principal_gfa, principal_gfa_provenance, finish, None)

    report["map"] = sitemap.build(pg, z.map_geoms, z.retrieved_at,
                                  {"parcel": "ma_parcels", "zoning": z.source_id,
                                   **{n: sp.source_id for n, sp in z.overlay_specs.items()}})
    zdict = {"source_id": z.source_id, "vintage": z.vintage, "vintage_note": z.vintage_note,
             "retrieved_at": z.retrieved_at, "query_urls": z.query_urls,
             "base": [asdict(h) for h in z.base], "overlays": {k: [asdict(h) for h in v] for k, v in z.overlays.items()},
             "multiple_districts": z.multiple_districts, "sliver_threshold": zoning.SLIVER_SHARE}
    report["zoning"] = zdict
    if not z.base:
        facts.append(Fact.unknown("zoning_district", "Official zoning district",
                                  "no zoning polygon intersects the parcel", source_id=z.source_id,
                                  query_url=z.query_urls[0], retrieved_at=z.retrieved_at))
        report["issues"].append({"code": "ZONING_NOT_FOUND", "severity": "blocker",
                                 "text": "No official zoning polygon intersects the parcel."})
    else:
        codes = ", ".join(zoning.fmt_share(h) for h in z.base)
        facts.append(Fact("zoning_district", "Official zoning district(s)", codes,
                          CONFLICT if z.multiple_districts else KNOWN, z.source_id, z.query_urls[0],
                          z.retrieved_at, ",".join(filter(None, (h.record_id for h in z.base))),
                          z.vintage or "unknown", z.vintage_note))
        if z.multiple_districts:
            report["issues"].append({"code": "MULTIPLE_DISTRICTS", "severity": "high",
                                     "text": f"Parcel lies in more than one zoning district: {codes}. Which "
                                             "district's rules govern an ADU must be confirmed with the city."})
        slivers = [h for h in z.base if h.share is not None and h.share < zoning.SLIVER_SHARE]
        if slivers:
            report["issues"].append({"code": "ZONING_SLIVER", "severity": "info",
                                     "text": "Minor overlap(s) under 1% of parcel area with "
                                             + ", ".join(str(h.code) for h in slivers)
                                             + "; likely a mapping artefact, reviewer to confirm."})
        for h in z.material_base:
            if h.code and "/" in h.code:
                base, *ov = h.code.split("/")
                report["issues"].append({"code": "COMBINED_DISTRICT_CODE", "severity": "info",
                                         "text": f"District code {h.code} combines base district {base} with "
                                                 f"overlay component(s) {', '.join(ov)}; overlay rules not evaluated."})
        assessor_z = {(r.get("ZONING") or "").strip().upper() for r in res.records} - {""}
        official = {str(h.code).upper() for h in z.material_base}
        official_bases = {c.split("/")[0] for c in official}
        if assessor_z and not assessor_z & (official | official_bases):
            report["issues"].append({"code": "ZONING_ATTRIBUTE_MISMATCH", "severity": "info",
                                     "text": f"Assessor record zoning ({', '.join(sorted(assessor_z))}) differs from "
                                             f"official zoning layer ({', '.join(sorted(official))}). Official layer used."})
        if not z.vintage:
            report["issues"].append({"code": "ZONING_VINTAGE_UNKNOWN", "severity": "warning",
                                     "text": "Zoning layer publishes no edit date; confirm district against the "
                                             "adopted zoning map."})
        elif (today - date.fromisoformat(z.vintage)).days > SOCRATA_STALE_DAYS:
            report["issues"].append({"code": "STALE_ZONING", "severity": "warning",
                                     "text": f"Zoning layer last updated {z.vintage}, over {SOCRATA_STALE_DAYS} days ago."})

    for name, hits in z.overlays.items():
        spec = z.overlay_specs[name]
        url = z.overlay_urls.get(name, z.query_urls[0])
        vint = (z.vintage or "unknown") if spec.source_id == z.source_id else None
        mat = [h for h in hits if h.share is None or h.share >= zoning.SLIVER_SHARE]
        if mat:
            val = ", ".join(zoning.fmt_share(h) for h in mat)
            facts.append(Fact(f"overlay_{name}", spec.label, val, KNOWN, spec.source_id, url, z.retrieved_at,
                              ",".join(filter(None, (str(h.record_id) for h in mat))), vint))
            report["issues"].append({"code": f"OVERLAY_{name.upper()}", "severity": spec.severity,
                                     "text": f"Parcel intersects {spec.label}: {val}."})
        else:
            facts.append(Fact(f"overlay_{name}", spec.label, "none intersecting in published layer", KNOWN,
                              spec.source_id, url, z.retrieved_at, None, vint,
                              "absence in a GIS layer is not a legal determination"))
    report["overlay_hits"] = {name: [h.code for h in hits if h.share is None or h.share >= zoning.SLIVER_SHARE]
                              for name, hits in z.overlays.items()}
    return _complete(report, muni, proposed_gfa, principal_gfa, principal_gfa_provenance, finish, z)


def _rs_summary(rs: dict) -> dict:
    return {k: rs[k] for k in ("ruleset_id", "jurisdiction", "level", "version", "effective_date", "status",
                               "approved_for_release", "verification", "citations", "requirements")}


def _complete(report, muni, proposed_gfa, principal_gfa, prov, finish, z):
    scr = rules.size_screen(proposed_gfa, principal_gfa, prov)
    report["screening"] = scr
    ctx = {"overlays": report.get("overlay_hits", {}),
           "districts": ", ".join(str(h.code) for h in z.material_base) if z else None}
    full = report.pop("_rulesets_full", [])
    for rs in full:
        report["pathways"].extend(ruleset.evaluate(rs, report["request"]["project_type"], proposed_gfa,
                                                   principal_gfa, prov, ctx))
    local = next((rs for rs in full if rs["level"] == "municipal"), None)
    if local is None or local["status"] == "not_configured":
        report["issues"].append({"code": "LOCAL_RULES_NOT_CONFIGURED", "severity": "high",
                                 "text": f"Local ADU rules for {muni.title()} are not configured in BuildCheck; only "
                                         "state provisions are summarised. Local rules may be more permissive."})
    for rs in full:
        if rs["status"] not in ("approved", "not_configured"):
            what = ("no rule pathways are configured yet" if rs["status"] == "not_configured"
                    else "source-supported research, not a reconciled ruleset")
            report["issues"].append({"code": f"RULESET_UNRECONCILED_{rs['ruleset_id']}", "severity": "warning",
                                     "text": f"{rs['ruleset_id']} v{rs['version']} is '{rs['status']}': {what}. "
                                             "Reviewer must verify."})
    for pw in report["pathways"]:
        if pw["level"] != "municipal" or not pw["project_type_covered"] or pw["customer_display"] != "full":
            continue
        sz = pw["size"]
        if sz["result"] == "within" and scr["size_screen"] in ("above_state_size_threshold", "unknown"):
            report["issues"].append({"code": f"LOCAL_PATHWAY_SIZE_{pw['pathway_id']}", "severity": "info",
                                     "text": f"Proposed size is within the {sz['limit_sqft']:,.0f} sq ft size limit of "
                                             f"'{pw['name']}' ({pw['review']}). Size is one of several conditions; "
                                             "others are unverified or not encoded."})
    if principal_gfa is None:
        report["missing"].append("Principal dwelling gross floor area (regulatory definition) not supplied; "
                                 "size screen is unknown. Assessor areas are not substituted.")
    if proposed_gfa is None:
        report["missing"].append("Proposed ADU size not supplied; size screen is unknown.")
    if scr["basis"] == "assessor_area_not_regulatory":
        report["issues"].append({"code": "GFA_FROM_ASSESSOR", "severity": "warning",
                                 "text": "Principal GFA came from an assessor record, which is not regulatory gross "
                                         f"floor area. Indicative only: {scr['indicative_result'].replace('_', ' ')} "
                                         f"(indicative threshold {scr['indicative_threshold_sqft']} sq ft)."})
    if scr["size_screen"] == "above_state_size_threshold":
        report["issues"].append({"code": "ABOVE_STATE_SIZE", "severity": "high",
                                 "text": f"Proposed {proposed_gfa} sq ft exceeds the state protected-use size "
                                         f"threshold of {scr['state_size_threshold_sqft']:g} sq ft. Local rules "
                                         "may still allow it; requires local review."})
    report["issues"].append({"code": "DISTRICT_CLASSIFICATION_UNREVIEWED", "severity": "high",
                             "text": "Whether this zoning district is a 'single-family residential zoning district' "
                                     "for state ADU protections (a district where single-family homes are allowed by "
                                     "right or by special permit, per researched 760 CMR 71.02) has not been "
                                     "confirmed against the local use regulations."})
    report["missing"].append("Existing accessory structures, setbacks, lot coverage, deed restrictions and utility "
                             "capacity are not in the public datasets used.")
    report["next_steps"] = rules.NEXT_STEPS.get(muni, []) + rules.COMMON_STEPS
    if any(i["code"] in ("OVERLAY_FEMA_FLOOD_ZONES", "OVERLAY_CITY_FLOODPLAINS") for i in report["issues"]):
        report["next_steps"].append("Check the effective FEMA Flood Insurance Rate Map (FEMA Flood Map Service "
                                    "Center) and ask the city which floodplain provisions, if any, apply to the "
                                    "proposed location; a surveyor's elevation information may be requested.")
    if "OVERLAY_LOCAL_HISTORIC_DISTRICTS" in {i["code"] for i in report["issues"]}:
        report["next_steps"].append("Contact the local historic district commission about review of new or "
                                    "altered structures before design work.")
    sev = {"blocker": 0, "high": 1, "warning": 2, "info": 3}
    report["issues"].sort(key=lambda i: sev.get(i["severity"], 9))
    report["facts"] = [x.to_dict() if isinstance(x, Fact) else x for x in report["facts"]]
    blocked = any(i["severity"] == "blocker" for i in report["issues"])
    return finish("incomplete" if blocked else "draft_pending_review")


LIMITATIONS = [
    "This is public-record research, not a legal opinion, engineering assessment, survey or permit decision.",
    "BuildCheck does not determine eligibility or approve any project. Only the municipality can do that.",
    "Assessor parcel maps represent property boundaries approximately and are not an authoritative "
    "boundary record (MassGIS); the registry of deeds and a licensed surveyor are authoritative.",
    "Assessor living or building area is not the regulatory gross floor area used by 760 CMR 71.00.",
    "Absence of an overlay or constraint in a GIS layer is not proof that none applies.",
    "Rulesets marked other than 'approved' are source-supported research that has not been reconciled with the complete current regulation or ordinance.",
    "Data reflects the sources on the retrieval dates shown in the source ledger.",
]

from .review import CHECKLIST as REVIEW_CHECKLIST  # noqa: E402
from .interpret import interpret  # noqa: E402
