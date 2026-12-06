"""Property and site map: clip already-retrieved, reuse-cleared geometry to a window around the parcel and draw
it as a self-contained SVG. No basemap tiles, imagery or third-party mapping service is used.

Only features that intersect the parcel are retrieved by the engine, so the map shows those features (clipped
to the map window) and nothing else: neighbouring parcels, streets and districts that do not touch the parcel
are not drawn. The legend says so.
"""
from __future__ import annotations

import math

from shapely.geometry import MultiPolygon, Polygon, box, mapping, shape
from shapely.validation import make_valid

from .zoning import to_local_metres

# Draw order (bottom to top) and styling. Layer names match zoning.OverlaySpec names; "zoning" is the base layer.
LAYERS = {
    "zoning": {"label": "Zoning district (official layer)", "fill": "#eef1f5", "stroke": "#8a94a6", "dash": "", "op": 1},
    "village_center_overlay": {"label": "Village center overlay", "fill": "none", "stroke": "#6b4fa0", "dash": "6 3", "op": 1},
    "cambridge_zoning_overlays": {"label": "Zoning overlay district", "fill": "none", "stroke": "#6b4fa0", "dash": "6 3", "op": 1},
    "zone2_wellhead": {"label": "MassDEP Zone II water-supply area", "fill": "#d9ecd9", "stroke": "#3f7f3f", "dash": "2 3", "op": .55},
    "fema_flood_zones": {"label": "FEMA flood zone", "fill": "#a9cbec", "stroke": "#2f6db5", "dash": "", "op": .75},
    "city_floodplains": {"label": "City floodplain / stream buffer", "fill": "#cfe3f5", "stroke": "#2f6db5", "dash": "4 2", "op": .6},
    "local_historic_districts": {"label": "Local historic district", "fill": "#ead9b8", "stroke": "#8a6a2f", "dash": "7 3", "op": .45},
    "neighborhood_conservation_districts": {"label": "Neighborhood conservation district", "fill": "#ead9b8", "stroke": "#8a6a2f", "dash": "3 3", "op": .35},
    "historic_landmarks": {"label": "Historic landmark / preservation easement", "fill": "#e4c9a0", "stroke": "#8a6a2f", "dash": "", "op": .5},
}
FLOODWAY = {"label": "FEMA regulatory floodway", "fill": "url(#hatch-floodway)", "stroke": "#1d4f8f", "dash": "", "op": 1}
ROUND = 6  # decimal degrees ≈ 0.1 m


def _polys(g):
    g = make_valid(g)
    if isinstance(g, Polygon):
        return [g] if not g.is_empty else []
    if isinstance(g, MultiPolygon):
        return [p for p in g.geoms if not p.is_empty]
    if hasattr(g, "geoms"):
        return [p for x in g.geoms for p in _polys(x)]
    return []


def _round(geojson: dict) -> dict:
    def r(c):
        return [r(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], ROUND), round(c[1], ROUND)]
    return {"type": geojson["type"], "coordinates": r(geojson["coordinates"])}


def window(parcel, aspect: float = 2.4, pad_frac: float = 0.45, min_pad_m: float = 20.0):
    """Map window in WGS84 around the parcel, padded and stretched to the requested width/height aspect."""
    minx, miny, maxx, maxy = parcel.bounds
    lat0 = (miny + maxy) / 2
    kx, ky = 111_320.0 * math.cos(math.radians(lat0)), 110_574.0
    w_m, h_m = (maxx - minx) * kx, (maxy - miny) * ky
    pad = max(min_pad_m, pad_frac * max(w_m, h_m))
    w_m, h_m = w_m + 2 * pad, h_m + 2 * pad
    if w_m / h_m < aspect:
        w_m = h_m * aspect
    else:
        h_m = w_m / aspect
    cx, cy = (minx + maxx) / 2, lat0
    return box(cx - w_m / 2 / kx, cy - h_m / 2 / ky, cx + w_m / 2 / kx, cy + h_m / 2 / ky)


def build(parcel, feats: list, retrieved_at: str | None, sources: dict) -> dict:
    """parcel: shapely WGS84 polygon; feats: [(layer, code, geometry)] as captured by zoning.py."""
    win = window(parcel)
    out = []
    for layer, code, g in feats:
        if layer not in LAYERS or g is None:
            continue
        clipped = make_valid(g).intersection(win)
        polys = _polys(clipped.simplify(0.000002, preserve_topology=True))
        if not polys:
            continue
        geom = polys[0] if len(polys) == 1 else MultiPolygon(polys)
        floodway = layer == "fema_flood_zones" and "FLOODWAY" in str(code or "").upper()
        out.append({"layer": layer, "code": code, "floodway": floodway, "geometry": _round(mapping(geom))})
    order = list(LAYERS)
    out.sort(key=lambda f: (order.index(f["layer"]), f["floodway"]))
    return {"window": list(win.bounds), "parcel": _round(mapping(parcel)), "features": out,
            "retrieved_at": retrieved_at, "sources": sources,
            "note": ("Only features that intersect the parcel were retrieved; surrounding parcels, streets and "
                     "districts are not shown. Parcel lines are approximate assessor mapping, not a survey.")}


def _scale_bar(width_m: float) -> tuple[float, str]:
    target = width_m / 4
    for nice in (5, 10, 15, 20, 25, 30, 40, 50, 75, 100, 150, 200, 250, 500):
        if nice >= target * 0.6:
            return nice, f"{nice} m ≈ {round(nice * 3.28084):,} ft"
    return 500, "500 m"


def svg(m: dict, width: int = 640) -> str:
    """Render the map dict to a standalone SVG string (no external resources)."""
    minx, miny, maxx, maxy = m["window"]
    lat0 = (miny + maxy) / 2
    win_m = to_local_metres(box(minx, miny, maxx, maxy), lat0)
    bx0, by0, bx1, by1 = win_m.bounds
    sc = width / (bx1 - bx0)
    height = round((by1 - by0) * sc)

    def path(geojson) -> str:
        g = to_local_metres(shape(geojson), lat0)
        d = []
        for p in _polys(g):
            for ring in [p.exterior, *p.interiors]:
                pts = [f"{(x - bx0) * sc:.1f},{(by1 - y) * sc:.1f}" for x, y in ring.coords]
                d.append("M" + "L".join(pts) + "Z")
        return " ".join(d)

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" '
             f'role="img" aria-label="Site map: parcel outline with mapped zoning and overlay features">',
             '<defs><pattern id="hatch-floodway" width="7" height="7" patternUnits="userSpaceOnUse" '
             'patternTransform="rotate(45)"><rect width="7" height="7" fill="#5d8fcc"/>'
             '<line x1="0" y1="0" x2="0" y2="7" stroke="#1d4f8f" stroke-width="3"/></pattern></defs>',
             f'<rect width="{width}" height="{height}" fill="#fbfbfa"/>']
    labels = []
    for f in m["features"]:
        st = FLOODWAY if f["floodway"] else LAYERS[f["layer"]]
        dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
        parts.append(f'<path d="{path(f["geometry"])}" fill="{st["fill"]}" fill-opacity="{st["op"]}" '
                     f'stroke="{st["stroke"]}" stroke-width="1.2"{dash} fill-rule="evenodd"/>')
        if f["layer"] == "zoning" and f.get("code"):
            g = to_local_metres(shape(f["geometry"]), lat0)
            pt = g.representative_point()
            labels.append((pt.x, pt.y, str(f["code"])))
    parts.append(f'<path d="{path(m["parcel"])}" fill="none" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"/>')
    parts.append(f'<path d="{path(m["parcel"])}" fill="none" stroke="#111827" stroke-width="2.6" stroke-linejoin="round"/>')
    for x, y, t in labels:
        sx, sy = (x - bx0) * sc, (by1 - y) * sc
        parts.append(f'<text x="{sx:.0f}" y="{sy:.0f}" font-size="13" font-family="Helvetica, Arial, sans-serif" '
                     f'fill="#4b5563" text-anchor="middle" paint-order="stroke" stroke="#fbfbfa" stroke-width="3">'
                     f'{_esc(t)}</text>')
    # scale bar and north arrow
    nice, lab = _scale_bar(bx1 - bx0)
    L = nice * sc
    y = height - 18
    parts.append(f'<g font-family="Helvetica, Arial, sans-serif" font-size="11" fill="#111827">'
                 f'<rect x="14" y="{y - 14}" width="{L + 12:.0f}" height="26" fill="#ffffff" fill-opacity=".85"/>'
                 f'<line x1="20" y1="{y}" x2="{20 + L:.1f}" y2="{y}" stroke="#111827" stroke-width="2"/>'
                 f'<line x1="20" y1="{y - 5}" x2="20" y2="{y + 3}" stroke="#111827" stroke-width="2"/>'
                 f'<line x1="{20 + L:.1f}" y1="{y - 5}" x2="{20 + L:.1f}" y2="{y + 3}" stroke="#111827" stroke-width="2"/>'
                 f'<text x="20" y="{y - 6}">{_esc(lab)}</text></g>')
    parts.append(f'<g transform="translate({width - 26},26)"><path d="M0,-14 L7,8 L0,3 L-7,8 Z" fill="#111827"/>'
                 '<text y="22" text-anchor="middle" font-size="11" font-family="Helvetica, Arial, sans-serif">N</text></g>')
    parts.append("</svg>")
    return "".join(parts)


def legend(m: dict) -> list[dict]:
    seen, out = set(), [{"label": "Parcel outline (approximate assessor mapping, not a survey)", "fill": "none",
                         "stroke": "#111827", "dash": "", "op": 1, "thick": True}]
    for f in m["features"]:
        st = FLOODWAY if f["floodway"] else LAYERS[f["layer"]]
        if st["label"] in seen:
            continue
        seen.add(st["label"])
        out.append({**st, "fill": "#5d8fcc" if f["floodway"] else st["fill"]})
    return out


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
