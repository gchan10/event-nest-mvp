# Evidence ledger: 96 Olde Field Rd, Newton

Report ID `7e0fbfe3b2c9` · engine 0.2.0 · generated 2026-12-06T00:05:39+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

## Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | detached |
| Proposed ADU size | 750 sq ft |
| Principal dwelling GFA | null (not supplied) |

## 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.191213, y=42.315637 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 96 OLDE FIELD ROAD, NEWTON, MA, 02459 | 100 | PointAddress | NEWTON |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 81051 0073 | F_739695_2940195 | 207 | FEE | 96 | OLDE FIELD RD | 96 OLDE FIELD RD | 2026 |

## 2. Fact-level ledger

Classification: *observed* = copied from a source field; *calculated* = deterministic computation on source data; *observed (absence)* = the layer returned no feature (not proof that no constraint applies); *unknown* = not available. No fact is inferred by a model.

| # | Reported finding | Source | Source record ID | Request # | Raw response fields | Retrieved | Dataset currency | Transformation | Classification | Limitations / conflicts |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Assessor site address: 96 OLDE FIELD RD | ma_parcels | 81051 0073 | 2 | SITE_ADDR=96 OLDE FIELD RD; FULL_STR=OLDE FIELD RD; ADDR_NUM=96 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Trimmed SITE_ADDR; village code split from FULL_STR (text after a double space). | observed |  |
| 2 | Assessor parcel ID: 81051 0073 | ma_parcels | 81051 0073 | 2 | PROP_ID=81051 0073; MAP_PAR_ID=81051 0073 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | PROP_ID copied as-is. | observed |  |
| 3 | MassGIS parcel LOC_ID: F_739695_2940195 | ma_parcels | 81051 0073 | 2 | LOC_ID=F_739695_2940195 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 4 | Assessor use code: 1010 Single Family Residential | ma_parcels | 81051 0073 | 2 | USE_CODE=1010; USE_DESC=Single Family Residential | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | USE_CODE and USE_DESC concatenated. | observed |  |
| 5 | Dwelling units (assessor): null | ma_parcels | 81051 0073 | 2 | UNITS=0 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | 0 or blank reported as unknown; >1 with single-family code flagged as conflict. | unknown | units not recorded (0 or blank in assessor data) |
| 6 | Year built (assessor): 1945 | ma_parcels | 81051 0073 | 2 | YEAR_BUILT=1945 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 7 | Residential living area, sq ft (assessor RES_AREA): 1912 | ma_parcels | 81051 0073 | 2 | RES_AREA=1912 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. Assessor living area, not regulatory GFA. | observed | assessor living area; NOT regulatory gross floor area |
| 8 | Building area, sq ft (assessor BLD_AREA): 4310 | ma_parcels | 81051 0073 | 2 | BLD_AREA=4310 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. Assessor building area, not regulatory GFA. | observed | assessor gross building area; definition differs from 760 CMR 71.00 GFA |
| 9 | Building style (assessor): Ranch | ma_parcels | 81051 0073 | 2 | STYLE=Ranch | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 10 | Stories (assessor): 1 | ma_parcels | 81051 0073 | 2 | STORIES=1 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 11 | Lot size (assessor): 0.2883 acres (= 12,558 sq ft) | ma_parcels | 81051 0073 | 2 | LOT_SIZE=0.2883; LOT_UNITS=Acres | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Acres shown to 4 dp; sq ft = acres x 43,560, rounded. | calculated | assessor figure; not a survey |
| 12 | Zoning attribute in assessor record: SR3 | ma_parcels | 81051 0073 | 2 | ZONING=SR3 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is; informational only (official layer governs). | observed | assessor attribute, informational only; official zoning layer governs |
| 13 | Assessor fiscal year: 2026 | ma_parcels | 81051 0073 | 2 | FY=2026 | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 14 | Mapped parcel area, sq ft (GIS, approximate): 12542 | ma_parcels | F_739695_2940195 | 2 | polygon geometry (02_parcel_at_point_06f5f4ac.json); Shape__Area=2145.265625 (Web Mercator, unused) | 2026-12-06T00:03:53+00:00 | service edited 2026-11-27; assessor FY2026 | Parcel polygon projected to a local equirectangular plane (kx = 111,320 x cos(lat0) m/deg, ky = 110,574 m/deg); area m2 x 10.7639 = sq ft, rounded. Web Mercator Shape__Area is ignored. | calculated | computed from MassGIS parcel polygon; parcel maps are not survey-grade |
| 15 | Official zoning district(s): SR3 (100% of parcel), SR2 (boundary contact only, ~0% of parcel) | newton_zoning | 3380,3589 | 4 | SR3: share=1.0 attrs={'OBJECTID': 3380, 'Zoning': 'SR3', 'POLY_TYPE': 'FEE', 'LastEdit': None}; SR2: share=0.0 attrs={'OBJECTID': 3589, 'Zoning': 'SR2', 'POLY_TYPE': 'FEE', 'LastEdit': None} | 2026-12-06T00:05:39+00:00 | unknown | Parcel polygon intersected with every returned district polygon; share = intersection area / parcel area in the local projection; same-code polygons merged; <1% shares listed as slivers. | calculated | Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map. |
| 16 | Village Center Overlay District: none intersecting in published layer | newton_zoning | null | 5 | features=[] (0 returned) | 2026-12-06T00:05:39+00:00 | unknown | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 17 | Local Historic District (exterior changes may need historic commission review): none intersecting in published layer | newton_zoning | null | 6 | features=[] (0 returned) | 2026-12-06T00:05:39+00:00 | unknown | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 18 | City floodplain/stream buffer (floodplain ordinance may apply): none intersecting in published layer | newton_zoning | null | 7 | features=[] (0 returned) | 2026-12-06T00:05:39+00:00 | unknown | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 19 | FEMA flood hazard zone (National Flood Hazard Layer): AE (Special Flood Hazard Area) (89% of parcel), AE FLOODWAY (Special Flood Hazard Area) (11% of parcel) | ma_nfhl | 16596,16594 | 8 | AE (Special Flood Hazard Area): share=0.8872 OBJECTID/record=16596; AE FLOODWAY (Special Flood Hazard Area): share=0.1128 OBJECTID/record=16594 | 2026-12-06T00:05:39+00:00 | null | Parcel polygon intersected with returned overlay polygons; share as for zoning. | calculated |  |
| 20 | MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply): none intersecting in published layer | ma_zone2 | null | 9 | features=[] (0 returned) | 2026-12-06T00:05:39+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |

## 3. Zoning and overlay intersections

- Zoning `SR3`: share 1.0 (record 3380)
- Zoning `SR2`: share 0.0 (record 3589)
- Overlay `village_center_overlay`: no intersecting feature
- Overlay `local_historic_districts`: no intersecting feature
- Overlay `city_floodplains`: no intersecting feature
- Overlay `fema_flood_zones`: `AE (Special Flood Hazard Area)` share 0.8872 (record 16596); `AE FLOODWAY (Special Flood Hazard Area)` share 0.1128 (record 16594)
- Overlay `zone2_wellhead`: no intersecting feature

Zoning vintage: null. Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map.
Sliver threshold: shares below 0.01 of parcel area are listed as slivers.

Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).

## 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": null, "basis": "missing_principal_gfa"}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA not supplied; project type covered: True; determination `not_determined`.
- **NEWTON-STANDARD** (source_supported_unreconciled): type `lesser_of`, max 1000 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA not supplied; project type covered: True; determination `not_determined`.
- **NEWTON-CONDITIONAL-1200** (source_supported_unreconciled): type `absolute`, max 1200 sq ft; computed limit 1200; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.
- **NEWTON-SP-1500** (source_supported_unreconciled): type `absolute`, max 1500 sq ft; computed limit 1500; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

## 5. Issues raised and how each was derived

| Severity | Code | Text | Derivation |
|---|---|---|---|
| high | OVERLAY_FEMA_FLOOD_ZONES | Parcel intersects FEMA flood hazard zone (National Flood Hazard Layer): AE (Special Flood Hazard Area) (89% of parcel), AE FLOODWAY (Special Flood Hazard Area) (11% of parcel). | calculated (spatial intersection) |
| high | DISTRICT_CLASSIFICATION_UNREVIEWED | Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. | policy flag (always raised until district classification is reviewed) |
| warning | ZONING_VINTAGE_UNKNOWN | Zoning layer publishes no edit date; confirm district against the adopted zoning map. | observed (no edit date) |
| warning | RULESET_UNRECONCILED_MA-STATE-ADU | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| warning | RULESET_UNRECONCILED_NEWTON-ADU | NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| info | PRIOR_FY_ASSESSOR | Assessor data is FY2026 (current is FY2027); recent changes may be missing. | calculated (assessor FY vs current MA FY) |
| info | ZONING_SLIVER | Minor overlap(s) under 1% of parcel area with SR2; likely a mapping artefact, reviewer to confirm. | calculated (share <1%) |
| info | LOCAL_PATHWAY_SIZE_NEWTON-CONDITIONAL-1200 | Proposed size is within the 1,200 sq ft size limit of 'Newton conditional pathway (certain internal and detached ADUs)' (Conditional pathway (qualifying conditions not yet encoded)). Size is one of several conditions; others are unverified or not encoded. | calculated (size vs pathway limit) |
| info | LOCAL_PATHWAY_SIZE_NEWTON-SP-1500 | Proposed size is within the 1,500 sq ft size limit of 'Newton special permit pathway (detached ADUs)' (Special permit (discretionary)). Size is one of several conditions; others are unverified or not encoded. | calculated (size vs pathway limit) |

## 6. Requests made (exact queries)

POST requests carry their form parameters URL-encoded in the URL shown. Raw responses are in `raw_responses/96-olde-field-rd-newton/`.

1. **MassGIS address locator** (geocoder) · GET · HTTP 200 · retrieved 2026-12-06T00:03:52+00:00 · features null · sha256 `b48d6b24abaf9303…` · file `01_geocoder_561fc7c7.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates?Address=96 OLDE FIELD RD&City=Newton&Region=MA&outSR=4326&outFields=Match_addr,Addr_type,Score,City,Postal,AddNum,StPreDir,StName,StType,StDir,SubAddr&maxLocations=10&f=json`
2. **MassGIS tax parcels** (parcel_at_point) · GET · HTTP 200 · retrieved 2026-12-06T00:03:53+00:00 · features 1 · sha256 `30e89ff8a314c47d…` · file `02_parcel_at_point_06f5f4ac.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query?geometry=-71.191213,42.315637&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,MAP_PAR_ID,LOC_ID,PROP_ID,POLY_TYPE,TOWN_ID,SITE_ADDR,ADDR_NUM,FULL_STR,LOCATION,CITY,ZIP,USE_CODE,USE_DESC,ZONING,YEAR_BUILT,BLD_AREA,RES_AREA,UNITS,NUM_ROOMS,STYLE,STORIES,LOT_SIZE,LOT_UNITS,FY,LAST_EDIT,Shape__Area&returnGeometry=true&outSR=4326&f=json`
3. **MassGIS parcel layer metadata** (parcel_layer_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `dc3d6262222bce03…` · file `03_parcel_layer_metadata_2f1144ad.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0?f=json`
4. **Newton zoning (layer 5)** (zoning) · POST · HTTP 200 · retrieved 2026-12-06T00:03:53+00:00 · features 2 · sha256 `bc6c0d4c2208216a…` · file `04_zoning_34d6afbc.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/5/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.1913347866836, 42.3157365102305], [-71.1913339779979, 42.315739`…
5. **Newton village center overlay (layer 2)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:53+00:00 · features 0 · sha256 `3cbf770661d36cdf…` · file `05_overlay_52b2dbd8.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/2/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.1913347866836, 42.3157365102305], [-71.1913339779979, 42.315739`…
6. **Newton local historic districts (layer 6)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:54+00:00 · features 0 · sha256 `046d95bc67cd0f50…` · file `06_overlay_1abf1aec.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/6/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.1913347866836, 42.3157365102305], [-71.1913339779979, 42.315739`…
7. **Newton city floodplains (layer 1)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:54+00:00 · features 0 · sha256 `6d57617e6ae40932…` · file `07_overlay_04a893d6.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/1/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.1913347866836, 42.3157365102305], [-71.1913339779979, 42.315739`…
8. **FEMA NFHL flood hazard zones** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:54+00:00 · features 2 · sha256 `e1ff93e1d814f027…` · file `08_overlay_4d9203be.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.191334786683`…
9. **MassDEP Zone II wellhead protection** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:54+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `09_overlay_a862f748.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query?geometry={"rings": [[[-71.1909099294185, 42.315787683522], [-71.1909407822304, 42.3157128954297], [-71.1910296389032, 42.31549704602], [-71.1910348950541, 42.3154843678195], [-71.1910526606332, 42.3154412672345], [-71.1910551550515, 42.3154352212699], [-71.1910747975379, 42.3154400240165], [-71.1912316042779, 42.3154766371842], [-71.1914161395715, 42.3155198661212], [-71.1914117657315, 42.3155309792978], [-71.1913556444765, 42.3156734485078], [-71.1913534129975, 42.3156793097244], [-71.191350878009, 42.3156859677853], [-71.1913464097711, 42.3156985238752], [-71.1913445691323, 42.3157040872439], [-71.1913422372489, 42.3157111347766], [-71.1913388128087, 42.3157223288253], [-71.1913372025052, 42.3157279216218], [-71.1913362223439, 42.3157314076246], [-71.1913347866836, 42.3157365102305], `…
