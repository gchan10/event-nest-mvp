"""Address -> exact parcel resolution. Never guesses: returns resolved, ambiguous or not_found.

Strategy (attribute WHERE queries on the statewide parcel layer time out, spatial ones don't):
1. MassGIS address-point locator, accepting only PointAddress/Subaddress candidates whose
   house number and street exactly equal the input and whose city is the requested town.
2. Point-in-polygon query against the MassGIS parcel layer for each accepted point.
3. The parcel must lie in the requested TOWN_ID and its assessor address must equal the input.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .address import ParsedAddress, address_matches, parse_address, normalize_street
from .http import Fetcher

LOCATOR = ("https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/"
           "MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates")
PARCELS = ("https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/"
           "Massachusetts_Property_Tax_Parcels/FeatureServer/0")

# Owner name/mailing fields are deliberately not requested: not needed for ADU research.
PARCEL_FIELDS = ",".join([
    "OBJECTID", "MAP_PAR_ID", "LOC_ID", "PROP_ID", "POLY_TYPE", "TOWN_ID", "SITE_ADDR", "ADDR_NUM",
    "FULL_STR", "LOCATION", "CITY", "ZIP", "USE_CODE", "USE_DESC", "ZONING", "YEAR_BUILT",
    "BLD_AREA", "RES_AREA", "UNITS", "NUM_ROOMS", "STYLE", "STORIES", "LOT_SIZE", "LOT_UNITS",
    "FY", "LAST_EDIT", "BLDG_VAL", "LAND_VAL", "TOTAL_VAL", "Shape__Area"])
PARCEL_POLY_TYPES = {"FEE", "TAX"}


@dataclass
class Resolution:
    status: str  # resolved | ambiguous | not_found
    reason: str
    parsed: ParsedAddress | None = None
    point: dict | None = None  # {"x": lon, "y": lat}
    loc_id: str | None = None
    records: list[dict] = field(default_factory=list)  # assessor records on the parcel
    geometry: dict | None = None  # esri rings, WGS84
    candidates: list[dict] = field(default_factory=list)
    query_urls: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _locator_candidates(f: Fetcher, parsed: ParsedAddress, city: str) -> list[dict]:
    params = {"Address": parsed.line, "City": city.title(), "Region": "MA", "outSR": 4326,
              "outFields": "Match_addr,Addr_type,Score,City,Postal,AddNum,StPreDir,StName,StType,StDir,SubAddr",
              "maxLocations": 10, "f": "json"}
    return f.get_json(LOCATOR, params).get("candidates", [])


def _cand_street(a: dict) -> str:
    return normalize_street(" ".join(p for p in (a.get("StPreDir"), a.get("StName"), a.get("StType"), a.get("StDir")) if p))


def _parcels_at(f: Fetcher, x: float, y: float, geometry: bool) -> list[dict]:
    params = {"geometry": f"{x},{y}", "geometryType": "esriGeometryPoint", "inSR": 4326,
              "spatialRel": "esriSpatialRelIntersects", "outFields": PARCEL_FIELDS,
              "returnGeometry": "true" if geometry else "false", "outSR": 4326, "f": "json"}
    return f.get_json(f"{PARCELS}/query", params).get("features", [])


def resolve(f: Fetcher, address: str, municipality: str, town_id: int) -> Resolution:
    parsed = parse_address(address)
    res = Resolution(status="not_found", reason="", parsed=parsed)
    cands = _locator_candidates(f, parsed, municipality)
    res.query_urls.append(f.ledger[-1].url)
    accepted, near = [], []
    for c in cands:
        a = c.get("attributes", {})
        same = (a.get("Addr_type") in ("PointAddress", "Subaddress")
                and str(a.get("AddNum", "")).upper() == parsed.number
                and _cand_street(a) == parsed.street
                and (a.get("City") or "").upper() == municipality)
        (accepted if same else near).append({"match_addr": a.get("Match_addr"), "score": c.get("score"),
                                             "type": a.get("Addr_type"), "city": a.get("City"),
                                             "x": c["location"]["x"], "y": c["location"]["y"]})
    res.candidates = accepted + near
    if not accepted:
        res.reason = "no exact address point in this municipality"
        if near:
            res.notes.append("Locator suggested non-exact alternatives (not used): "
                             + "; ".join(f"{n['match_addr']} (score {n['score']})" for n in near[:3]))
        return res

    # Distinct locations (subaddress units of one building share a point).
    points = {(round(a["x"], 6), round(a["y"], 6)) for a in accepted}
    if parsed.unit:
        res.notes.append(f"Unit '{parsed.unit}' given: unit-level (condominium) records are not resolved; "
                         "ADU questions apply to the whole lot.")
    by_loc: dict[str, list[dict]] = {}
    geom_by_loc: dict[str, dict] = {}
    for x, y in sorted(points):
        feats = _parcels_at(f, x, y, geometry=True)
        res.query_urls.append(f.ledger[-1].url)
        for ft in feats:
            at = ft["attributes"]
            if at.get("POLY_TYPE") not in PARCEL_POLY_TYPES:
                continue
            by_loc.setdefault(at.get("LOC_ID") or f"OID{at['OBJECTID']}", []).append(at)
            geom_by_loc.setdefault(at.get("LOC_ID") or f"OID{at['OBJECTID']}", ft.get("geometry"))
    res.point = {"x": sorted(points)[0][0], "y": sorted(points)[0][1]}

    if not by_loc:
        res.reason = "address point does not fall inside a tax parcel"
        return res
    if len(by_loc) > 1:
        res.status, res.reason = "ambiguous", f"address points fall on {len(by_loc)} different parcels"
        res.candidates = [{"loc_id": k, "site_addr": sorted({r.get('SITE_ADDR') or '' for r in v})} for k, v in by_loc.items()]
        return res

    loc_id, records = next(iter(by_loc.items()))
    res.loc_id, res.geometry = loc_id, geom_by_loc[loc_id]
    # Dedupe identical records (the same assessor row can be hit from several points).
    uniq = {r["OBJECTID"]: r for r in records}
    res.records = list(uniq.values())

    wrong_town = [r for r in res.records if r.get("TOWN_ID") != town_id]
    if wrong_town:
        res.status, res.reason = "not_found", "parcel at this address point is in a different municipality"
        return res
    matching = [r for r in res.records if address_matches(parsed, r.get("ADDR_NUM"), r.get("FULL_STR"))]
    if not matching:
        res.status = "ambiguous"
        res.reason = ("address point lies on a parcel whose assessor address differs: "
                      + "; ".join(sorted({r.get('SITE_ADDR') or 'none' for r in res.records})))
        return res
    if len(res.records) > 1:
        res.notes.append(f"{len(res.records)} assessor records are stacked on this parcel "
                         "(typically condominium units); building-level facts are reported per record.")
    res.status, res.reason = "resolved", "exact address point inside one parcel with matching assessor address"
    return res
