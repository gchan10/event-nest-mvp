# Evidence ledger: 22 Lake Ave, Newton

Report ID `72f000ad4551` · engine 0.2.0 · generated 2026-12-06T00:05:38+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

## Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | internal |
| Proposed ADU size | 600 sq ft |
| Principal dwelling GFA | 2364 sq ft, provenance `assessor_record` (copied from assessor RES_AREA by BuildCheck) |

## 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.246028, y=42.341751 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 22 LAKE AVENUE, NEWTON, MA, 02466 | 100 | PointAddress | NEWTON |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 43034 0003 | F_724821_2949676 | 207 | FEE | 22 | LAKE AVE  AUB | 22 LAKE AVE  AUB | 2026 |

## 2. Fact-level ledger

Classification: *observed* = copied from a source field; *calculated* = deterministic computation on source data; *observed (absence)* = the layer returned no feature (not proof that no constraint applies); *unknown* = not available. No fact is inferred by a model.

| # | Reported finding | Source | Source record ID | Request # | Raw response fields | Retrieved | Dataset currency | Transformation | Classification | Limitations / conflicts |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Assessor site address: 22 LAKE AVE  AUB | ma_parcels | 43034 0003 | 2 | SITE_ADDR=22 LAKE AVE  AUB; FULL_STR=LAKE AVE  AUB; ADDR_NUM=22 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Trimmed SITE_ADDR; village code split from FULL_STR (text after a double space). | observed | assessor village code AUB |
| 2 | Assessor parcel ID: 43034 0003 | ma_parcels | 43034 0003 | 2 | PROP_ID=43034 0003; MAP_PAR_ID=43034 0003 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | PROP_ID copied as-is. | observed |  |
| 3 | MassGIS parcel LOC_ID: F_724821_2949676 | ma_parcels | 43034 0003 | 2 | LOC_ID=F_724821_2949676 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 4 | Assessor use code: 1010 Single Family Residential | ma_parcels | 43034 0003 | 2 | USE_CODE=1010; USE_DESC=Single Family Residential | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | USE_CODE and USE_DESC concatenated. | observed |  |
| 5 | Dwelling units (assessor): null | ma_parcels | 43034 0003 | 2 | UNITS=0 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | 0 or blank reported as unknown; >1 with single-family code flagged as conflict. | unknown | units not recorded (0 or blank in assessor data) |
| 6 | Year built (assessor): 1929 | ma_parcels | 43034 0003 | 2 | YEAR_BUILT=1929 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 7 | Residential living area, sq ft (assessor RES_AREA): 2364 | ma_parcels | 43034 0003 | 2 | RES_AREA=2364 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. Assessor living area, not regulatory GFA. | observed | assessor living area; NOT regulatory gross floor area |
| 8 | Building area, sq ft (assessor BLD_AREA): 3647 | ma_parcels | 43034 0003 | 2 | BLD_AREA=3647 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. Assessor building area, not regulatory GFA. | observed | assessor gross building area; definition differs from 760 CMR 71.00 GFA |
| 9 | Building style (assessor): Colonial | ma_parcels | 43034 0003 | 2 | STYLE=Colonial | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 10 | Stories (assessor): 2.75 | ma_parcels | 43034 0003 | 2 | STORIES=2.75 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 11 | Lot size (assessor): 0.2548 acres (= 11,099 sq ft) | ma_parcels | 43034 0003 | 2 | LOT_SIZE=0.2548; LOT_UNITS=Acres | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Acres shown to 4 dp; sq ft = acres x 43,560, rounded. | calculated | assessor figure; not a survey |
| 12 | Zoning attribute in assessor record: SR1 | ma_parcels | 43034 0003 | 2 | ZONING=SR1 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is; informational only (official layer governs). | observed | assessor attribute, informational only; official zoning layer governs |
| 13 | Assessor fiscal year: 2026 | ma_parcels | 43034 0003 | 2 | FY=2026 | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Copied as-is. | observed |  |
| 14 | Mapped parcel area, sq ft (GIS, approximate): 12029 | ma_parcels | F_724821_2949676 | 2 | polygon geometry (02_parcel_at_point_0e3b070c.json); Shape__Area=2059.3203125 (Web Mercator, unused) | 2026-12-06T00:03:55+00:00 | service edited 2026-11-27; assessor FY2026 | Parcel polygon projected to a local equirectangular plane (kx = 111,320 x cos(lat0) m/deg, ky = 110,574 m/deg); area m2 x 10.7639 = sq ft, rounded. Web Mercator Shape__Area is ignored. | calculated | computed from MassGIS parcel polygon; parcel maps are not survey-grade |
| 15 | Official zoning district(s): SR1 (100% of parcel) | newton_zoning | 4012 | 4 | SR1: share=1.0 attrs={'OBJECTID': 4012, 'Zoning': 'SR1', 'POLY_TYPE': 'FEE', 'LastEdit': None} | 2026-12-06T00:05:38+00:00 | unknown | Parcel polygon intersected with every returned district polygon; share = intersection area / parcel area in the local projection; same-code polygons merged; <1% shares listed as slivers. | calculated | Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map. |
| 16 | Village Center Overlay District: none intersecting in published layer | newton_zoning | null | 5 | features=[] (0 returned) | 2026-12-06T00:05:38+00:00 | unknown | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 17 | Local Historic District (exterior changes may need historic commission review): Auburndale (100% of parcel) | newton_zoning | 1 | 6 | Auburndale: share=1.0 OBJECTID/record=1 | 2026-12-06T00:05:38+00:00 | unknown | Parcel polygon intersected with returned overlay polygons; share as for zoning. | calculated |  |
| 18 | City floodplain/stream buffer (floodplain ordinance may apply): none intersecting in published layer | newton_zoning | null | 7 | features=[] (0 returned) | 2026-12-06T00:05:38+00:00 | unknown | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 19 | FEMA flood hazard zone (National Flood Hazard Layer): none intersecting in published layer | ma_nfhl | null | 8 | features=[] (0 returned) | 2026-12-06T00:05:38+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 20 | MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply): none intersecting in published layer | ma_zone2 | null | 9 | features=[] (0 returned) | 2026-12-06T00:05:38+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |

## 3. Zoning and overlay intersections

- Zoning `SR1`: share 1.0 (record 4012)
- Overlay `village_center_overlay`: no intersecting feature
- Overlay `local_historic_districts`: `Auburndale` share 1.0 (record 1)
- Overlay `city_floodplains`: no intersecting feature
- Overlay `fema_flood_zones`: no intersecting feature
- Overlay `zone2_wellhead`: no intersecting feature

Zoning vintage: null. Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map.
Sliver threshold: shares below 0.01 of parcel area are listed as slivers.

Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).

## 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": "assessor_record", "basis": "assessor_area_not_regulatory", "indicative_result": "within_state_size_threshold", "indicative_threshold_sqft": 900}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 900 → `within`; project type covered: True; determination `not_determined`.
- **NEWTON-STANDARD** (source_supported_unreconciled): type `lesser_of`, max 1000 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 1000 → `within`; project type covered: True; determination `not_determined`.
- **NEWTON-CONDITIONAL-1200** (source_supported_unreconciled): type `absolute`, max 1200 sq ft; computed limit 1200; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.
- **NEWTON-SP-1500** (source_supported_unreconciled): type `absolute`, max 1500 sq ft; computed limit 1500; result `within`; basis: absolute cap; project type covered: False; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

## 5. Issues raised and how each was derived

| Severity | Code | Text | Derivation |
|---|---|---|---|
| high | OVERLAY_LOCAL_HISTORIC_DISTRICTS | Parcel intersects Local Historic District (exterior changes may need historic commission review): Auburndale (100% of parcel). | calculated (spatial intersection) |
| high | DISTRICT_CLASSIFICATION_UNREVIEWED | Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. | policy flag (always raised until district classification is reviewed) |
| warning | ZONING_VINTAGE_UNKNOWN | Zoning layer publishes no edit date; confirm district against the adopted zoning map. | observed (no edit date) |
| warning | RULESET_UNRECONCILED_MA-STATE-ADU | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| warning | RULESET_UNRECONCILED_NEWTON-ADU | NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| warning | GFA_FROM_ASSESSOR | Principal GFA came from an assessor record, which is not regulatory gross floor area. Indicative only: within state size threshold (indicative threshold 900 sq ft). | input provenance flag |
| info | PRIOR_FY_ASSESSOR | Assessor data is FY2026 (current is FY2027); recent changes may be missing. | calculated (assessor FY vs current MA FY) |
| info | LOCAL_PATHWAY_SIZE_NEWTON-CONDITIONAL-1200 | Proposed size is within the 1,200 sq ft size limit of 'Newton conditional pathway (certain internal and detached ADUs)' (Conditional pathway (qualifying conditions not yet encoded)). Size is one of several conditions; others are unverified or not encoded. | calculated (size vs pathway limit) |

## 6. Requests made (exact queries)

POST requests carry their form parameters URL-encoded in the URL shown. Raw responses are in `raw_responses/22-lake-ave-newton/`.

1. **MassGIS address locator** (geocoder) · GET · HTTP 200 · retrieved 2026-12-06T00:03:55+00:00 · features null · sha256 `d7845bbdce9d6dba…` · file `01_geocoder_1065113a.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates?Address=22 LAKE AVE&City=Newton&Region=MA&outSR=4326&outFields=Match_addr,Addr_type,Score,City,Postal,AddNum,StPreDir,StName,StType,StDir,SubAddr&maxLocations=10&f=json`
2. **MassGIS tax parcels** (parcel_at_point) · GET · HTTP 200 · retrieved 2026-12-06T00:03:55+00:00 · features 1 · sha256 `e8c4104a48b7172b…` · file `02_parcel_at_point_0e3b070c.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query?geometry=-71.246028,42.341751&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,MAP_PAR_ID,LOC_ID,PROP_ID,POLY_TYPE,TOWN_ID,SITE_ADDR,ADDR_NUM,FULL_STR,LOCATION,CITY,ZIP,USE_CODE,USE_DESC,ZONING,YEAR_BUILT,BLD_AREA,RES_AREA,UNITS,NUM_ROOMS,STYLE,STORIES,LOT_SIZE,LOT_UNITS,FY,LAST_EDIT,Shape__Area&returnGeometry=true&outSR=4326&f=json`
3. **MassGIS parcel layer metadata** (parcel_layer_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `dc3d6262222bce03…` · file `03_parcel_layer_metadata_2f1144ad.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0?f=json`
4. **Newton zoning (layer 5)** (zoning) · POST · HTTP 200 · retrieved 2026-12-06T00:03:56+00:00 · features 1 · sha256 `088299e3a79e2f80…` · file `04_zoning_3d78834d.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/5/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.2462833006844, 42.3419806480689], [-71.2460192212047, 42.34`…
5. **Newton village center overlay (layer 2)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:56+00:00 · features 0 · sha256 `3cbf770661d36cdf…` · file `05_overlay_2214c9bc.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/2/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.2462833006844, 42.3419806480689], [-71.2460192212047, 42.34`…
6. **Newton local historic districts (layer 6)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:56+00:00 · features 1 · sha256 `b15427dbe90f3714…` · file `06_overlay_39b9f00a.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/6/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.2462833006844, 42.3419806480689], [-71.2460192212047, 42.34`…
7. **Newton city floodplains (layer 1)** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:56+00:00 · features 0 · sha256 `6d57617e6ae40932…` · file `07_overlay_d9b3b7be.json`  
   `https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/1/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.2462833006844, 42.3419806480689], [-71.2460192212047, 42.34`…
8. **FEMA NFHL flood hazard zones** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:57+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `08_overlay_1e37a616.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.24628330`…
9. **MassDEP Zone II wellhead protection** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:03:58+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `09_overlay_00fb5900.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query?geometry={"rings": [[[-71.2459889812918, 42.3419032227354], [-71.2457685603293, 42.3418297844853], [-71.2459089280618, 42.3415931565908], [-71.2459833433824, 42.3416189890764], [-71.2460671357849, 42.3416481624789], [-71.2461717661156, 42.3416845913155], [-71.2462992624657, 42.3417291388769], [-71.2462971650584, 42.3417401339436], [-71.2462938463807, 42.3417606216322], [-71.2462909916192, 42.3417810239169], [-71.2462885976544, 42.3418015136457], [-71.2462868962763, 42.3418220904298], [-71.2462854282397, 42.3418425822016], [-71.2462844210049, 42.3418631605172], [-71.2462840879712, 42.3418887144007], [-71.2462830858934, 42.3419080062188], [-71.2462825461743, 42.3419272990571], [-71.2462824684681, 42.3419466793423], [-71.2462831578524, 42.3419748057979], [-71.2462833006844, 42.341980648068`…
