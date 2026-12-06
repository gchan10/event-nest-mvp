# BuildCheck data source and licensing review

_Generated {{GENERATED}}. The machine-readable registry is `sources.json` in this folder; section 3 renders it in full._

## 1. Verification provenance

Each finding below carries one of these labels:

| Label | Meaning |
|---|---|
| **BC-VERIFIED** | BuildCheck observed it directly: live API response, service metadata or Socrata catalog metadata, on the date shown. |
| **OWNER-RELAYED** | Relayed by the project owner from ChatGPT research on 2026-12-05. BuildCheck could not open the page: mass.gov, newtonma.gov and cambridgema.gov return HTTP 403 to automated clients. |
| **UNVERIFIED** | Neither of the above. |

Commercial-reuse status values in the registry:
- `verified`: reuse in a paid report is believed permitted on the basis shown.
- `pending`: not confirmed; blocks release.
- `not_applicable`: law or guidance being cited, not data being redistributed.

## 2. Dataset inventory (data actually queried for reports)

| Source id | Dataset | Used for | Coverage | Reuse status | Evidence type | Blocks release? |
|---|---|---|---|---|---|---|
| `ma_parcels` | MassGIS Property Tax Parcels (L3 parcels + assessor) | parcel polygon, assessor facts, mapped area | Statewide (Boston included in the data but excluded by BuildCheck) | verified | OWNER-RELAYED policy; BC-VERIFIED endpoint and metadata | No |
| `ma_address_locator` | MassGIS MASSGIS_POINTS_PRO geocoder | address to rooftop point | Statewide | verified | OWNER-RELAYED (general MassGIS policy) | No |
| `ma_nfhl` | FEMA National Flood Hazard Layer, MassGIS-hosted | flood zone overlap | Statewide (as mapped by FEMA) | verified | OWNER-RELAYED (MassGIS policy) + BC-VERIFIED metadata | No |
| `ma_zone2` | MassDEP Zone II wellhead protection areas | water-supply protection overlap | Statewide | verified | OWNER-RELAYED (MassGIS policy) | No |
| `newton_zoning` | City of Newton Zoning MapServer: layer 5 zoning, 2 village center overlay, 6 local historic districts, 1 city floodplains | official zoning district + Newton overlays | Newton only | **pending** | BC-VERIFIED README statement only | **Yes (Newton)** |
| `cambridge_zoning` | Cambridge CDD Zoning Districts (Socrata yc3q-q3hf) | official zoning district | Cambridge only | verified (PDDL v1.0) | OWNER-RELAYED (official page); Socrata API shows `license: null` | No, but note the discrepancy |
| `cambridge_overlays` | Cambridge Zoning Overlay Districts (bxi3-5pn3) | overlay districts | Cambridge | verified (PDDL) | BC-VERIFIED catalog metadata | No |
| `cambridge_historic` | Cambridge Historic Districts (s26k-kx4t) | historic districts | Cambridge | verified (PDDL) | BC-VERIFIED catalog metadata | No |
| `cambridge_ncd` | Cambridge Neighborhood Conservation Districts (njvn-npey) | NCDs | Cambridge | verified (PDDL) | BC-VERIFIED catalog metadata | No |
| `cambridge_landmarks` | Cambridge Historical Landmarks and Easements (9vpk-eve9) | landmarks and easements | Cambridge | verified (PDDL) | BC-VERIFIED catalog metadata | No |

Cited but not redistributed (`not_applicable`): `ma_adu` (760 CMR 71.00), `ma_faq` (EOHLC FAQs), `newton_adu`
(Newton ADU guidance), `newton_zo_671` (Newton ZO Sec. 6.7.1), `cambridge_zoning_ordinance`.

## 3. Per-source detail

{{SOURCES}}

## 4. Fields retrieved and used

| Source | Fields requested | Fields shown or used in reports | Not requested (by design) |
|---|---|---|---|
| ma_parcels (point query) | OBJECTID, MAP_PAR_ID, LOC_ID, PROP_ID, POLY_TYPE, TOWN_ID, SITE_ADDR, ADDR_NUM, FULL_STR, LOCATION, CITY, ZIP, USE_CODE, USE_DESC, ZONING, YEAR_BUILT, BLD_AREA, RES_AREA, UNITS, NUM_ROOMS, STYLE, STORIES, LOT_SIZE, LOT_UNITS, FY, LAST_EDIT, Shape__Area + geometry | SITE_ADDR, PROP_ID, LOC_ID, USE_CODE/DESC, UNITS, YEAR_BUILT, RES_AREA, BLD_AREA, STYLE, STORIES, LOT_SIZE/UNITS, ZONING, FY; POLY_TYPE, TOWN_ID, ADDR_NUM, FULL_STR for matching; geometry for the area and all intersections | OWNER1, OWN_ADDR/CITY/STATE/ZIP, sale price/date, BLDG_VAL, LAND_VAL, TOTAL_VAL (valuations removed 2026-12-06) |
| ma_parcels (layer metadata `?f=json`) | full layer JSON | editingInfo.lastEditDate (currency) | |
| ma_address_locator | Match_addr, Addr_type, Score, City, Postal, AddNum, StPreDir, StName, StType, StDir, SubAddr | Addr_type, AddNum, street parts and City for exact matching; location x/y | |
| ma_nfhl | `*` (all) + geometry | FLD_ZONE, ZONE_SUBTY, SFHA_TF; geometry for share | |
| ma_zone2 | `*` + geometry | ZII_NUM, SUPPLIER; geometry | |
| newton_zoning L5 | `*` + geometry | Zoning, OBJECTID, LastEdit (always null) | |
| newton_zoning L2 / L6 / L1 | `*` + geometry | Zone or Name; Name; Name or Type | |
| cambridge_zoning | full GeoJSON features | zone_type, zcode; geometry. Metadata: rowsUpdatedAt | |
| cambridge overlays, historic, ncd, landmarks | full GeoJSON features | name, article, ordnum; name; name; historic_n, property_t | |

## 5. Currency and update frequency (as observed)

| Source | Observed currency (BC-VERIFIED unless noted) | Update frequency |
|---|---|---|
| ma_parcels | Service lastEditDate 2026-11-27; ArcGIS item created 2026-04-02. Newton assessor FY2026 (one fiscal year behind current FY2027); Cambridge FY2027 | Irregular, per municipality submission. Not published as a schedule |
| ma_address_locator | No edit date in service metadata | Unknown |
| ma_nfhl | Service description says updated monthly and includes LOMRs. The 96 Olde Field Rd features carry DFIRM_ID 25017C, VERSION_ID 2.6.3.6 | Monthly (service description) |
| ma_zone2 | No edit date captured | Unknown |
| newton_zoning | **No edit date published; LastEdit null on sampled features** | Unknown |
| cambridge_zoning | Socrata rowsUpdatedAt 2026-12-02 (the portal warns this may not reflect a real edit); GIS metadata modified 2026-10-05 (OWNER-RELAYED) | Unknown |
| cambridge_overlays / historic / ncd | rowsUpdatedAt 2026-12-02 | Unknown |
| cambridge_landmarks | rowsUpdatedAt 2024-07-31 | Unknown |

## 6. Known accuracy and completeness limitations

- **Parcel boundaries are approximate.** This is the MassGIS disclaimer; the registry of deeds and a surveyor are authoritative.
  - Mapped area differs from the assessor lot size: 22 Lake Ave mapped 12,029 sq ft vs assessor 11,099 sq ft (+8.4%); 96 Olde Field Rd 12,542 vs 12,558; 90 Gore St 2,557 vs 2,614.
  - BuildCheck's local projection reads about 0.6% below Massachusetts State Plane (12,542 vs 12,617 sq ft at 96 Olde Field Rd). Overlap *shares* are identical to 0.01%.
- **The geocoder fuzzy-matches.** It returns other towns and misspellings with high scores, so BuildCheck accepts only exact same-town point matches. Valid addresses missing from the address-point layer therefore fail as "not found".
- **Assessor data:**
  - RES_AREA and BLD_AREA are not regulatory GFA.
  - Newton reports UNITS=0 for single-family homes, so units are shown as unknown.
  - Use codes and unit counts can conflict: 102 Gore St has a single-family code with UNITS=2.
  - Newton data is one fiscal year old.
  - 90 Gore St has a geocoder Subaddress "#1" at the same point as the PointAddress, while the assessor shows UNITS=1. The report does not surface this.
- **The assessor ZONING attribute** is informational only. The official layers govern.
- **Newton zoning** has no published vintage. Newton's own FEMA layer (layer 7) withholds geometry; BuildCheck uses the statewide NFHL instead.
- **The NFHL is not the effective FIRM.** The FEMA Map Service Center (effective panels and LOMAs/LOMRs) is authoritative. A Letter of Map Amendment for a specific structure would not appear in this layer.
- **Zone II is not a local aquifer overlay.** Municipal aquifer or water-resource protection districts are not queried.
- **Historic layers** cover districts, not individually listed or inventoried buildings (for example MACRIS). Newton demolition-delay status is not available.
- **Absence of a feature in a GIS layer** is not proof that no constraint applies. Every "none" fact says so.

## 7. Outstanding permissions and verification

| # | Item | Who | Notes |
|---|---|---|---|
| D1 | **Newton GIS commercial reuse permission** for Zoning MapServer layers 5, 2, 6 and 1, including attribution wording | Owner to email gisinfo@newtonma.gov (BuildCheck has not sent anything) | Blocks Newton |
| D2 | Re-confirm the MassGIS general data policy text and record the exact quotation and URL | Owner or ChatGPT (browser) | Currently OWNER-RELAYED |
| D3 | Cambridge base zoning licence: the official page says PDDL (OWNER-RELAYED) but Socrata API metadata shows `license: null` | Owner or ChatGPT | Low risk; record a screenshot or quotation |
| D4 | Confirm that no service-specific terms restrict the MassGIS geocoder (MASSGIS_POINTS_PRO), including rate limits | Owner or ChatGPT | Not found in service metadata |
| D5 | Confirm required attribution and disclaimer wording for FEMA NFHL redistribution | ChatGPT | FEMA data is federal; the MassGIS hosting policy applies to the service |

## 8. Options to reach a compliant launch sooner

| Option | What changes | Quality impact | Assessment |
|---|---|---|---|
| **A. Cambridge first** (all data sources already `verified`) | Launch Cambridge only | Large: Cambridge has **no local rules configured**, so reports carry only state provisions | Data-ready but content-poor. Needs Cambridge rule research (R4) before it is worth $79 |
| **B. Newton without Newton GIS data** | Replace Newton zoning and overlays with a reuse-cleared alternative | Depends on the alternative | Candidates to research (UNVERIFIED): Newton's own open-data repository (github.com/NewtonMAGIS/GISData), whose README says data are "subject to the Massachusetts public record law"; MAPC Zoning Atlas; MassGIS statewide layers. None confirmed as current or commercially licensed |
| **C. Newton with reviewer-verified zoning** | Reviewer reads the district from Newton's public zoning map and records it with a citation; the engine stops redistributing Newton GIS geometry | Small; adds about 3-5 minutes of review per report | **Legal question for the owner:** whether stating a district fact sourced from a public city map is permissible without a licence. Not decided by BuildCheck |
| **D. Drop the Newton city floodplain layer (L1)** | Rely on the statewide NFHL for flood | Small: L1 returned nothing for all three samples; NFHL carries the FEMA zones | Still needs D1 for zoning |
| **E. Drop Newton village center overlay (L2)** | Omit | Small for single-family ADUs; possibly relevant in village centers | Still needs D1 for zoning |
| **F. Drop MassDEP Zone II** | Omit | Small | Already verified; no reason to drop |

**Recommendation:** pursue D1 (a Newton permission email) immediately. It is the cheapest unblocker. Hold option C as a fallback, subject to the owner's legal view. Do not launch Cambridge until its local rules are researched.
