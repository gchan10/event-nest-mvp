"""Build fact-level evidence ledgers and minimal raw responses for the three sample reports.

    python3 scripts/qa_evidence.py

Output: qa_package/generated/evidence/
  <sample>_evidence.md / .csv          fact-level ledger, parcel match, zoning/overlay shares, size arithmetic
  raw_responses/<sample>/NN_*.json     recorded API responses the sample used (personal-data scanned)
  raw_responses/<sample>/manifest.json request list with roles for reproduce_findings.py
  reproduce_findings.py + reproduce_output.txt
Inputs are the committed sample JSON files and tests/fixtures/http (recorded 2026-12-06).
"""
from __future__ import annotations

import csv
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote_plus, urlparse

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "http"
OUT = ROOT / "qa_package" / "generated" / "evidence"
SAMPLES = ["96-olde-field-rd-newton", "22-lake-ave-newton", "90-gore-st-cambridge"]

# role, layer label, label fields used by the engine
ROUTES = [
    (r"GeocodeServer/findAddressCandidates", "geocoder", "MassGIS address locator", []),
    (r"Property_Tax_Parcels/FeatureServer/0/query", "parcel_at_point", "MassGIS tax parcels", []),
    (r"Property_Tax_Parcels/FeatureServer/0\?", "parcel_layer_metadata", "MassGIS parcel layer metadata", []),
    (r"Zoning/MapServer/5/", "zoning", "Newton zoning (layer 5)", ["Zoning", "OBJECTID", "LastEdit"]),
    (r"Zoning/MapServer/2/", "overlay", "Newton village center overlay (layer 2)", ["Zone", "Name", "OBJECTID"]),
    (r"Zoning/MapServer/6/", "overlay", "Newton local historic districts (layer 6)", ["Name", "Type", "OBJECTID"]),
    (r"Zoning/MapServer/1/", "overlay", "Newton city floodplains (layer 1)", ["Name", "Type", "OBJECTID"]),
    (r"api/views/yc3q-q3hf", "zoning_metadata", "Cambridge zoning dataset metadata", []),
    (r"yc3q-q3hf\.geojson", "zoning", "Cambridge zoning districts", ["zone_type", "zcode", "pud_type"]),
    (r"bxi3-5pn3", "overlay", "Cambridge zoning overlay districts", ["name", "article", "ordnum"]),
    (r"s26k-kx4t", "overlay", "Cambridge historic districts", ["name"]),
    (r"njvn-npey", "overlay", "Cambridge neighborhood conservation districts", ["name"]),
    (r"9vpk-eve9", "overlay", "Cambridge landmarks and easements", ["historic_n", "property_t"]),
    (r"FEMA_National_Flood_Hazard_Layer", "overlay", "FEMA NFHL flood hazard zones",
     ["FLD_ZONE", "ZONE_SUBTY", "SFHA_TF", "DFIRM_ID", "VERSION_ID", "LABEL", "STUDY_TYP", "OBJECTID"]),
    (r"IWPA_Zone2", "overlay", "MassDEP Zone II wellhead protection", ["ZII_NUM", "SUPPLIER", "TOWN"]),
]
SOCRATA_META_KEEP = ["id", "name", "attribution", "attributionLink", "category", "createdAt", "rowsUpdatedAt",
                     "viewLastModified", "license", "licenseId"]
PERSONAL = re.compile(r'"(OWNER\d?|OWN_[A-Z]+|BLDG_VAL|LAND_VAL|TOTAL_VAL|OTHER_VAL|LS_PRICE|LS_DATE)"\s*:|'
                      r"[\w.+-]+@[\w-]+\.[\w.]+")

PARCEL_FIELDS = {
    "site_addr": (["SITE_ADDR", "FULL_STR", "ADDR_NUM"], "Trimmed SITE_ADDR; village code split from FULL_STR "
                  "(text after a double space).", "observed"),
    "parcel_id": (["PROP_ID", "MAP_PAR_ID"], "PROP_ID copied as-is.", "observed"),
    "loc_id": (["LOC_ID"], "Copied as-is.", "observed"),
    "use": (["USE_CODE", "USE_DESC"], "USE_CODE and USE_DESC concatenated.", "observed"),
    "units": (["UNITS"], "0 or blank reported as unknown; >1 with single-family code flagged as conflict.",
              "observed"),
    "year_built": (["YEAR_BUILT"], "Copied as-is.", "observed"),
    "res_area": (["RES_AREA"], "Copied as-is. Assessor living area, not regulatory GFA.", "observed"),
    "bld_area": (["BLD_AREA"], "Copied as-is. Assessor building area, not regulatory GFA.", "observed"),
    "style": (["STYLE"], "Copied as-is.", "observed"),
    "stories": (["STORIES"], "Copied as-is.", "observed"),
    "lot_size": (["LOT_SIZE", "LOT_UNITS"], "Acres shown to 4 dp; sq ft = acres x 43,560, rounded.", "calculated"),
    "assessor_zoning": (["ZONING"], "Copied as-is; informational only (official layer governs).", "observed"),
    "fy": (["FY"], "Copied as-is.", "observed"),
    "mapped_area": (["geometry (rings)", "Shape__Area (NOT used)"],
                    "Parcel polygon projected to a local equirectangular plane (kx = 111,320 x cos(lat0) m/deg, "
                    "ky = 110,574 m/deg); area m2 x 10.7639 = sq ft, rounded. Web Mercator Shape__Area is ignored.",
                    "calculated"),
}


def route(url):
    for rx, role, label, fields in ROUTES:
        if re.search(rx, url):
            return role, label, fields
    return "other", urlparse(url).netloc, []


def strip_geometry_attrs(doc):
    """Attributes of each feature, without geometry."""
    out = []
    for ft in doc.get("features", []) if isinstance(doc, dict) else []:
        out.append(ft.get("attributes") or ft.get("properties") or {})
    return out


def fmt(v):
    return "null" if v is None else str(v)


def md_table(rows, cols):
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(esc(r.get(c, "")) for c in cols) + " |" for r in rows]
    return "\n".join(lines)


def build_sample(stem):
    rep = json.loads((ROOT / "samples" / f"{stem}.json").read_text())
    rdir = OUT / "raw_responses" / stem
    if rdir.exists():
        shutil.rmtree(rdir)
    rdir.mkdir(parents=True)
    requests, docs = [], {}
    for n, e in enumerate(rep["ledger"], 1):
        role, label, fields = route(e["url"])
        doc = json.loads((FIX / f"{e['key']}.json").read_text())
        if role == "zoning_metadata":
            doc = {k: doc.get(k) for k in SOCRATA_META_KEEP}
            doc["_redaction"] = "reduced to the fields BuildCheck uses (dataset owner/contact metadata removed)"
        if role == "parcel_layer_metadata":
            doc = {k: doc.get(k) for k in ("name", "type", "serviceItemId", "editingInfo", "maxRecordCount",
                                            "copyrightText", "description")}
            doc["_redaction"] = "reduced to identification and currency fields"
        fname = f"{n:02d}_{role}_{e['key'][:8]}.json"
        text = json.dumps(doc, indent=1)
        hits = [m.group(0) for m in PERSONAL.finditer(text)]
        if hits:
            raise SystemExit(f"personal-data scan failed in {stem}/{fname}: {hits[:5]}")
        (rdir / fname).write_text(text)
        docs[n] = doc
        q = urlparse(e["url"])
        requests.append({"n": n, "role": role, "layer": label, "label_fields": fields, "file": fname,
                         "method": e["method"], "url": e["url"], "endpoint": f"{q.scheme}://{q.netloc}{q.path}",
                         "retrieved_at": e["retrieved_at"], "http_status": e["status"], "sha256": e["sha256"],
                         "features": len(doc.get("features", [])) if isinstance(doc, dict) and "features" in doc
                         else None})
    (rdir / "manifest.json").write_text(json.dumps({"sample": stem, "request": rep["request"],
                                                     "requests": requests}, indent=1))

    def req_for(url):
        if not url:
            return None
        for r in requests:
            if r["url"] == url or url.startswith(r["endpoint"]):
                return r
        return None

    parcel_req = next(r for r in requests if r["role"] == "parcel_at_point")
    parcel_recs = {a.get("PROP_ID"): a for a in strip_geometry_attrs(docs[parcel_req["n"]])}
    z = rep["zoning"] or {}
    rows = []
    for i, f in enumerate(rep["facts"], 1):
        key = f["key"].split(" [")[0]
        r = req_for(f["query_url"])
        raw, trans, cls = "", "", "observed"
        lim = f.get("note") or ""
        if key in PARCEL_FIELDS:
            fields, trans, cls = PARCEL_FIELDS[key]
            rec = parcel_recs.get(f.get("record_id")) or next(iter(parcel_recs.values()), {})
            raw = "; ".join(f"{k}={fmt(rec.get(k))}" for k in fields if k in rec)
            if key == "mapped_area":
                raw = f"polygon geometry ({parcel_req['file']}); Shape__Area={fmt(rec.get('Shape__Area'))} (Web Mercator, unused)"
        elif key == "zoning_district":
            cls = "calculated"
            trans = ("Parcel polygon intersected with every returned district polygon; share = intersection area / "
                     "parcel area in the local projection; same-code polygons merged; <1% shares listed as slivers.")
            raw = "; ".join(f"{h['code']}: share={h['share']} attrs={ {k: v for k, v in h['attributes'].items() if k not in ('GlobalID',)} }"
                            for h in z.get("base", []))
        elif key.startswith("overlay_"):
            name = key[len("overlay_"):]
            hits = z.get("overlays", {}).get(name, [])
            if hits:
                cls = "calculated"
                trans = "Parcel polygon intersected with returned overlay polygons; share as for zoning."
                raw = "; ".join(f"{h['code']}: share={h['share']} OBJECTID/record={h['record_id']}" for h in hits)
            else:
                cls = "observed (absence)"
                trans = "Service returned no intersecting features for the parcel polygon."
                raw = "features=[] (0 returned)"
        if f["status"] == "unknown":
            cls = "unknown"
        if f["status"] == "conflict":
            lim = (lim + "; " if lim else "") + "CONFLICT"
        rows.append({"#": i, "Reported finding": f"{f['label']}: {fmt(f['value'])}", "Source": f.get("source_id"),
                     "Source record ID": fmt(f.get("record_id")), "Request #": r["n"] if r else "",
                     "Raw response fields": raw, "Retrieved": f.get("retrieved_at"),
                     "Dataset currency": fmt(f.get("vintage")), "Transformation": trans, "Classification": cls,
                     "Limitations / conflicts": lim})
    cols = list(rows[0].keys())
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
    (OUT / f"{stem}_evidence.csv").write_text(buf.getvalue())

    req = rep["request"]
    res = rep["resolution"]
    md = [f"# Evidence ledger: {req['address']}, {req['municipality']}", "",
          f"Report ID `{rep['meta']['report_id']}` · engine {rep['meta']['engine_version']} · generated "
          f"{rep['meta']['generated_at']} by replaying responses recorded from the live sources (see retrieval "
          "times). Status: `" + rep["meta"]["status"] + "`.", "",
          "## Hypothetical project inputs (NOT property records)", "",
          "These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.", "",
          md_table([{"Input": "Project type", "Value": req["project_type"]},
                    {"Input": "Proposed ADU size", "Value": f"{req['proposed_gfa_sqft']} sq ft"},
                    {"Input": "Principal dwelling GFA", "Value": fmt(req["principal_gfa_sqft"]) +
                     (f" sq ft, provenance `{req['principal_gfa_provenance']}` (copied from assessor RES_AREA by BuildCheck)"
                      if req["principal_gfa_sqft"] else " (not supplied)")}], ["Input", "Value"]), "",
          "## 1. Parcel match", "",
          f"Result: **{res['status']}** ({res['reason']}). Address point used: x={res['point']['x']}, "
          f"y={res['point']['y']} (WGS84).", "",
          "Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and "
          "normalized street equal the input and whose City equals the municipality; query the parcel layer at "
          "that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; "
          "require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).", "",
          md_table([{"Candidate": c.get("match_addr"), "Score": c.get("score"), "Type": c.get("type"),
                     "City": c.get("city")} for c in res["candidates"]], ["Candidate", "Score", "Type", "City"]), "",
          md_table([{"PROP_ID": a.get("PROP_ID"), "LOC_ID": a.get("LOC_ID"), "TOWN_ID": a.get("TOWN_ID"),
                     "POLY_TYPE": a.get("POLY_TYPE"), "ADDR_NUM": a.get("ADDR_NUM"), "FULL_STR": a.get("FULL_STR"),
                     "SITE_ADDR": a.get("SITE_ADDR"), "FY": a.get("FY")} for a in parcel_recs.values()],
                   ["PROP_ID", "LOC_ID", "TOWN_ID", "POLY_TYPE", "ADDR_NUM", "FULL_STR", "SITE_ADDR", "FY"]), "",
          "## 2. Fact-level ledger", "",
          "Classification: *observed* = copied from a source field; *calculated* = deterministic computation on "
          "source data; *observed (absence)* = the layer returned no feature (not proof that no constraint "
          "applies); *unknown* = not available. No fact is inferred by a model.", "",
          md_table(rows, cols), "",
          "## 3. Zoning and overlay intersections", ""]
    for h in z.get("base", []):
        md.append(f"- Zoning `{h['code']}`: share {h['share']} (record {h['record_id']})")
    for name, hits in z.get("overlays", {}).items():
        md.append(f"- Overlay `{name}`: " + ("; ".join(f"`{h['code']}` share {h['share']} (record {h['record_id']})"
                                                   for h in hits) if hits else "no intersecting feature"))
    md += ["", f"Zoning vintage: {fmt(z.get('vintage'))}. {z.get('vintage_note') or ''}",
           f"Sliver threshold: shares below {z.get('sliver_threshold')} of parcel area are listed as slivers.", "",
           "Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).",
           "", "## 4. Floor area and size arithmetic", "",
           f"State screen (deterministic): `{json.dumps(rep['screening'])}`", ""]
    for p in rep["pathways"]:
        s = p["size"]
        md.append(f"- **{p['pathway_id']}** ({p['ruleset_status']}): type `{s['type']}`, max {s['max_sqft']} sq ft"
                  + (f", {s['max_pct_principal_gfa']}% of principal GFA" if s.get("max_pct_principal_gfa") else "")
                  + f"; computed limit {fmt(s['limit_sqft'])}; result `{s['result']}`; basis: {fmt(s['basis'])}"
                  + (f"; indicative limit {s['indicative_limit_sqft']} → `{s.get('indicative_result')}`"
                     if s.get("indicative_limit_sqft") is not None else "")
                  + f"; project type covered: {p['project_type_covered']}; determination `{p['determination']}`.")
    md += ["", "Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA "
           "provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an "
           "*indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed "
           "size directly.", "", "## 5. Issues raised and how each was derived", ""]
    derive = {"OVERLAY_": "calculated (spatial intersection)", "PRIOR_FY": "calculated (assessor FY vs current MA FY)",
              "DISTRICT_CLASSIFICATION": "policy flag (always raised until district classification is reviewed)",
              "RULESET_UNRECONCILED": "configuration flag (ruleset status)", "ZONING_VINTAGE": "observed (no edit date)",
              "ZONING_SLIVER": "calculated (share <1%)", "LOCAL_PATHWAY": "calculated (size vs pathway limit)",
              "GFA_FROM_ASSESSOR": "input provenance flag", "LOCAL_RULES_NOT_CONFIGURED": "configuration flag",
              "ABOVE_STATE": "calculated"}
    md.append(md_table([{"Severity": i["severity"], "Code": i["code"], "Text": i["text"],
                         "Derivation": next((v for k, v in derive.items() if i["code"].startswith(k)), "rule")}
                        for i in rep["issues"]], ["Severity", "Code", "Text", "Derivation"]))
    md += ["", "## 6. Requests made (exact queries)", "",
           "POST requests carry their form parameters URL-encoded in the URL shown. Raw responses are in "
           f"`raw_responses/{stem}/`.", ""]
    for r in requests:
        md.append(f"{r['n']}. **{r['layer']}** ({r['role']}) · {r['method']} · HTTP {r['http_status']} · "
                  f"retrieved {r['retrieved_at']} · features {fmt(r['features'])} · sha256 `{r['sha256'][:16]}…` · "
                  f"file `{r['file']}`  \n   `{unquote_plus(r['url'])[:900]}`" + ("…" if len(r['url']) > 900 else ""))
    (OUT / f"{stem}_evidence.md").write_text("\n".join(md) + "\n")
    print("built", stem, len(rows), "facts,", len(requests), "requests")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for s in SAMPLES:
        build_sample(s)
    shutil.copy(ROOT / "qa_package" / "docs" / "reproduce_findings.py", OUT / "reproduce_findings.py")
    env_path = sys.argv[1] if len(sys.argv) > 1 else None
    env = {"PYTHONPATH": env_path} if env_path else None
    import os
    p = subprocess.run([sys.executable, str(OUT / "reproduce_findings.py")], capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    (OUT / "reproduce_output.txt").write_text(p.stdout + p.stderr)
    print(p.stdout[-3000:], p.stderr[-2000:])


if __name__ == "__main__":
    main()
