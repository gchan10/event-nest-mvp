# BuildCheck engineering review

_Generated {{GENERATED}}. Engine version {{ENGINE}}. All measurements below were taken in this session's cloud
development container. Nothing is estimated unless it is labelled **ASSUMPTION**._

Source code is in `source/` (the `buildcheck/` package, templates, PDF script and package scripts) and `tests/`.
See `ARCHITECTURE.md` for the module map, `README.md` for the original brief and `STATUS.md` for the sprint log.

## 1. Test results

{{TEST_SUMMARY}}

Full verbose output: `test_results.txt`. Coverage: `coverage.txt` (summary below).

### What the tests are based on

| Kind | Tests | What it means |
|---|---|---|
| **Recorded-live replay** | Most engine tests (`test_engine.py`), the three sample addresses plus others (102 Gore St, 7 Springfield St, 246 Walnut St, 1 Main St, the misspelt "33 Schol St"), parcel and zoning | Responses were recorded from the real public endpoints on 2026-12-06 and are replayed byte-for-byte (`tests/fixtures/http/`, 604 KB). They prove the logic on real data **as it was that day**. They do not detect upstream schema or data drift |
| **Artificial (stubbed)** | `SyntheticBranches` (3 tests: two parcels at one point, assessor address mismatch, parcel in another town); failure tests (simulated `ConnectionError`, `SourceError`, ArcGIS error body, replay miss) | Hand-built responses covering branches the real data does not exercise |
| **Pure logic** | `test_address.py`, `test_screening.py`, `test_rulesets.py` (schema rejection cases, evaluator outcomes, size arithmetic), `test_interpret.py` (validator rejects uncited points, invented numbers, banned words, foreign URLs) | No network involved |
| **Storefront** | `test_storefront.py` (11): gate refusal, unsupported/excluded markets, validation, idempotent mock payment, test-mode labelling, CSP header, log redaction | In-process WSGI calls; no browser |
| **Gate and review** | `test_gate_review.py` (10): fail-closed behaviour, approval requires reviewer, review recording | Uses temporary files |

### Coverage

```
{{COVERAGE}}
```

### Coverage gaps that matter
- `cli.py` 0%: the command used to generate every report has no test. It was exercised manually for the samples.
- `report.py` 55%: PDF rendering is not tested (it needs Node and Playwright).
- `review.py` 67%: the CLI entry point is not tested; the recording function is.
- No live smoke test: nothing detects when an upstream layer renames a field or changes its schema. Each such change would degrade facts to "unknown" silently (or raise `SourceError`, depending on where it occurs).
- No property-based or fuzz testing of address normalisation.

## 2. Measured performance (no estimates)

Method: `scripts/qa_benchmark.py` (included). **Replay** runs the engine and HTML rendering against the recorded
responses (no network). **PDF** renders the HTML with headless Chromium. **Live** runs make the real requests to
the public endpoints. Live runs are few (n=2 per sample) because they load public services; treat them as
indicative, not as a latency distribution.

{{BENCHMARK_TABLE}}

Raw data, including per-request timings: `benchmark.json`.

Observations:
- Report generation time is dominated by the public endpoints, not BuildCheck code.
- The slowest observed live run was 90 Gore St at 18.67 s: two Cambridge Socrata requests took 10.2 s and 5.9 s. The same requests took under 1 s in the other run.
- MassDEP Zone II took 2.7 s in one Newton run.
- The PDF render takes under 1 s after the browser launches.

### External API calls per report (measured)

{{REQUESTS_TABLE}}

No API keys are used. None of these services charges per request. Published rate limits were not found for any of
them (see `03_DATA_SOURCES`, item D4).

## 3. Costs

### Measured
- **Spending to date: $0.** No services were purchased; no paid APIs are used.
- **Marginal data cost per report: $0** (free public endpoints, measured: 9 or 11 requests per report).
- **Compute per report:** under 0.1 s of CPU for the engine and HTML, plus under 1 s for the PDF, on the development container.

### Not measured: ASSUMPTIONS to be confirmed by the owner
| Item | ASSUMPTION | Basis |
|---|---|---|
| Card processing | about 2.9% + $0.30 per charge, so about **$2.59 on $79** | Typical published US online card pricing; confirm the provider's current rates |
| Hosting (small VM or PaaS) | about $5-25 per month | Typical entry pricing; no provider chosen |
| Domain | about $10-20 per year | Typical |
| Transactional email | $0-20 per month at pilot volume | Many providers have free tiers |
| **Reviewer time per report** | **Unknown. No review has been performed**, so there is no measurement. Planning figure: 20-40 minutes per report | The review CLI records minutes, so the first reviews will measure this |
| Reviewer cost per report | At an assumed $50/hour: about $17-33 | Hypothetical rate |
| **Professional regulatory review** (R1-R3 in `02_REGULATORY_REVIEW`) | One-off; could plausibly run from several hundred to a few thousand dollars per jurisdiction | No quote obtained. This is the largest unknown launch cost |
| Errors-and-omissions insurance | Unknown | Owner to decide whether it is needed |

Implied unit economics at $79 (all ASSUMPTIONS): $79 − $2.59 processing − $17-33 review time ≈ $43-59 contribution
before refunds, hosting and acquisition. Customer acquisition cost is entirely unknown.

## 4. Review workflow

1. The engine produces a report with status `draft_pending_review` and a DRAFT banner (or `not_found`, `ambiguous`, `source_unavailable` or `rejected`, with no property facts, if the address, parcel or a core source fails).
2. A reviewer works through the 9-item checklist embedded in every report (`review.checklist` in the JSON):
   - parcel match
   - zoning and overlays against the adopted map
   - rule pathways against current text
   - no eligibility language
   - summary support
   - facts sourced (spot-check 3 or more)
   - customer inputs
   - privacy
   - time recorded
3. The reviewer records the result:
   ```
   python -m buildcheck.review record samples/<id>.json --reviewer "Name" --minutes 25 \
       --checked all --decision approved|approved_with_corrections|rejected \
       [--correction "..."] [--unresolved "..."] [--notes "..."]
   ```
   This appends to `reviews/reviews.jsonl` and re-renders the HTML. The approved banner replaces DRAFT.
4. `python -m buildcheck.review summary` shows counts and median minutes. The gate needs 3 approved reviews.
5. **Manual steps:** re-run the PDF render after review (the review CLI re-renders HTML only); deliver the report (there is no delivery automation and no email); advance the storefront order status (`python -m buildcheck.storefront advance <order_id> delivered`).

Current state: **0 reviews recorded.** `reviews/` is empty.

## 5. Failure modes and recovery

| Failure | Engine behaviour | Recovery |
|---|---|---|
| Geocoder finds no exact same-town point | Status `not_found`, issue `PARCEL_NOT_FOUND`; no guess | Ask the customer to confirm the address. The reviewer can look it up manually; there is no manual-parcel override in code |
| Several parcels or address mismatch | Status `ambiguous`, issue `PARCEL_AMBIGUOUS` | Same as above; often condos |
| Core source unreachable or error body | Status `source_unavailable`, issue `SOURCE_UNAVAILABLE` with the error kind; fetcher retries 3 times with a 30 s timeout | Re-run later |
| Overlay source unreachable | Report continues; an issue states which layer is missing | Re-run or review manually |
| Upstream field rename | The fact becomes `unknown`, or a `SourceError` is raised | **Not detected automatically**. Add a live smoke test |
| Slow Socrata (10 s or more observed) | Waits up to 30 s per attempt | None needed; consider caching metadata |
| Invalid ruleset JSON | Load fails and no report is produced (fail-closed) | Fix the ruleset; tests catch schema errors |
| Node or Playwright missing | HTML and JSON written; PDF fails | Install Node and Playwright |
| Storefront DB loss | Orders lost (local SQLite) | Not production-ready; managed storage needed |

## 6. Known bugs and technical debt

| # | Item | Severity |
|---|---|---|
| B1 | Customer-facing text exposes internal codes and jargon: ruleset IDs, `source_supported_unreconciled`, issue codes in brackets, "Reviewer must verify", "mass.gov refuses automated access" | High (product) |
| B2 | Flood wording: "AE 89%" and "AE FLOODWAY 11%" are listed separately, so the report never says the whole parcel is in the Special Flood Hazard Area or explains what a floodway means | High (product) |
| B3 | Size comparisons are shown for Newton 1,200 and 1,500 sq ft pathways whose qualifying conditions are not encoded ("within the 1,500 sq ft figure") | High (misleading) |
| B4 | The `RULESET_UNRECONCILED_<id>` issue code is reused for `not_configured` (Cambridge) | Low |
| B5 | The summary's zoning point carries the zoning vintage note inline, so it reads awkwardly | Low |
| B6 | `report_id` is derived from the generation time, so a regenerated report gets a new ID | Low |
| B7 | The HTML request ledger does not show whether a response was replayed. The JSON ledger has the `replayed` flag | Low |
| B8 | The local projection reads about 0.6% below State Plane for areas (shares unaffected). Displayed mapped areas are slightly low | Low |
| B9 | `screening.py` duplicates the state size rule in the ruleset | Medium (drift risk) |
| B10 | Mapped vs assessor lot-area differences (e.g. +8.4% at 22 Lake Ave) are not flagged | Medium |
| B11 | The 90 Gore St geocoder Subaddress "#1" (a possible second unit) is not surfaced | Medium |
| B12 | The address is not resolved before payment (storefront) | High (refund risk) |
| B13 | No CSRF token or rate limiting in the storefront | High before exposure |
| B14 | The PDF depends on Node and Playwright alongside Python | Low |
| B15 | No live drift test (see section 1) | Medium |
| B16 | No maps in reports | Medium (product) |

None of these were fixed for this package. The user instructed no feature development, and the reports are
provided unedited.
