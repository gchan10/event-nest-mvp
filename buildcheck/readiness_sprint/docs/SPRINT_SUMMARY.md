# BuildCheck product-readiness sprint

_6 December 2026. This responds to the independent review that scored the customer product 59/100. The
evidence architecture, tests and fail-closed release gate are preserved. **The gate is closed for both
markets, no rule is approved, payments are simulated and nothing is deployed.**_

## What is in this archive

| Folder | Contents |
|---|---|
| `reports/` | The three redesigned sample reports, each as PDF, HTML and JSON (4 report pages plus a 5-page technical appendix) |
| `storefront/screenshots/` | 15 purchase-workflow screens, each at desktop (1280 px) and mobile (iPhone 13) size; `storefront_copy.json` has the visible text |
| `regulatory/` | Updated verification matrix (CSV and Markdown) and the three rulesets |
| `PROFESSIONAL_REVIEW.md` | Standalone request for attorney or zoning-professional review |
| `tests/` | Full pytest output (138 passed) and coverage (89%) |
| `STATUS.md` | Project status, blockers and next steps |

## Review findings and what changed

| Review concern | Change | Where to look |
|---|---|---|
| Report read like an engineering log | 4-page homeowner report: finding first, map, requirements, action plan. Internal IDs, statuses and reviewer checklists moved out of customer pages (tested) | `reports/*.pdf` pages 1–4 |
| No map | Local SVG site map from already-retrieved, reuse-checked geometry. It shows the parcel outline (labelled as not a survey), zoning, the FEMA SFHA with the floodway hatched, historic and overlay districts, legend, scale, north arrow, sources and date | page 2 |
| Newton 1,200 sq ft pathway compared without its conditions | Recorded: 50% GFA limit and existing-structure conditions (p.136). Pathway and the 1,500 sq ft special-permit pathway are suppressed: named, never compared | page 3; `regulatory/rules/newton.json` |
| FEMA intersection presented as triggering a special permit | Now "mapped exposure"; the text says a mapped zone does not by itself establish a municipal permit requirement | page 1 (96 Olde Field), `ma_state.json` |
| State definitions missing | Regulation date 31 January 2025 and the single-family residential zoning district definition recorded as relayed research, not approval | page 3, appendix B |
| 96 Olde Field: flood buried | Flood headline; 100% SFHA, 88.72% AE and 11.28% floodway bar; "describes the lot, not a building footprint"; neutral questions for the city | pages 1–2, 4 |
| 22 Lake Ave: historic and lot area | LHD headline explaining exterior-change review for internal ADUs; assessor vs mapped lot area (+8.4%) surfaced without choosing | pages 1–2 |
| 90 Gore St: looked constraint-free | Headline says Cambridge local rules are not covered; every empty layer is caveated; unit "#1" raised | page 1 |
| Checkout before address verification | Address resolved to one parcel first; unmatched, misspelled, other-town and ambiguous addresses are stopped; GFA optional with its source; includes/excludes; terms acceptance | screenshots 01–12 |
| No policies | Draft terms, refund (full refund whenever no reliable report can be produced) and privacy pages, marked for owner and counsel review | screenshots 13–15 |
| Expensive open-ended professional review | 22-item review, of which 9 unlock Newton; larger pathways and Cambridge local rules deferred | `PROFESSIONAL_REVIEW.md` |

## Still blocking launch

1. Professional review of the 9 Newton-critical items, then ruleset approval.
2. City of Newton GIS confirmation that zoning layers may be reused commercially.
3. Human approval of three sample reports.
4. Owner decisions on delivery promise, refund policy, terms, privacy and price; counsel review of the drafts.

## Limits of this sprint

- The new regulatory findings were relayed by the owner. mass.gov, newtonma.gov and Cornell LII refuse
  automated access, so BuildCheck could not fetch them, and that access was not circumvented.
- Screenshots use recorded address lookups (no network); the storefront performs live lookups when served
  normally.
- No performance measurements were made in this sprint.
