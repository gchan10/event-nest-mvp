# BuildCheck project status

_Last updated 2026-12-06 (product-readiness sprint). Branch `claude/tender-faraday-grnflq`._

## Summary

BuildCheck produces a property-specific ADU research report for Newton and Cambridge, Massachusetts. This sprint
responded to an outside review that scored the customer product 59/100. The changes:

- The report is now a **4-page homeowner report plus a technical appendix**. It leads with the most
  consequential finding for each property, carries a local vector site map, and has an action plan.
- Pathways whose conditions are not reconciled are **suppressed**: they are named but never compared numerically.
- Flood overlaps are reported as **mapped exposure**, not as a triggered permit requirement.
- The storefront **verifies the address against one parcel before anything is saved**. It then collects project
  details and email, shows what the report includes and excludes, and requires accepting draft terms, refund and
  privacy pages before a simulated checkout.
- A **concise professional-review request** narrows paid review to the state rules and Newton's standard pathway.

**Commercial release gate: BLOCKED for both markets (by design, unchanged).**

| Check | Newton | Cambridge |
|---|---|---|
| Data reuse verified for every source used | **No**: Newton zoning layer is `pending` | Yes |
| State ruleset approved | **No**: `source_supported_unreconciled` | **No** |
| Municipal ruleset approved | **No**: `source_supported_unreconciled` | **No**: `not_configured` |
| 3 sample reports approved in review | **No**: 0 of 3 | **No**: 0 of 3 |

Nothing has been purchased, deployed, emailed or charged. No rule has been approved. No paid AI inference is
used: summaries are deterministic.

## Completed this sprint

| Priority | What was done |
|---|---|
| P1 Regulatory presentation | Ruleset schema 1.1. Newton's 1,200 sq ft conditional pathway now records a lesser-of 1,200 / 50% limit with existing-structure conditions (ordinance p.136). It and the 1,500 sq ft special-permit pathway are `customer_display: suppressed`: no size limit is computed and reports say their conditions are not reconciled. The validator refuses a pathway with un-encoded conditions unless it is suppressed. State ruleset: `regulation_date` 2025-01-31; the single-family residential zoning district definition (by right or by special permit, 760 CMR 71.02) is quoted to customers; the flood/aquifer exception is `mapped_exposure_only` (statuses `mapped_exposure` / `not_mapped_in_published_data`), and the text says a mapped zone does not by itself establish a special-permit requirement. All five findings are stored as `findings` with provenance "owner-relayed research … not professional approval". Rulesets stay unapproved. |
| P2 Premium report | New deterministic presentation layer (`presentation.py`) and template. **Page 1:** headline finding and why it matters, zoning, confirmed / potential constraints / open questions, 3 next steps. **Page 2:** SVG site map built from geometry the engine already retrieved (parcel outline, zoning, FEMA SFHA with hatched floodway, historic and overlay districts, legend, scale bar, north arrow, sources, date; no tiles or imagery), flood share bar, lot-area box, layers table. **Page 3:** GFA explained, size table (calculated / indicative / needs input), suppressed pathways listed, districts covered, topics marked Researched or Confirm. **Page 4:** departments with property-specific questions and links, FEMA map link, before design / permit / construction, documents to gather. **Appendix A–G:** facts, rule sources and research status, data notes, limitations, method, source attribution, every request with retrieval time and response hash. Internal IDs, statuses and reviewer diagnostics are kept out of the customer pages (tested). PDF footer with page numbers. |
| P3 Property usefulness | **96 Olde Field Rd:** leads with flood; 100% SFHA, 88.72% AE and 11.28% floodway shown as a bar; percentages explicitly describe the lot, not a footprint; no prohibition or mandatory permit asserted. **22 Lake Ave:** leads with the Auburndale LHD and explains why an internal ADU may still need review when there are exterior changes; assessor 11,099 vs mapped 12,029 sq ft (+8.4%) is surfaced without choosing. **90 Gore St:** headline says Cambridge local rules are not covered; empty layers say "this does not establish that no constraint applies"; "#1" unit designation raised as an open question. New engine warnings: `LOT_AREA_DISCREPANCY` (over 5%) and `ADDRESS_UNIT_DESIGNATION`. |
| P4 Purchase workflow | `storefront.py` rewritten: address → `parcels.resolve` (blocks misspelled, other-town, ambiguous and parcel-less addresses, showing locator suggestions without substituting them) → gate → project details (type, size, GFA with "I don't know it yet" or a named source, notes, email) → review (includes / excludes, proposed delivery promise, Cambridge disclosure, must accept terms) → order (gate rechecked) → simulated payment (gate rechecked, idempotent). Draft `/terms`, `/refund` (full refund whenever BuildCheck cannot produce a reliable report) and `/privacy` pages, marked DRAFT for owner and counsel. Unfinished address checks expire after 24 hours. Logs omit addresses, emails, tokens and order ids. Still 127.0.0.1 only, no JavaScript, no payment provider. |
| P5 Professional review | `readiness_sprint/docs/PROFESSIONAL_REVIEW.md`, organized as A sourced facts, B calculations, C interpretation, D district classification, E disclaimer and scope. It defers the 1,200 / 1,500 pathways and Cambridge local rules. The minimum to unlock Newton is 9 items. The verification matrix maps every rule element to a question number. |

## How to run

```bash
cd buildcheck
pip install -r requirements.txt
python -m pytest -q                                   # offline; replays recorded responses
python -m buildcheck.cli "96 Olde Field Rd" Newton --project-type detached --proposed 750 --out samples --pdf --replay tests/fixtures/http
python -m buildcheck.cli "22 Lake Ave" Newton --project-type internal --proposed 600 --principal-gfa 2364 --gfa-provenance assessor_record --out samples --pdf --replay tests/fixtures/http
python -m buildcheck.cli "90 Gore St" Cambridge --project-type attached --proposed 900 --principal-gfa 2954 --gfa-provenance assessor_record --out samples --pdf --replay tests/fixtures/http
python -m buildcheck.storefront serve                 # http://127.0.0.1:8079, live address lookups, gate enforced
BUILDCHECK_STOREFRONT_TEST_MODE=1 python -m buildcheck.storefront serve --replay tests/fixtures/http
bash scripts/qa_storefront_screens.sh readiness_sprint/generated/storefront
python3 scripts/build_sprint_package.py               # matrix + readiness_sprint/dist/*.zip
```

## Test results

`python -m pytest -q`: **138 passed** (2026-12-06), all offline. Line coverage 89% (`coverage`, package
`buildcheck`). Full output: `readiness_sprint/generated/test_results.txt`, `coverage.txt`.

| File | Tests | New or changed this sprint |
|---|---|---|
| test_engine.py | 29 | guardrail strings updated for the new report |
| test_rulesets.py | 28 | suppression, not_compared, mapped exposure, schema 1.1 validation, findings provenance, regulation date, Newton 50% |
| test_storefront.py | 24 | rewritten: address verification (misspelling, other town, ambiguous, outage), details validation, GFA unknown, review/terms, full flow, gate at three points, expiry, log redaction, DB migration |
| test_interpret.py | 19 | not_compared summaries; interpretation kept in JSON |
| test_presentation.py | 12 | new: no internal IDs or raw values, no eligibility language, per-property headlines, 88.72/11.28, lot discrepancy, Cambridge disclosure, suppressed sizes, map + legend + attribution, 4 core pages |
| test_address.py | 11 | — |
| test_gate_review.py | 10 | reviewer name on report; checklist stays internal |
| test_screening.py | 5 | — |

## Blockers (need a person)

1. **Professional review** of `PROFESSIONAL_REVIEW.md`. The minimum for Newton is A1–A4, A8, B1, C1, D1 (Newton
   rows) and E1. Then record approval in the rulesets.
2. **Newton zoning reuse confirmation** from City of Newton GIS. No email has been sent.
3. **Sample review.** Three samples need approval with `buildcheck.review record`.
4. **Owner decisions:** delivery promise (proposed: 2 business days), refund policy, terms and privacy drafts
   (counsel), price ($79 vs up to $129).
5. **Cambridge local rules**, or launch Newton only.

## Remaining tasks (in order)

1. Apply professional-review corrections; re-render samples; record reviews.
2. Delivery step: render the final PDF after approval, store it privately, and have the operator email it
   manually. Use the stored order email; no automated email without approval.
3. Payment in processor test mode with a verified webhook. Live payments and deployment need owner approval.
4. Larger-ADU pathways (1,200 / 1,500) once reconciled, then Cambridge.

## Source limitations

- The statewide parcel layer times out on attribute queries; spatial queries only.
- The MassGIS locator fuzzy-matches (e.g. "33 Schol St" → School St); BuildCheck shows the suggestions to
  the customer but never substitutes them.
- Newton zoning publishes no edit date, so its vintage is unknown. Newton's FEMA layer withholds geometry, so the
  statewide NFHL is used instead.
- Assessor areas are not regulatory GFA. Assessor and mapped lot areas can differ (22 Lake Ave: +8.4%).
- mass.gov, newtonma.gov, cambridgema.gov and Cornell LII block automated reads. This sprint's regulatory
  findings were relayed by the owner and are recorded as such; access was not circumvented.

## Environment notes

- Code lives in `buildcheck/`. The NestKit app in the same repository was not touched.
- Cost: $0. No services purchased.
