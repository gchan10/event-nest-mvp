"""Official zoning lookups by parcel-polygon intersection, with overlap shares.

A parcel touching more than one district (above a sliver threshold) is flagged. Slivers
below the threshold are still listed: they are usually digitising artefacts, but a
reviewer must confirm.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Callable

from shapely.geometry import MultiPolygon, Polygon, shape
import numpy as np
import shapely
from shapely.validation import make_valid

from .http import Fetcher

NEWTON_MS = "https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer"
CAMBRIDGE_GEOJSON = "https://data.cambridgema.gov/resource/yc3q-q3hf.geojson"
CAMBRIDGE_META = "https://data.cambridgema.gov/api/views/yc3q-q3hf.json"
SLIVER_SHARE = 0.01  # < 1% of parcel area


def esri_to_shapely(geom: dict) -> Polygon | MultiPolygon:
    """Esri polygon rings -> shapely. Outer rings are clockwise, holes counter-clockwise."""
    outers, holes = [], []
    for ring in geom.get("rings", []):
        p = Polygon(ring)
        # shapely: exterior CCW positive area; Esri outer rings are CW.
        (holes if _signed_area(ring) > 0 else outers).append(p)
    polys = []
    for o in outers:
        hs = [h.exterior.coords for h in holes if o.contains(h.representative_point())]
        polys.append(Polygon(o.exterior.coords, hs))
    g = polys[0] if len(polys) == 1 else MultiPolygon(polys)
    return make_valid(g)


def _signed_area(ring) -> float:
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:]))


def to_local_metres(g, lat0: float):
    """Equirectangular projection about the parcel: adequate for area *shares* within a lot."""
    kx = 111_320.0 * math.cos(math.radians(lat0))
    ky = 110_574.0
    return shapely.transform(g, lambda c: c * np.array([kx, ky]))


def esri_rings_wgs84(g) -> dict:
    polys = list(g.geoms) if hasattr(g, "geoms") else [g]
    rings = []
    for p in polys:
        if not isinstance(p, Polygon):
            continue
        ext = list(p.exterior.coords)
        rings.append(ext if _signed_area(ext) < 0 else ext[::-1])  # CW outer
        for h in p.interiors:
            hc = list(h.coords)
            rings.append(hc if _signed_area(hc) > 0 else hc[::-1])
    return {"rings": rings, "spatialReference": {"wkid": 4326}}


@dataclass
class ZoneHit:
    layer: str
    code: str | None
    attributes: dict
    share: float | None  # share of parcel area, 0..1; None when the service withholds geometry
    record_id: str | None
    interior_point_inside: bool | None = None  # fallback test when share is None


@dataclass
class ZoningResult:
    source_id: str
    base: list[ZoneHit] = field(default_factory=list)
    overlays: dict[str, list[ZoneHit]] = field(default_factory=dict)
    overlay_specs: dict[str, "OverlaySpec"] = field(default_factory=dict)
    overlay_urls: dict[str, str] = field(default_factory=dict)
    query_urls: list[str] = field(default_factory=list)
    vintage: str | None = None
    vintage_note: str | None = None
    retrieved_at: str | None = None
    map_geoms: list = field(default_factory=list)  # (layer, code, shapely geometry WGS84) for the site map

    @property
    def material_base(self) -> list[ZoneHit]:
        return [h for h in self.base if h.share is None or h.share >= SLIVER_SHARE]

    @property
    def multiple_districts(self) -> bool:
        return len({h.code for h in self.material_base}) > 1


def _share(parcel_m, zone_geom_wgs, lat0) -> float | None:
    if zone_geom_wgs is None:
        return None
    z = to_local_metres(make_valid(zone_geom_wgs), lat0)
    if parcel_m.area <= 0:
        return None
    return round(parcel_m.intersection(z).area / parcel_m.area, 4)


def _merge(hits: list[ZoneHit]) -> list[ZoneHit]:
    """Combine several polygons of the same district into one hit with summed share."""
    out: dict[tuple, ZoneHit] = {}
    for h in hits:
        k = (h.layer, h.code)
        if k in out:
            prev = out[k]
            prev.share = None if prev.share is None or h.share is None else round(min(1.0, prev.share + h.share), 4)
            prev.record_id = ",".join(filter(None, [prev.record_id, h.record_id]))
        else:
            out[k] = ZoneHit(h.layer, h.code, h.attributes, h.share, h.record_id, h.interior_point_inside)
    return sorted(out.values(), key=lambda h: -(h.share or 0))


@dataclass(frozen=True)
class OverlaySpec:
    name: str
    label: str
    source_id: str
    kind: str          # "arcgis" | "socrata"
    url: str           # ArcGIS layer query URL or Socrata .geojson endpoint
    code: Callable[[dict], str | None]
    severity: str = "high"


MA_NFHL = ("https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/"
           "FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query")
MA_ZONE2 = "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query"


def _nfhl_code(a: dict) -> str | None:
    z = a.get("FLD_ZONE")
    if not z:
        return None
    sub = a.get("ZONE_SUBTY")
    sfha = " (Special Flood Hazard Area)" if a.get("SFHA_TF") == "T" else ""
    return f"{z}{' ' + sub if sub else ''}{sfha}"


STATEWIDE_OVERLAYS = [
    OverlaySpec("fema_flood_zones", "FEMA flood hazard zone (National Flood Hazard Layer)", "ma_nfhl", "arcgis",
                MA_NFHL, _nfhl_code),
    OverlaySpec("zone2_wellhead", "MassDEP Zone II wellhead protection area (water supply; local aquifer "
                "protection rules may apply)", "ma_zone2", "arcgis", MA_ZONE2,
                lambda a: f"Zone II {a.get('ZII_NUM')} ({a.get('SUPPLIER') or 'supplier n/a'})", "warning"),
]
NEWTON_OVERLAYS = [
    OverlaySpec("village_center_overlay", "Village Center Overlay District", "newton_zoning", "arcgis",
                f"{NEWTON_MS}/2/query", lambda a: a.get("Zone") or a.get("Name")),
    OverlaySpec("local_historic_districts", "Local Historic District (exterior changes may need historic "
                "commission review)", "newton_zoning", "arcgis", f"{NEWTON_MS}/6/query", lambda a: a.get("Name")),
    OverlaySpec("city_floodplains", "City floodplain/stream buffer (floodplain ordinance may apply)",
                "newton_zoning", "arcgis", f"{NEWTON_MS}/1/query", lambda a: a.get("Name") or a.get("Type")),
]
CAMBRIDGE_OVERLAYS = [
    OverlaySpec("cambridge_zoning_overlays", "Cambridge zoning overlay district", "cambridge_overlays", "socrata",
                "https://data.cambridgema.gov/resource/bxi3-5pn3.geojson",
                lambda a: " ".join(filter(None, [a.get("name"), f"(Art. {a['article']})" if a.get("article") else None]))),
    OverlaySpec("local_historic_districts", "Cambridge Historic District (historical commission review may apply)",
                "cambridge_historic", "socrata", "https://data.cambridgema.gov/resource/s26k-kx4t.geojson",
                lambda a: a.get("name")),
    OverlaySpec("neighborhood_conservation_districts", "Cambridge Neighborhood Conservation District "
                "(commission review may apply)", "cambridge_ncd", "socrata",
                "https://data.cambridgema.gov/resource/njvn-npey.geojson", lambda a: a.get("name")),
    OverlaySpec("historic_landmarks", "Cambridge historical landmark or preservation easement", "cambridge_landmarks",
                "socrata", "https://data.cambridgema.gov/resource/9vpk-eve9.geojson",
                lambda a: " ".join(filter(None, [a.get("historic_n"), a.get("property_t")])) or "landmark/easement"),
]


def _arcgis_hits(f: Fetcher, spec: OverlaySpec, pg, pm, lat0, res: "ZoningResult") -> list[ZoneHit]:
    params = {"geometry": json.dumps(esri_rings_wgs84(pg)), "geometryType": "esriGeometryPolygon", "inSR": 4326,
              "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "true",
              "outSR": 4326, "f": "json"}
    data = f.get_json(spec.url, params, method="POST")
    res.query_urls.append(f"{spec.url} (POST, parcel polygon intersects)")
    hits = []
    for ft in data.get("features", []):
        at = {k: v for k, v in ft["attributes"].items() if not k.lower().startswith("shape")}
        zg = esri_to_shapely(ft["geometry"]) if ft.get("geometry") else None
        if zg is not None:
            res.map_geoms.append((spec.name, spec.code(at), zg))
        hits.append(ZoneHit(spec.name, spec.code(at), at, _share(pm, zg, lat0),
                            str(at.get("OBJECTID")) if at.get("OBJECTID") is not None else None))
    hits = _merge(hits)
    if any(h.share is None for h in hits):
        # Geometry withheld: test the parcel's interior point instead.
        ip = pg.representative_point()
        pt = f.get_json(spec.url, {"geometry": f"{ip.x},{ip.y}", "geometryType": "esriGeometryPoint", "inSR": 4326,
                                   "spatialRel": "esriSpatialRelIntersects", "returnIdsOnly": "true", "f": "json"})
        inside_ids = {str(i) for i in (pt.get("objectIds") or [])}
        for h in hits:
            if h.share is None:
                h.interior_point_inside = bool(set((h.record_id or "").split(",")) & inside_ids)
    return hits


def _socrata_hits(f: Fetcher, spec: OverlaySpec, pg, pm, lat0, res: "ZoningResult") -> list[ZoneHit]:
    simple = pg.simplify(0.0000005, preserve_topology=True)
    data = f.get_json(spec.url, {"$where": f"intersects(the_geom, '{simple.wkt}')", "$limit": 50})
    res.query_urls.append(f.ledger[-1].url)
    hits = []
    for ft in data.get("features", []):
        props = ft.get("properties", {})
        zg = shape(ft["geometry"]) if ft.get("geometry") else None
        if zg is not None:
            res.map_geoms.append((spec.name, spec.code(props), zg))
        hits.append(ZoneHit(spec.name, spec.code(props), props, _share(pm, zg, lat0),
                            props.get("zcode") or props.get("ordnum") or props.get("name")))
    return _merge(hits)


def _overlays(f: Fetcher, specs, pg, pm, lat0, res: "ZoningResult"):
    for spec in specs:
        fn = _arcgis_hits if spec.kind == "arcgis" else _socrata_hits
        res.overlays[spec.name] = fn(f, spec, pg, pm, lat0, res)
        res.overlay_specs[spec.name] = spec
        res.overlay_urls[spec.name] = res.query_urls[-1]


def newton(f: Fetcher, parcel_geom: dict) -> ZoningResult:
    pg = esri_to_shapely(parcel_geom)
    lat0 = pg.centroid.y
    pm = to_local_metres(pg, lat0)
    res = ZoningResult(source_id="newton_zoning", retrieved_at=f.now_iso())
    res.vintage_note = ("Newton's zoning map service publishes no edit date, and the sampled features carry no "
                        "last-edited date, so the data vintage is unknown. Confirm against the official zoning map.")
    base = OverlaySpec("zoning", "Zoning", "newton_zoning", "arcgis", f"{NEWTON_MS}/5/query", lambda a: a.get("Zoning"))
    res.base = _arcgis_hits(f, base, pg, pm, lat0, res)
    _overlays(f, NEWTON_OVERLAYS + STATEWIDE_OVERLAYS, pg, pm, lat0, res)
    return res


def cambridge(f: Fetcher, parcel_geom: dict) -> ZoningResult:
    pg = esri_to_shapely(parcel_geom)
    lat0 = pg.centroid.y
    pm = to_local_metres(pg, lat0)
    res = ZoningResult(source_id="cambridge_zoning", retrieved_at=f.now_iso())
    meta = f.get_json(CAMBRIDGE_META)
    rows_updated = meta.get("rowsUpdatedAt")
    if rows_updated:
        from datetime import datetime, timezone
        res.vintage = datetime.fromtimestamp(rows_updated, timezone.utc).date().isoformat()
        res.vintage_note = ("Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. "
                            "Cambridge GIS metadata reports a modification date of 2026-10-05.")
    base = OverlaySpec("zoning", "Zoning", "cambridge_zoning", "socrata", CAMBRIDGE_GEOJSON,
                       lambda a: a.get("zone_type"))
    res.base = _socrata_hits(f, base, pg, pm, lat0, res)
    _overlays(f, CAMBRIDGE_OVERLAYS + STATEWIDE_OVERLAYS, pg, pm, lat0, res)
    return res


ADAPTERS = {"newton": newton, "cambridge": cambridge}


def fmt_share(h: ZoneHit) -> str:
    if h.share is None:
        if h.interior_point_inside is None:
            return f"{h.code} (share of parcel unknown)"
        where = "includes" if h.interior_point_inside else "does not include"
        return f"{h.code} (share unknown: layer withholds geometry; zone {where} the parcel's interior point)"
    if h.share == 0:
        return f"{h.code} (boundary contact only, ~0% of parcel)"
    if h.share < 0.01:
        return f"{h.code} (<1% of parcel)"
    return f"{h.code} ({h.share:.0%} of parcel)"
