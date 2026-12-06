# BuildCheck project status

_Last updated 2026-12-06. Branch `claude/tender-faraday-grnflq`._

## Summary

The research engine, rule pathways, review workflow, release gate, interpretation layer and a local-only
storefront prototype are built and tested (106 tests, all offline). Three sample reports for real properties
have been regenerated and packaged for external QA.

**Commercial release gate: BLOCKED for both markets (by design).** Current reasons:

| Check | Newton | Cambridge |
|---|---|---|
| Data reuse verified for every source used | **No**: Newton zoning layer is `pending` | Yes (MassGIS owner-verified; Cambridge PDDL) |
| State ruleset approved | **No**: `source_supported_unreconciled` | **No** |
| Municipal ruleset approved | **No**: `source_supported_unreconciled` | **No**: `not_configured` |
| 3 sample reports approved in review | **No**: 0 of 3 | **No**: 0 of 3 |

Nothing has been purchased, deployed, emailed or charged. The storefront binds to 127.0.0.1 and payments are
simulated.

## How to run

```bash
cd buildcheck
pip install -r requirements.txt                 # requests, Jinja2, shapely, numpy, pytest
python -m pytest -q                             # offline: replays recorded live responses
python -m buildcheck.cli "96 Olde Field Rd" Newton --project-type detached --proposed 750 --out out --pdf
python -c "from buildcheck import gate; g=gate.check_release('Newton'); print(g.allowed, g.reasons)"
python -m buildcheck.review checklist           # reviewer checklist
python -m buildcheck.review record samples/22-lake-ave-newton.json --reviewer "Name" --minutes 14 \
    --checked all --decision approved           # or changes_requested --correction ... --unresolved ...
python -m buildcheck.review summary             # review time, corrections, open issues
python -m buildcheck.storefront serve           # http://127.0.0.1:8079 (gate enforced)
BUILDCHECK_STOREFRONT_TEST_MODE=1 python -m buildcheck.storefront serve   # gate bypassed, labelled TEST
python3 scripts/build_review_bundle.py          # QA zip -> review_bundle/
bash scripts/record_fixtures.sh                 # re-record live fixtures (network needed)
```
CLI exit codes: 0 draft produced · 2 input rejected or unsupported town · 3 source unavailable · 4 parcel
ambiguous or not found · 5 incomplete.

## Completed this sprint (2026-12-05/06)

| Item | What was done |
|---|---|
| 1. Registry | `sources.json` rewritten: each source has `commercial_reuse` (verified / pending / not_applicable), basis, evidence, verifier, required attribution and disclaimer. MassGIS layers carry the owner-verified attribution "Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services". Cambridge zoning: PDDL v1.0 (metadata modified 2026-10-05, relayed). Cambridge overlays, historic districts, NCDs and landmarks: PDDL in portal catalog metadata, checked individually. Newton zoning: `pending` (contact gisinfo@newtonma.gov). Reports show reuse terms and attribution per source. |
| 2. Rule schema | Versioned JSON rulesets (`rules/ma_state.json`, `newton.json`, `cambridge.json`) validated on load: every condition/requirement must cite a registered source; release requires status `approved` plus a named reviewer. Statuses: draft, not_configured, source_supported_unreconciled, reviewed, approved, retired. State: lesser of 900 sq ft / 50% of regulatory GFA; owner-occupancy and parking restricted; floodplain/aquifer special-permit exception triggered by mapped overlays. Newton Sec. 6.7.1: standard (lesser of 1,000 / 50%), conditional 1,200 (internal and detached; qualifying conditions not encoded), special permit 1,500 (detached); no extra parking; short-term rental restricted; lawful occupancy, height/setbacks, historic. Cambridge: deliberately `not_configured`; pre-reform accessory apartment rules are not used. Every pathway's determination is `not_determined`. |
| 3. Tests | Newton pathways (each pathway, 50% binding, above-all, project-type coverage), missing GFA, assessor GFA indicative only, unknown lawful occupancy, historic district trigger, floodplain trigger. |
| 4. Overlays | Statewide FEMA NFHL (returns geometry, replaces Newton's geometry-less FEMA layer) and MassDEP Zone II for both towns. Cambridge zoning overlays, local historic districts, NCDs and landmarks via Socrata. 96 Olde Field Rd: 89% AE + 11% AE floodway. |
| 5-6. Interpretation | `buildcheck/interpret.py`. Evidence JSON (facts, issues, pathways, rule conditions, requirements, missing items, next steps, each with a stable id) in; `summary_points`, `questions_for_municipality`, `caveats` out, each item citing evidence ids. Validator rejects unknown/missing citations, any number not in the cited evidence, requirement statements without rule support, eligibility/approval/outcome language and URLs. Deterministic `TemplateProvider` is the default; `CallableProvider` accepts any backend and falls back to the template (with reasons recorded) on error or failed validation. No SDK, API key or API cost. |
| 7. Review bundle | `scripts/build_review_bundle.py` builds `review_bundle/buildcheck-review-bundle-<date>.zip`: 3 samples (HTML/PDF/JSON), per-sample request ledgers (CSV), sources.json, rulesets, STATUS.md, reviewer README and review form. The build fails if owner, mailing, valuation or sale fields or personal email addresses are found. Parcel valuation fields are no longer requested at all (data minimisation; fixtures re-recorded live 2026-12-06). |
| 8. Review workflow | `buildcheck/review.py` records reviewer, minutes (target 15), 9-item checklist, corrections, unresolved issues and decision to `reviews/reviews.jsonl`, writes the review block into the report and re-renders it. Approval requires every checklist item, no unresolved items and a `draft_pending_review` report. Latest review per report wins. |
| 9. Storefront | `buildcheck/storefront.py` (stdlib WSGI + Jinja2 + SQLite): landing page with $79 price, market status, sample previews, address intake with project type and sizes, supported-market check, gate check at intake and again at payment, order status page, idempotent mock checkout, operator CLI to advance orders. No analytics, scripts, emails or payment provider; logs omit query strings and order ids. |
| 10. Release gate | `buildcheck/gate.py`. Fail-closed: supported market, every required source `verified`, state and municipal rulesets approved, at least 3 approved sample reviews. Any configuration error blocks. |

## Sample reports (real properties, drafts pending review)

ADU sizes are hypothetical scenario inputs. Principal GFA is left out or taken from the assessor record and
labelled as such. No measurements were invented. Regenerated 2026-12-06 from responses recorded that day.

| Property | Official zoning | Notable findings |
|---|---|---|
| 96 Olde Field Rd, Newton (single-family, 1945), detached 750 sq ft | SR3 (100%) | FEMA AE 89% + AE floodway 11%: state flood/aquifer exception triggered. No GFA, so share-based limits unknown; within Newton's 1,200 and 1,500 sq ft figures (comparison only). |
| 22 Lake Ave, Newton (single-family, 1929), internal 600 sq ft | SR1 (100%) | Auburndale Local Historic District (100%): historic condition triggered. Assessor GFA, so indicative only. |
| 90 Gore St, Cambridge (single-family, 1840), attached 900 sq ft | C-1 (100%) | No mapped overlays, flood zones or Zone II. Only the state pathway is shown; Cambridge local rules not configured. |

## Test results

`python -m pytest -q`: **106 passed** (2026-12-06), all offline.

| File | Tests | Covers |
|---|---|---|
| test_engine.py | 29 | resolution, failures, staleness, inputs, conflicts, multi-parcel, rendering |
| test_rulesets.py | 21 | schema validation, Newton pathways, missing GFA, lawful occupancy, historic, floodplain, Cambridge |
| test_interpret.py | 19 | evidence ids, template validity on 6 real properties, invented numbers, uncited requirements, banned language, fallback |
| test_address.py | 11 | parsing, village codes, municipality gate |
| test_storefront.py | 11 | gate blocking, input validation, idempotent mock payment, gate recheck, test mode, path whitelist, log redaction, local bind |
| test_gate_review.py | 10 | fail-closed gate, approval rules, latest review wins |
| test_screening.py | 5 | handoff screen |

Fixtures: `tests/fixtures/http` (604 KB), real responses recorded 2026-12-06. Three resolver branches use
small synthetic stubs, labelled in `tests/test_engine.py`.

## Blockers (need a person)

1. **Newton zoning reuse confirmation.** Ask City of Newton GIS (gisinfo@newtonma.gov) whether the Zoning
   MapServer layers may be used in a paid report, and on what attribution terms. I have not sent any email.
   Record the answer in `sources.json` (`newton_zoning`). Until then Newton stays blocked.
2. **Ruleset reconciliation.** A qualified reviewer must check `rules/ma_state.json` and `rules/newton.json`
   against the complete current 760 CMR 71.00 and Newton Sec. 6.7.1 (including the 1,200/1,500 sq ft
   qualifying conditions and which districts count as single-family residential zoning districts), then set
   `status: approved`, `approved_for_release: true` and `verification.reviewed_by`.
3. **Cambridge local rules.** Needs current post-reform Cambridge ADU provisions before Cambridge can open.
   Alternative: launch Newton only.
4. **Sample review.** Three samples must be approved with `buildcheck.review record`. The QA bundle is ready.
5. **AI provider decision (optional).** The template is sufficient for the validation experiment. A
   model-backed provider needs an API key and a spending decision; it plugs into `CallableProvider` and is
   validated the same way.

## Remaining tasks (in order)

1. Resolve blockers 1, 2 and 4 (Newton-only launch is the fastest path to a paid test).
2. Incorporate QA corrections; re-render; record reviews.
3. Delivery: render the final PDF only after approval; private storage; manual email by the operator
   (no automated email without approval).
4. Payment: Stripe Checkout in **test mode**, verified webhook and the existing idempotent order model.
   Live payments and public deployment need owner approval.
5. Cambridge ruleset once current provisions are available.

## Source limitations found

- **Attribute queries time out** on the statewide parcel layer; spatial queries only.
- **The locator fuzzy-matches** ("33 Schol St" → School St; "1 Main St, Newton" → Watertown); only exact,
  same-town matches are accepted.
- **Newton UNITS = 0** for single-family homes, so units are reported unknown.
- **Newton zoning has no vintage** (no edit date; `LastEdit` null).
- **Newton's FEMA layer withholds geometry**; the statewide NFHL is used instead.
- **Cambridge `rowsUpdatedAt`** may not reflect real edits; base zoning shows `license: null` in Socrata
  although PDDL is reported in Cambridge GIS metadata.
- **Assessor areas** are not regulatory GFA; `Shape__Area` (Web Mercator) is never used.
- **Bot protection** on mass.gov, newtonma.gov and cambridgema.gov blocks automated reads of rule text and
  licence pages; not circumvented.

## Environment notes

- Personal cloud environment "event-nest-mvp (BuildCheck)" allows only the MassGIS/ArcGIS, Newton,
  Cambridge, mass.gov and Census geocoder hosts. Cost: $0.
- Code lives in `buildcheck/`; the NestKit app in the same repository was not touched.
