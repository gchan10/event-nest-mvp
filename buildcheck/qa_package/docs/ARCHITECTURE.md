# BuildCheck architecture overview

BuildCheck is a small Python package (about 2,300 lines in `buildcheck/`) with no database for research and no
network services of its own. One report is a single synchronous run of `engine.research()`.

```
customer inputs (address, town, project type, proposed sq ft, principal GFA + provenance)
        │
        ▼
 rules.validate_request ──► gate.check_release (storefront only: refuses orders while closed)
        │
        ▼
 address.py   normalise street, town; reject unsupported / excluded (Boston)
        │
        ▼
 parcels.py   1. MassGIS MASSGIS_POINTS_PRO geocoder → accept only exact same-town point matches
              2. MassGIS parcel FeatureServer point-in-polygon query (spatial only)
              3. guard: exactly one parcel; town and assessor address must agree
              → status resolved | not_found | ambiguous | source_error (never guesses)
        │
        ▼
 zoning.py    parcel polygon intersect: official zoning layer + overlay layers
              share = area(parcel ∩ feature) / area(parcel), local equirectangular projection
              same-code polygons merged; < 1% = sliver (flagged, not counted as a hit)
        │
        ▼
 ruleset.py   load rules/ma_state.json + rules/<town>.json (schema-validated, fail-closed)
              evaluate pathways: size limits, condition evaluators, exceptions → statuses
        │
        ▼
 engine.py    assemble facts (each with source, query, record id, retrieval time), issues,
              missing data, next steps, limitations, request ledger → report dict
        │
        ├─► interpret.py   deterministic "Summary / Questions / Caveats" with evidence citations;
        │                  validator rejects uncited points, new numbers, eligibility words, foreign URLs
        ▼
 report.py    Jinja2 → HTML (autoescaped); html_to_pdf.cjs (Node Playwright) → PDF; JSON dump
        │
        ▼
 review.py    human reviewer records a 9-item checklist + decision; approved → banner removed
```

## Modules

| Module | Responsibility | Notes |
|---|---|---|
| `http.py` | `Fetcher`: GET/POST JSON with timeout, retries, a per-request ledger, and **record/replay** of raw responses keyed by a truncated sha256 of the canonical request (method, URL, parameters) | Replay is how tests and samples run offline |
| `provenance.py` | `Fact` dataclass (value, status known/unknown, source id, query, record id, retrieved_at) | |
| `address.py` | Address normalisation and market support (Newton, Cambridge; Boston excluded) | 100% covered |
| `parcels.py` | Geocode and parcel resolution with guards | Requests no owner, mailing or valuation fields |
| `zoning.py` | Official zoning and overlay intersections for Newton (ArcGIS MapServer) and Cambridge (Socrata GeoJSON); statewide NFHL and Zone II | |
| `ruleset.py` | JSON ruleset schema validation and deterministic evaluation | Every pathway is `not_determined` |
| `rules.py` | Request validation, state size screen wrapper, standard next steps | |
| `screening.py` | Original state arithmetic from the handoff: `min(900, GFA/2)` | Duplicates the ruleset (tech debt) |
| `engine.py` | Orchestration and issue text | |
| `interpret.py` | Evidence model and cited summary; `TemplateProvider` default; `CallableProvider` hook for a future LLM, with template fallback | No LLM is called anywhere |
| `report.py`, `templates/report.html.j2`, `html_to_pdf.cjs` | Rendering | PDF needs Node + Playwright |
| `gate.py` | Fail-closed commercial release gate | |
| `review.py` | Review recording CLI (`reviews/reviews.jsonl`) | |
| `storefront.py` | Local-only WSGI prototype: intake, gate, mock checkout, order status (SQLite) | 127.0.0.1 only |
| `cli.py` | `python -m buildcheck.cli ADDRESS TOWN --project-type ...` | 0% test coverage |

## Data files
- `sources.json`: source registry (endpoints, reuse status, attribution, disclaimers). Read by the gate and the report.
- `rules/*.json`: rulesets (schema 1.0).
- `tests/fixtures/http/`: recorded live responses (re-recorded 2026-12-06), used by tests and samples.
- `samples/`: generated sample reports.
- `reviews/`: review log (empty: no report has been reviewed).

## External calls per report (measured)
- Newton: 9 requests: geocoder 1, parcel query 1, parcel layer metadata 1, Newton MapServer layers 5/2/6/1 (4), NFHL 1, Zone II 1.
- Cambridge: 11 requests: geocoder 1, parcel query 1, parcel layer metadata 1, Socrata zoning data + metadata (2), overlays, historic, NCD and landmarks (4), NFHL 1, Zone II 1.
- All are free public endpoints with no API key. BuildCheck sends no customer data other than the address and the parcel geometry.

## Design rules enforced in code
- Never guess: ambiguous or unmatched parcels stop the report (status `incomplete`).
- Every fact carries a source or is marked unknown.
- No code path produces "eligible", "approved" or "allowed". The interpretation validator bans these words.
- Assessor floor area is never treated as regulatory GFA.
- The release gate fails closed. Rulesets cannot be marked approved without a named reviewer.
