# BuildCheck: independent QA and commercial readiness package

_Built {{GENERATED}} from branch `claude/tender-faraday-grnflq`, commit `{{COMMIT}}`, engine v{{ENGINE}}._

**What BuildCheck is:** a planned $79 public-record research report for homeowners considering an accessory
dwelling unit (ADU) in Newton or Cambridge, Massachusetts. It resolves the parcel and reports the official zoning
district, overlays (flood, historic, water supply), assessor facts, the state and local ADU rule pathways (with
citations) and the questions a homeowner should take to the city. It never states eligibility.

**What this package is for:** an independent reviewer (ChatGPT) can check the reports, rules, data sources,
evidence and commercial readiness **without access to the repository**. Everything needed is in this archive. A
single-file version of all the review documents is `BuildCheck_QA_Review.md`.

## Status at a glance

| Area | Status |
|---|---|
| Commercial release gate | **CLOSED** for Newton, Cambridge and everywhere else (verified live at build time) |
| Payments | **Not active.** Mock checkout only; no payment provider connected |
| Deployment | **None.** Local prototype on 127.0.0.1 only |
| Rulesets | **None approved.** State and Newton: `source_supported_unreconciled`. Cambridge: `not_configured` |
| Data reuse | MassGIS and Cambridge: verified (largely owner-relayed evidence). **Newton zoning: pending** |
| Human reviews recorded | **0 of 3** required |
| Tests | {{TESTS}} |
| Spending to date | $0 |

## Top blockers (detail in 07)
1. **Professional review** of state and Newton rules, including the district-classification question (R1-R3).
2. **Newton GIS commercial-reuse permission** (owner to request; nothing has been sent).
3. **Customer-facing report copy:** internal jargon; floodway under-explained; misleading size comparisons for unencoded pathways.
4. **Cambridge has no local rules.** It should not launch without research.
5. **Storefront gaps:** no address check before payment, no email capture, no legal pages, mock payment only.

## Folder structure

| Folder | Contents | Start with |
|---|---|---|
| `01_SAMPLE_REPORTS/` | Unedited PDF, HTML and JSON reports for 96 Olde Field Rd (flood), 22 Lake Ave (historic) and 90 Gore St (Cambridge standard) | `README.md` (which inputs are hypothetical) |
| `02_REGULATORY_REVIEW/` | Every rule assertion with sources, sections, status and open questions; verification matrix (md + csv); ruleset JSON files; the evaluation code | `REGULATORY_REVIEW.md` |
| `03_DATA_SOURCES/` | Source registry (`sources.json`) and licensing, currency and accuracy review | `DATA_SOURCE_REVIEW.md` |
| `04_EVIDENCE_LEDGERS/` | Per-sample fact ledgers (md + csv), the raw API responses used, a standalone script that recomputes the overlaps, and its output | `README.md` |
| `05_STOREFRONT/` | 20 screenshots (10 states × desktop and mobile), exact customer copy, review of simulated and missing pieces | `STOREFRONT_REVIEW.md` |
| `06_ENGINEERING/` | README, STATUS, architecture, engineering review (tests, coverage, measured timings, API calls, costs, workflow, failure modes, bugs), full source and tests | `ENGINEERING_REVIEW.md` |
| `07_COMMERCIAL_READINESS/` | Gate status, categorised blockers, Newton vs Cambridge, minimum path to the first order, effort, costs, risks | `COMMERCIAL_READINESS.md` |

## Suggested review order
1. **Read one report as a customer would:** `01_SAMPLE_REPORTS/96-olde-field-rd-newton.pdf`, then `22-lake-ave-newton.pdf` and `90-gore-st-cambridge.pdf`. Judge clarity and value before reading anything else.
2. **`07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md`:** BuildCheck's own critical assessment. Check whether you agree.
3. **`02_REGULATORY_REVIEW/REGULATORY_REVIEW.md`:** reconcile each rule in the matrix against the primary sources (BuildCheck cannot open mass.gov or newtonma.gov; they refuse automated clients). Answer the unresolved questions in section 8 where you can.
4. **`03_DATA_SOURCES/DATA_SOURCE_REVIEW.md`:** confirm the licensing evidence, especially items marked OWNER-RELAYED, and the Newton permission question.
5. **`04_EVIDENCE_LEDGERS/`:** spot-check the flood overlap, historic intersection, zoning and parcel matching against the raw responses. Optionally run `reproduce_findings.py`.
6. **`05_STOREFRONT/`:** check the purchase flow and copy for misleading claims.
7. **`06_ENGINEERING/ENGINEERING_REVIEW.md`:** test basis, measured performance, known bugs.

## How evidence is labelled
- **BC-VERIFIED / BC-OBSERVED:** BuildCheck saw it directly in a live response or metadata.
- **OWNER-RELAYED / RELAYED:** reported by the owner from earlier ChatGPT research. Not independently confirmed by BuildCheck.
- **BC-BACKGROUND:** an unverified lead from BuildCheck's general knowledge.
- **ASSUMPTION:** a planning figure, not a measurement.
- Measurements (timings, request counts, coverage) come from runs in this session; raw data is included.

## What is deliberately excluded
- Credentials, API keys and environment files (none are used by BuildCheck).
- The unrelated NestKit application in the same repository.
- Third-party dependencies (`requirements.txt` lists them).
- Personal information: owner names, mailing addresses, valuations and sale data are never requested from the parcel service. The archive was scanned for them before packaging. The only contact address included is the public `gisinfo@newtonma.gov` address, named as the place to request Newton permission.
- Test fixture recordings beyond those used by the three samples (the raw responses for the samples are in 04).

## Questions BuildCheck would most like the reviewer to answer
1. Is each rule in the verification matrix correct, with its exact section and effective date?
2. Which Newton zoning districts (and Cambridge, if pursued) are "single-family residential zoning districts" under 760 CMR 71.00?
3. What are Newton's qualifying conditions for the 1,200 sq ft and 1,500 sq ft pathways?
4. Is the MassGIS, Cambridge and Newton reuse evidence sufficient for a paid product?
5. Would a homeowner pay $79 for these reports? If not, what is the smallest change that would make them worth it?
