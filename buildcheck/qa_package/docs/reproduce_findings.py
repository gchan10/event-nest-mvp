"""Independently recompute BuildCheck's material spatial findings from the recorded raw API responses.

Standalone: needs only Python 3.10+ and shapely (pip install shapely). Optional: pyproj, for a cross-check in
Massachusetts State Plane (EPSG:26986, metres) instead of BuildCheck's local equirectangular projection.

    python3 reproduce_findings.py 96-olde-field-rd-newton
    python3 reproduce_findings.py            # all samples found next to this script

For each sample it reads raw_responses/<sample>/manifest.json and recomputes:
1. parcel match: the geocoder candidate(s) with score, address type and town; the parcel record(s) returned at
   that point (TOWN_ID, POLY_TYPE, ADDR_NUM, FULL_STR, SITE_ADDR);
2. mapped parcel area (sq ft) from the parcel polygon;
3. for every zoning / overlay layer queried: each intersecting feature and its share of the parcel area.
It does not import any BuildCheck code.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from shapely.geometry import MultiPolygon, Polygon, shape
from shapely.validation import make_valid

try:
    from pyproj import Transformer
    STATE_PLANE = Transformer.from_crs(4326, 26986, always_xy=True)
except Exception:  # pyproj optional
    STATE_PLANE = None

HERE = Path(__file__).resolve().parent
SQFT_PER_M2 = 10.763910417


def esri_polygon(geom):
    rings = geom.get("rings", [])
    def signed(r):
        return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(r, r[1:]))
    outers = [Polygon(r) for r in rings if signed(r) <= 0]   # Esri: outer rings clockwise
    holes = [Polygon(r) for r in rings if signed(r) > 0]
    polys = [Polygon(o.exterior.coords, [h.exterior.coords for h in holes if o.contains(h.representative_point())])
             for o in outers]
    return make_valid(polys[0] if len(polys) == 1 else MultiPolygon(polys))


def equirect(g, lat0):
    kx, ky = 111_320.0 * math.cos(math.radians(lat0)), 110_574.0
    from shapely import transform
    import numpy as np
    return transform(g, lambda c: c * np.array([kx, ky]))


def stateplane(g):
    import numpy as np
    from shapely import transform
    return transform(g, lambda c: np.column_stack(STATE_PLANE.transform(c[:, 0], c[:, 1])))


def features(doc):
    """(attributes, shapely geometry or None) for ArcGIS JSON or GeoJSON responses."""
    out = []
    for ft in doc.get("features", []):
        if "attributes" in ft:
            g = esri_polygon(ft["geometry"]) if ft.get("geometry") else None
            out.append(({k: v for k, v in ft["attributes"].items() if not k.lower().startswith("shape")}, g))
        else:
            out.append((ft.get("properties", {}), shape(ft["geometry"]) if ft.get("geometry") else None))
    return out


def run(sample_dir: Path):
    man = json.loads((sample_dir / "manifest.json").read_text())
    print(f"\n=== {man['sample']} ===")
    by_role = {}
    for r in man["requests"]:
        by_role.setdefault(r["role"], []).append(r)
    load = lambda r: json.loads((sample_dir / r["file"]).read_text())

    geo = load(by_role["geocoder"][0])
    print("1. Geocoder candidates (BuildCheck accepts only PointAddress/Subaddress, exact number+street, same town):")
    for c in geo.get("candidates", []):
        a = c.get("attributes", {})
        print(f"   {a.get('Match_addr')} | score {c.get('score')} | {a.get('Addr_type')} | city {a.get('City')} | "
              f"x={c['location']['x']:.6f} y={c['location']['y']:.6f}")
    parcel_doc = load(by_role["parcel_at_point"][0])
    print("   Parcel record(s) at the address point:")
    pgeom = None
    for at, g in features(parcel_doc):
        print(f"   PROP_ID {at.get('PROP_ID')} | LOC_ID {at.get('LOC_ID')} | TOWN_ID {at.get('TOWN_ID')} | POLY_TYPE "
              f"{at.get('POLY_TYPE')} | ADDR_NUM {at.get('ADDR_NUM')} | FULL_STR {at.get('FULL_STR')!r} | SITE_ADDR "
              f"{at.get('SITE_ADDR')!r} | FY {at.get('FY')}")
        pgeom = pgeom or g
    lat0 = pgeom.centroid.y
    pm = equirect(pgeom, lat0)
    print(f"2. Mapped parcel area: {pm.area * SQFT_PER_M2:,.0f} sq ft (local equirectangular)"
          + (f"; {stateplane(pgeom).area * SQFT_PER_M2:,.0f} sq ft (EPSG:26986)" if STATE_PLANE else ""))
    pa_sp = stateplane(pgeom).area if STATE_PLANE else None
    print("3. Layer intersections (share of parcel area):")
    for r in man["requests"]:
        if r["role"] not in ("zoning", "overlay"):
            continue
        feats = features(load(r))
        print(f"   [{r['layer']}] {len(feats)} feature(s) returned")
        for at, g in feats:
            label = {k: at[k] for k in r.get("label_fields", []) if k in at}
            if g is None:
                print(f"     {label}: geometry withheld by service")
                continue
            s1 = pm.intersection(equirect(make_valid(g), lat0)).area / pm.area
            s2 = (stateplane(pgeom).intersection(stateplane(make_valid(g))).area / pa_sp) if STATE_PLANE else None
            print(f"     {label}: {s1:.2%}" + (f" (state plane {s2:.2%})" if s2 is not None else ""))


if __name__ == "__main__":
    base = HERE / "raw_responses"
    names = sys.argv[1:] or sorted(p.name for p in base.iterdir() if (p / "manifest.json").exists())
    if STATE_PLANE is None:
        print("(pyproj not installed: state-plane cross-check skipped)")
    for n in names:
        run(base / n)
