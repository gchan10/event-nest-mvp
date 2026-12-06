# Evidence ledger: 90 Gore St, Cambridge

Report ID `7c3b9d8e4f5a` · engine 0.2.0 · generated 2026-12-06T00:05:40+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

## Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | attached |
| Proposed ADU size | 900 sq ft |
| Principal dwelling GFA | 2954 sq ft, provenance `assessor_record` (copied from assessor RES_AREA by BuildCheck) |

## 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.081881, y=42.371842 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 90 GORE STREET, CAMBRIDGE, MA, 02141 | 100 | PointAddress | CAMBRIDGE |
| 90 GORE STREET, #1, CAMBRIDGE, MA, 02141 | 100 | Subaddress | CAMBRIDGE |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 23-31 | F_769147_2960788 | 49 | FEE | 90 | GORE ST | 90 GORE ST | 2027 |

## 2. Fact-level ledger

Classification: *observed* = copied from a source field; *calculated* = deterministic computation on source data; *observed (absence)* = the layer returned no feature (not proof that no constraint applies); *unknown* = not available. No fact is inferred by a model.

| # | Reported finding | Source | Source record ID | Request # | Raw response fields | Retrieved | Dataset currency | Transformation | Classification | Limitations / conflicts |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Assessor site address: 90 GORE ST | ma_parcels | 23-31 | 2 | SITE_ADDR=90 GORE ST; FULL_STR=GORE ST; ADDR_NUM=90 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Trimmed SITE_ADDR; village code split from FULL_STR (text after a double space). | observed |  |
| 2 | Assessor parcel ID: 23-31 | ma_parcels | 23-31 | 2 | PROP_ID=23-31; MAP_PAR_ID=23-31 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | PROP_ID copied as-is. | observed |  |
| 3 | MassGIS parcel LOC_ID: F_769147_2960788 | ma_parcels | 23-31 | 2 | LOC_ID=F_769147_2960788 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 4 | Assessor use code: 101 Single Family Residential | ma_parcels | 23-31 | 2 | USE_CODE=101; USE_DESC=Single Family Residential | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | USE_CODE and USE_DESC concatenated. | observed |  |
| 5 | Dwelling units (assessor): 1 | ma_parcels | 23-31 | 2 | UNITS=1 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | 0 or blank reported as unknown; >1 with single-family code flagged as conflict. | observed |  |
| 6 | Year built (assessor): 1840 | ma_parcels | 23-31 | 2 | YEAR_BUILT=1840 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 7 | Residential living area, sq ft (assessor RES_AREA): 1981 | ma_parcels | 23-31 | 2 | RES_AREA=1981 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. Assessor living area, not regulatory GFA. | observed | assessor living area; NOT regulatory gross floor area |
| 8 | Building area, sq ft (assessor BLD_AREA): 2954 | ma_parcels | 23-31 | 2 | BLD_AREA=2954 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. Assessor building area, not regulatory GFA. | observed | assessor gross building area; definition differs from 760 CMR 71.00 GFA |
| 9 | Building style (assessor): ROW-END | ma_parcels | 23-31 | 2 | STYLE=ROW-END | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 10 | Stories (assessor): 2.5 | ma_parcels | 23-31 | 2 | STORIES=2.5 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 11 | Lot size (assessor): 0.0600 acres (= 2,614 sq ft) | ma_parcels | 23-31 | 2 | LOT_SIZE=0.06; LOT_UNITS=Acres | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Acres shown to 4 dp; sq ft = acres x 43,560, rounded. | calculated | assessor figure; not a survey |
| 12 | Zoning attribute in assessor record: C-1 | ma_parcels | 23-31 | 2 | ZONING=C-1 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is; informational only (official layer governs). | observed | assessor attribute, informational only; official zoning layer governs |
| 13 | Assessor fiscal year: 2027 | ma_parcels | 23-31 | 2 | FY=2027 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 14 | Mapped parcel area, sq ft (GIS, approximate): 2557 | ma_parcels | F_769147_2960788 | 2 | polygon geometry (02_parcel_at_point_f24aaf96.json); Shape__Area=438.15234375 (Web Mercator, unused) | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Parcel polygon projected to a local equirectangular plane (kx = 111,320 x cos(lat0) m/deg, ky = 110,574 m/deg); area m2 x 10.7639 = sq ft, rounded. Web Mercator Shape__Area is ignored. | calculated | computed from MassGIS parcel polygon; parcel maps are not survey-grade |
| 15 | Official zoning district(s): C-1 (100% of parcel) | cambridge_zoning | 35 | 5 | C-1: share=1.0 attrs={'zone_type': 'C-1', 'zcode': '35', 'pud_type': None} | 2026-12-06T00:05:40+00:00 | 2026-12-02 | Parcel polygon intersected with every returned district polygon; share = intersection area / parcel area in the local projection; same-code polygons merged; <1% shares listed as slivers. | calculated | Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. Cambridge GIS metadata reports a modification date of 2026-10-05. |
| 16 | Cambridge zoning overlay district: none intersecting in published layer | cambridge_overlays | null | 6 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 17 | Cambridge Historic District (historical commission review may apply): none intersecting in published layer | cambridge_historic | null | 7 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 18 | Cambridge Neighborhood Conservation District (commission review may apply): none intersecting in published layer | cambridge_ncd | null | 8 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 19 | Cambridge historical landmark or preservation easement: none intersecting in published layer | cambridge_landmarks | null | 9 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 20 | FEMA flood hazard zone (National Flood Hazard Layer): none intersecting in published layer | ma_nfhl | null | 10 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 21 | MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply): none intersecting in published layer | ma_zone2 | null | 11 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |

## 3. Zoning and overlay intersections

- Zoning `C-1`: share 1.0 (record 35)
- Overlay `cambridge_zoning_overlays`: no intersecting feature
- Overlay `local_historic_districts`: no intersecting feature
- Overlay `neighborhood_conservation_districts`: no intersecting feature
- Overlay `historic_landmarks`: no intersecting feature
- Overlay `fema_flood_zones`: no intersecting feature
- Overlay `zone2_wellhead`: no intersecting feature

Zoning vintage: 2026-12-02. Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. Cambridge GIS metadata reports a modification date of 2026-10-05.
Sliver threshold: shares below 0.01 of parcel area are listed as slivers.

Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).

## 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": "assessor_record", "basis": "assessor_area_not_regulatory", "indicative_result": "within_state_size_threshold", "indicative_threshold_sqft": 900}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 900 → `within`; project type covered: True; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

## 5. Issues raised and how each was derived

| Severity | Code | Text | Derivation |
|---|---|---|---|
| high | LOCAL_RULES_NOT_CONFIGURED | Local ADU rules for Cambridge are not configured in BuildCheck; only state provisions are summarised. Local rules may be more permissive. | configuration flag |
| high | DISTRICT_CLASSIFICATION_UNREVIEWED | Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. | policy flag (always raised until district classification is reviewed) |
| warning | RULESET_UNRECONCILED_MA-STATE-ADU | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| warning | RULESET_UNRECONCILED_CAMBRIDGE-ADU | CAMBRIDGE-ADU v2026-12-05.1 is 'not_configured': no rule pathways are configured yet. Reviewer must verify. | configuration flag (ruleset status) |
| warning | GFA_FROM_ASSESSOR | Principal GFA came from an assessor record, which is not regulatory gross floor area. Indicative only: within state size threshold (indicative threshold 900 sq ft). | input provenance flag |

## 6. Requests made (exact queries)

POST requests carry their form parameters URL-encoded in the URL shown. Raw responses are in `raw_responses/90-gore-st-cambridge/`.

1. **MassGIS address locator** (geocoder) · GET · HTTP 200 · retrieved 2026-12-06T00:04:06+00:00 · features null · sha256 `8b9397c0b5432000…` · file `01_geocoder_9c2f98e4.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates?Address=90 GORE ST&City=Cambridge&Region=MA&outSR=4326&outFields=Match_addr,Addr_type,Score,City,Postal,AddNum,StPreDir,StName,StType,StDir,SubAddr&maxLocations=10&f=json`
2. **MassGIS tax parcels** (parcel_at_point) · GET · HTTP 200 · retrieved 2026-12-06T00:04:06+00:00 · features 1 · sha256 `a6520e6147ecfad3…` · file `02_parcel_at_point_f24aaf96.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query?geometry=-71.081881,42.371842&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,MAP_PAR_ID,LOC_ID,PROP_ID,POLY_TYPE,TOWN_ID,SITE_ADDR,ADDR_NUM,FULL_STR,LOCATION,CITY,ZIP,USE_CODE,USE_DESC,ZONING,YEAR_BUILT,BLD_AREA,RES_AREA,UNITS,NUM_ROOMS,STYLE,STORIES,LOT_SIZE,LOT_UNITS,FY,LAST_EDIT,Shape__Area&returnGeometry=true&outSR=4326&f=json`
3. **MassGIS parcel layer metadata** (parcel_layer_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `dc3d6262222bce03…` · file `03_parcel_layer_metadata_2f1144ad.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0?f=json`
4. **Cambridge zoning dataset metadata** (zoning_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `b3e6090c04528cb9…` · file `04_zoning_metadata_845a56a5.json`  
   `https://data.cambridgema.gov/api/views/yc3q-q3hf.json`
5. **Cambridge zoning districts** (zoning) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 1 · sha256 `17bcdc8b9d034237…` · file `05_zoning_229d1d8a.json`  
   `https://data.cambridgema.gov/resource/yc3q-q3hf.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
6. **Cambridge zoning overlay districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `06_overlay_7acbe3da.json`  
   `https://data.cambridgema.gov/resource/bxi3-5pn3.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
7. **Cambridge historic districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `07_overlay_90a494a5.json`  
   `https://data.cambridgema.gov/resource/s26k-kx4t.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
8. **Cambridge neighborhood conservation districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `08_overlay_82df58e2.json`  
   `https://data.cambridgema.gov/resource/njvn-npey.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
9. **Cambridge landmarks and easements** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `09_overlay_c47bf9d6.json`  
   `https://data.cambridgema.gov/resource/9vpk-eve9.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
10. **FEMA NFHL flood hazard zones** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `10_overlay_105a010a.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query?geometry={"rings": [[[-71.0818181504989, 42.3719297008323], [-71.0818830559418, 42.3716617305142], [-71.0819549364367, 42.371670882098], [-71.0819768630343, 42.371673733765], [-71.0819131005959, 42.3719424213154], [-71.0818181504989, 42.3719297008323]]], "spatialReference": {"wkid": 4326}}&geometryType=esriGeometryPolygon&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=true&outSR=4326&f=json`
11. **MassDEP Zone II wellhead protection** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:04:11+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `11_overlay_b8f94f2d.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query?geometry={"rings": [[[-71.0818181504989, 42.3719297008323], [-71.0818830559418, 42.3716617305142], [-71.0819549364367, 42.371670882098], [-71.0819768630343, 42.371673733765], [-71.0819131005959, 42.3719424213154], [-71.0818181504989, 42.3719297008323]]], "spatialReference": {"wkid": 4326}}&geometryType=esriGeometryPolygon&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=true&outSR=4326&f=json`
