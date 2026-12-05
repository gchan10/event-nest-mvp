# BuildCheck project status

_Last updated 2026-12-05. Branch `claude/tender-faraday-grnflq`._

## Summary

The research engine works end to end for **Newton** and **Cambridge**. It takes an address, a town and a proposed ADU. It resolves the exact parcel from live MassGIS data, or refuses to guess. It intersects the parcel with official municipal zoning and overlay layers and runs the deterministic state size screen. The output is a source-cited **draft** report (JSON, HTML, PDF). Three sample reports for real properties are in `samples/`.

**Data acceptance gate: not yet passed.** Two things block it:
1. **Reuse licensing.** No reuse licence has been confirmed in machine-readable form for MassGIS, Newton GIS or (re-verified) Cambridge. See Blockers.
2. **Rule text.** The state and local ADU rule text has not been verified against the official sources. Every rule in the reports is marked "unverified paraphrase".

The samples still need the human review the README requires. Following the README, no storefront or checkout work has started.

## How to run

```bash
cd buildcheck
pip install -r requirements.txt          # requests, Jinja2, shapely, numpy, pytest
python -m pytest -q                      # offline: replays recorded live responses
python -m buildcheck.cli "96 Olde Field Rd" Newton --project-type detached --proposed 750 --out out --pdf
python -m buildcheck.cli "22 Lake Ave" Newton --project-type internal --proposed 600 \
    --principal-gfa 2364 --gfa-provenance assessor_record --out out
```
Exit codes: 0 draft produced · 2 input rejected or unsupported town · 3 source unavailable · 4 parcel ambiguous or not found · 5 incomplete (a blocker remained). `--record DIR` saves raw responses; `--replay DIR` runs offline from them. PDF output uses the Node Playwright install already on the machine, so nothing extra is needed.

## Completed

| Area | What was done |
|---|---|
| MassGIS parcels | Verified the current endpoint `services1.arcgis.com/hGdibHYSPO59RG1h/.../Massachusetts_Property_Tax_Parcels/FeatureServer/0`. Its ArcGIS item `73d4c766…` was **created 2026-04-02**, which matches the April 2026 URL change, and modified 2026-11-27. The older `L3_TAXPAR_POLY_ASSESS_gdb` service no longer appears in the MassGIS directory. 50 fields inspected. Newton = FY2026 (30,292 records), Cambridge = FY2027 (28,898). |
| Address resolution | MassGIS `MASSGIS_POINTS_PRO` locator, then point-in-parcel, then an assessor-address check. Only exact, same-town PointAddress/Subaddress matches are accepted. |
| Newton zoning | `gisweb.newtonma.gov/server/rest/services/Zoning/MapServer`. Layer 5 is zoning; overlays are 2 (village center), 6 (local historic districts), 1 (city floodplains) and 7 (FEMA). Intersection uses the parcel polygon, with area shares. |
| Cambridge zoning | Socrata `yc3q-q3hf` with `intersects()` on the parcel polygon, with area shares. 260 polygons; `rowsUpdatedAt` 2026-12-02. |
| Provenance | Each fact records source id, exact query, retrieval time, record id and vintage, or is explicitly `unknown`. Every request goes in a ledger with a SHA-256 of the response. |
| Screening | `state_size_screen` (handoff) wrapped with input validation and GFA provenance. An assessor-sourced GFA gives an *indicative* result only; the official screen stays `unknown`. |
| Flags | Multiple districts (slivers under 1% listed separately), combined Newton codes (e.g. `SR2/MRT`), stacked condo records, single-family code with UNITS>1, living area greater than building area, assessor zoning differing from the official layer, prior or stale fiscal year, stale or unknown layer vintage, overlays. |
| Gate | Supported: Newton (TOWN_ID 207, plus postal villages) and Cambridge (49). Boston is explicitly excluded. "Chestnut Hill" is rejected as ambiguous. All other towns are unsupported. Inputs are validated before any network call. |
| Reports | HTML template carries a DRAFT banner, issues, size screen, facts table, rules (with verification status), missing data, next steps, source ledger, limitations and a reviewer checklist. PDF via headless Chromium. |
| Privacy | Owner name and mailing fields are never requested from the parcel service. |

## Sample reports (real properties, drafts pending review)

ADU sizes are hypothetical scenario inputs. Principal GFA is either left out or taken from the assessor record and labelled as such. No measurements were invented.

| Property | Official zoning | Notable findings |
|---|---|---|
| 96 Olde Field Rd, Newton (single-family, 1945) | SR3 (100%) | **FEMA AE** includes the parcel's interior point, and the parcel touches an AE **floodway**. GFA not supplied, so the size screen is unknown. |
| 22 Lake Ave, Newton (single-family, 1929) | SR1 (100%) | Inside the **Auburndale Local Historic District**. The assessor address carries village code `AUB`. Indicative size screen only (assessor area). |
| 90 Gore St, Cambridge (single-family, 1840) | C-1 (100%) | FY2027 data. Cambridge overlays and flood zones are not yet queried. Indicative size screen only. |

Files: `samples/*.html|pdf|json`.

## Test results

`python -m pytest -q`: **45 passed** (2026-12-05). The README's required cases are all covered:

| Required case | Test |
|---|---|
| Missing area | `test_96_olde_field_rd`, `test_missing_proposed`, `test_unknown` |
| Invalid area | `test_invalid_area_rejected_before_network`, `test_invalid` |
| 900 sq ft cap | `test_size_cap_and_half_rule`, `test_cap`, `test_half` |
| Local rules | `test_local_rules_listed_not_applied` (listed, unverified, never applied automatically) |
| Conflicting records | `test_conflicting_records` (real: 102 Gore St, Cambridge, single-family code with UNITS=2) |
| Multi-parcel address | `test_address_points_on_two_parcels_is_ambiguous` (synthetic stub), `test_assessor_address_mismatch_is_ambiguous`, plus a real condo (7 Springfield St, 5 stacked records) and a real multi-district parcel (246-254 Walnut St, Newton: BU2/VC3 82%, BU1/VC3 18%) |
| Network failure | `test_network_failure_produces_no_facts`, `test_zoning_outage_leaves_zoning_unknown` |
| Unsupported municipality | `test_unsupported_municipality_no_network` (Boston, Somerville), `TestGate` |
| Stale source | `test_stale_sources_flagged` |

Recorded tests replay real responses captured on 2026-12-05 (`tests/fixtures/http`, 376 KB). Three resolver branches use small synthetic stubs, labelled as such in `tests/test_engine.py`, because no real address reproduced them on demand.

## Blockers (need a person)

1. **Commercial reuse terms (decision/verification needed before selling reports).**
   - MassGIS parcels: the ArcGIS item licence field contains only a boundary-accuracy disclaimer, not a licence. The mass.gov data pages answer automated requests with "Not allowed" (bot protection), and I did not try to get past it.
   - MassGIS geocoder: no terms in the service metadata.
   - Newton GIS: the copyright text reads "City of Newton GIS", with no licence. newtonma.gov also refuses automated access.
   - Cambridge: the handoff records PDDL, but the Socrata API exposes `license: null` and cambridgema.gov refuses automated access, so I could not re-confirm it.
   - **Ask:** someone opens these pages in a browser, or emails MassGIS and Newton GIS, and records the terms in `sources.json`.
2. **Rule text verification.** 760 CMR 71.00, the state ADU FAQ (handoff date October 14 2026), the Newton ADU page and the Cambridge zoning ordinance could not be fetched for the same reason. The reports therefore show every rule as an *unverified paraphrase*, and no local rule is applied. A reviewer must verify or replace them. This is also the input needed to classify which districts count as "single-family residential zoning districts".
3. **Sample review.** The three drafts need human review, using the checklist in each report, with review minutes recorded (target under 15 minutes per report).

## Source limitations found

- **Attribute queries time out.** On the statewide parcel layer, `WHERE SITE_ADDR=…` and `TOWN_ID+USE_CODE` queries took more than 40 seconds and timed out. The engine uses spatial queries only (about 1 second each).
- **The locator fuzzy-matches.** "33 Schol St" returns School St at score 95.9, and "1 Main St, Newton" returns **Watertown**. Both are rejected; the suggestions appear in the notes only.
- **Newton UNITS = 0** for single-family homes, so the unit count is reported as unknown, not zero.
- **Newton zoning has no vintage.** The service publishes no edit date and `LastEdit` is null on sampled features.
- **Newton FEMA layer withholds geometry,** so the overlap share is unknown. As a fallback the engine reports whether the parcel's interior point falls in the zone. The effective FEMA FIRM is the authority.
- **Newton zoning follows parcel lines** (`POLY_TYPE` FEE), so split districts are rare: 3 split parcels (6 assessor records) found among about 3,600 records sampled.
- **Cambridge `rowsUpdatedAt`** may not reflect real data edits, per the portal's own note.
- **Assessor `ZONING` field** is informational only. The official layer is used and differences are flagged.
- **Assessor areas:** `BLD_AREA` and `RES_AREA` are not regulatory GFA. `Shape__Area` is in Web Mercator m² (inflated about 1.8× at this latitude) and is never used; mapped area is computed in a local projection instead.
- **Correction:** an early probe suggested 90 Gore St was CAM-6 in the official layer and C-1 in the assessor record. That came from a test coordinate that was not on the parcel. Parcel-polygon intersection gives C-1, matching the assessor.

## Remaining tasks (in order)

1. Resolve blockers 1–3 above. The gate requires three sample reports passing review.
2. Cambridge overlays: identify and add Cambridge historic or conservation district, overlay district and flood-zone datasets.
3. Encode the reviewed state rules, and a district classification table per town once rule text is verified, with a `verified` flag and a reviewer.
4. A review workflow: a CLI to mark a report reviewed (reviewer, minutes, checklist). The final PDF should be rendered only once a report is approved.
5. Optional AI narrative layer: a plain-language summary written by Claude from the fact ledger only, with a validator that rejects eligibility or approval language and any number not in the facts. **Needs a decision and an API key.** Estimated cost is cents per report. Templates are used until then.
6. After the gate: static landing page, supported-town gate (reuse `municipality_gate`), Stripe Checkout in **test mode**, verified webhook, idempotent orders, private report storage, email delivery. No live payments or deployment without owner approval.

## Environment notes

- The cloud session's default network blocked every government host. A personal environment, **"event-nest-mvp (BuildCheck)"**, now allows only the MassGIS, ArcGIS, Newton, Cambridge and Census geocoder hosts, and this session uses it. Cost: $0.
- The code lives in `buildcheck/` inside the `event-nest-mvp` repository, separate from the existing NestKit app, which was not touched.
