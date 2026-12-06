# BuildCheck QA review: consolidated document

_Built 2026-12-06 00:28 UTC, commit `df53947`. This file contains every review document from `BuildCheck_Independent_QA_Package.zip` in one place. The archive also holds the sample PDFs, HTML and JSON, raw API responses, ruleset files, screenshots, source code and CSV files referred to below. Headings are demoted one level._

## Contents

1. `00_START_HERE.md`
2. `01_SAMPLE_REPORTS/README.md`
3. `07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md`
4. `02_REGULATORY_REVIEW/REGULATORY_REVIEW.md`
5. `03_DATA_SOURCES/DATA_SOURCE_REVIEW.md`
6. `04_EVIDENCE_LEDGERS/README.md`
7. `04_EVIDENCE_LEDGERS/96-olde-field-rd-newton_evidence.md`
8. `04_EVIDENCE_LEDGERS/22-lake-ave-newton_evidence.md`
9. `04_EVIDENCE_LEDGERS/90-gore-st-cambridge_evidence.md`
10. `05_STOREFRONT/STOREFRONT_REVIEW.md`
11. `05_STOREFRONT/STOREFRONT_COPY.md`
12. `06_ENGINEERING/ARCHITECTURE.md`
13. `06_ENGINEERING/ENGINEERING_REVIEW.md`

---

<!-- file: 00_START_HERE.md -->

## BuildCheck: independent QA and commercial readiness package

_Built 2026-12-06 00:28 UTC from branch `claude/tender-faraday-grnflq`, commit `df53947`, engine v0.2.0._

**What BuildCheck is:** a planned $79 public-record research report for homeowners considering an accessory
dwelling unit (ADU) in Newton or Cambridge, Massachusetts. It resolves the parcel and reports the official zoning
district, overlays (flood, historic, water supply), assessor facts, the state and local ADU rule pathways (with
citations) and the questions a homeowner should take to the city. It never states eligibility.

**What this package is for:** an independent reviewer (ChatGPT) can check the reports, rules, data sources,
evidence and commercial readiness **without access to the repository**. Everything needed is in this archive. A
single-file version of all the review documents is `BuildCheck_QA_Review.md`.

### Status at a glance

| Area | Status |
|---|---|
| Commercial release gate | **CLOSED** for Newton, Cambridge and everywhere else (verified live at build time) |
| Payments | **Not active.** Mock checkout only; no payment provider connected |
| Deployment | **None.** Local prototype on 127.0.0.1 only |
| Rulesets | **None approved.** State and Newton: `source_supported_unreconciled`. Cambridge: `not_configured` |
| Data reuse | MassGIS and Cambridge: verified (largely owner-relayed evidence). **Newton zoning: pending** |
| Human reviews recorded | **0 of 3** required |
| Tests | 106 passed in 1.20s; line coverage 88% |
| Spending to date | $0 |

### Top blockers (detail in 07)
1. **Professional review** of state and Newton rules, including the district-classification question (R1-R3).
2. **Newton GIS commercial-reuse permission** (owner to request; nothing has been sent).
3. **Customer-facing report copy:** internal jargon; floodway under-explained; misleading size comparisons for unencoded pathways.
4. **Cambridge has no local rules.** It should not launch without research.
5. **Storefront gaps:** no address check before payment, no email capture, no legal pages, mock payment only.

### Folder structure

| Folder | Contents | Start with |
|---|---|---|
| `01_SAMPLE_REPORTS/` | Unedited PDF, HTML and JSON reports for 96 Olde Field Rd (flood), 22 Lake Ave (historic) and 90 Gore St (Cambridge standard) | `README.md` (which inputs are hypothetical) |
| `02_REGULATORY_REVIEW/` | Every rule assertion with sources, sections, status and open questions; verification matrix (md + csv); ruleset JSON files; the evaluation code | `REGULATORY_REVIEW.md` |
| `03_DATA_SOURCES/` | Source registry (`sources.json`) and licensing, currency and accuracy review | `DATA_SOURCE_REVIEW.md` |
| `04_EVIDENCE_LEDGERS/` | Per-sample fact ledgers (md + csv), the raw API responses used, a standalone script that recomputes the overlaps, and its output | `README.md` |
| `05_STOREFRONT/` | 20 screenshots (10 states × desktop and mobile), exact customer copy, review of simulated and missing pieces | `STOREFRONT_REVIEW.md` |
| `06_ENGINEERING/` | README, STATUS, architecture, engineering review (tests, coverage, measured timings, API calls, costs, workflow, failure modes, bugs), full source and tests | `ENGINEERING_REVIEW.md` |
| `07_COMMERCIAL_READINESS/` | Gate status, categorised blockers, Newton vs Cambridge, minimum path to the first order, effort, costs, risks | `COMMERCIAL_READINESS.md` |

### Suggested review order
1. **Read one report as a customer would:** `01_SAMPLE_REPORTS/96-olde-field-rd-newton.pdf`, then `22-lake-ave-newton.pdf` and `90-gore-st-cambridge.pdf`. Judge clarity and value before reading anything else.
2. **`07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md`:** BuildCheck's own critical assessment. Check whether you agree.
3. **`02_REGULATORY_REVIEW/REGULATORY_REVIEW.md`:** reconcile each rule in the matrix against the primary sources (BuildCheck cannot open mass.gov or newtonma.gov; they refuse automated clients). Answer the unresolved questions in section 8 where you can.
4. **`03_DATA_SOURCES/DATA_SOURCE_REVIEW.md`:** confirm the licensing evidence, especially items marked OWNER-RELAYED, and the Newton permission question.
5. **`04_EVIDENCE_LEDGERS/`:** spot-check the flood overlap, historic intersection, zoning and parcel matching against the raw responses. Optionally run `reproduce_findings.py`.
6. **`05_STOREFRONT/`:** check the purchase flow and copy for misleading claims.
7. **`06_ENGINEERING/ENGINEERING_REVIEW.md`:** test basis, measured performance, known bugs.

### How evidence is labelled
- **BC-VERIFIED / BC-OBSERVED:** BuildCheck saw it directly in a live response or metadata.
- **OWNER-RELAYED / RELAYED:** reported by the owner from earlier ChatGPT research. Not independently confirmed by BuildCheck.
- **BC-BACKGROUND:** an unverified lead from BuildCheck's general knowledge.
- **ASSUMPTION:** a planning figure, not a measurement.
- Measurements (timings, request counts, coverage) come from runs in this session; raw data is included.

### What is deliberately excluded
- Credentials, API keys and environment files (none are used by BuildCheck).
- The unrelated NestKit application in the same repository.
- Third-party dependencies (`requirements.txt` lists them).
- Personal information: owner names, mailing addresses, valuations and sale data are never requested from the parcel service. The archive was scanned for them before packaging. The only contact address included is the public `gisinfo@newtonma.gov` address, named as the place to request Newton permission.
- Test fixture recordings beyond those used by the three samples (the raw responses for the samples are in 04).

### Questions BuildCheck would most like the reviewer to answer
1. Is each rule in the verification matrix correct, with its exact section and effective date?
2. Which Newton zoning districts (and Cambridge, if pursued) are "single-family residential zoning districts" under 760 CMR 71.00?
3. What are Newton's qualifying conditions for the 1,200 sq ft and 1,500 sq ft pathways?
4. Is the MassGIS, Cambridge and Newton reuse evidence sufficient for a paid product?
5. Would a homeowner pay $79 for these reports? If not, what is the smallest change that would make them worth it?


---

<!-- file: 01_SAMPLE_REPORTS/README.md -->

## 01 Sample reports: read me first

These are the **actual current outputs** of the BuildCheck engine (v0.2.0) for three real residential
properties. They have **not** been edited, improved or selected for this review. Each report exists in three forms:

- `*.pdf`: what a customer would receive.
- `*.html`: the same content; links are clickable.
- `*.json`: the complete structured output: every fact with its source query, retrieval time and record ID;
  rule pathways; the interpretation layer's cited summary; the request ledger; and the source registry entries used.

All three were generated on 2026-12-06T00:05:38+00:00, 2026-12-06T00:05:39+00:00, 2026-12-06T00:05:40+00:00 by replaying responses recorded from the live public sources that
day. Running the engine live gives the same output while the sources are unchanged; see
`06_ENGINEERING/benchmark.json` for live runs.

### What is real and what is hypothetical

| Element | Real property record? | Notes |
|---|---|---|
| Address, parcel, assessor facts, zoning district, overlays, flood zones | **Yes**: public records, cited per fact | See `04_EVIDENCE_LEDGERS/` |
| **Project type** | **No: hypothetical** | Chosen by BuildCheck to exercise different pathways |
| **Proposed ADU size** | **No: hypothetical** | Chosen by BuildCheck |
| **Principal dwelling GFA** | **No: copied from assessor fields by BuildCheck** and labelled `assessor_record` | 22 Lake Ave used assessor RES_AREA (2,364); 90 Gore St used assessor BLD_AREA (2,954). This inconsistency is noted as a QA finding. 96 Olde Field Rd: not supplied |

Exact inputs (from each report's `request` block):

| Sample | Address | Town | Project type (hypothetical) | Proposed sq ft (hypothetical) | Principal GFA (copied from assessor) | GFA provenance label |
|---|---|---|---|---|---|---|
| 96-olde-field-rd-newton | 96 Olde Field Rd | Newton | detached | 750 | — | — |
| 22-lake-ave-newton | 22 Lake Ave | Newton | internal | 600 | 2364 | assessor_record |
| 90-gore-st-cambridge | 90 Gore St | Cambridge | attached | 900 | 2954 | assessor_record |

In the reports, these inputs appear under **"Project as submitted"**. A real customer would supply them. The
reports themselves do not label them as hypothetical, because the template assumes customer-supplied values.

### What each sample demonstrates

| Sample | Key findings | What to scrutinise |
|---|---|---|
| **96 Olde Field Rd, Newton** (detached, 750 sq ft) | Official zoning SR3 (100%; SR2 touches the boundary at about 0%). **FEMA Zone AE: 100% of the parcel is in the Special Flood Hazard Area**, reported as "AE 89%" plus "AE FLOODWAY 11%". The state flood/aquifer special-permit exception is triggered | Whether "89% AE + 11% floodway" communicates that the whole lot is in the SFHA; how the floodway is explained; size comparisons shown "within 1,200 / 1,500" while GFA is unknown and those pathways' conditions are unencoded |
| **22 Lake Ave, Newton** (internal, 600 sq ft) | SR1 (100%). **Auburndale Local Historic District (100%)**. Historic condition triggered. Indicative size results only (assessor area) | Historic district wording and next steps; mapped lot area 12,029 sq ft vs assessor 11,099 sq ft (not flagged in the report) |
| **90 Gore St, Cambridge** (attached, 900 sq ft) | C-1 (100%). No overlays, historic or flood zones. **Cambridge local rules are not configured**, so only the state pathway appears | Whether this report has enough value for a customer; no explanation of what C-1 means; small lot (2,557 sq ft mapped) with no dimensional analysis; geocoder shows a "#1" subaddress (not surfaced) |

### Features not currently supported
- **Maps:** none. Reports contain no map or parcel graphic.
- Dimensional analysis (setbacks, height, lot coverage, FAR).
- Plain-English explanations of district codes.
- Delivery packaging: reports carry a "DRAFT, pending human review" banner until a reviewer approves them via the review CLI, which re-renders the HTML. The PDF must then be re-rendered.


---

<!-- file: 07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md -->

## BuildCheck commercial readiness assessment

_Generated 2026-12-06 00:28 UTC. The release gate was evaluated live by `gate.check_release()` when this package was
built. It is **closed for every market**, and nothing in this package changes that._

### 1. Verdict

**BuildCheck is not ready to take a paid order.** The engineering is sound for a pilot: deterministic, cited,
fail-closed and tested. But the product a customer would receive today does not yet answer the question they
would be paying for ("Can I build an ADU here, and how big?") with enough confidence or clarity to justify $79.

Three gaps decide this:

1. **No reviewed rules.** Every ruleset is unverified, and the central legal question (does this zoning district qualify for state ADU protection?) is flagged "unreviewed" in every report.
2. **No Newton data permission.** Newton is the only market with local rules encoded, and its zoning data reuse is pending.
3. **Customer-facing presentation.** Reports read like an internal audit trail: codes, statuses, "Reviewer must verify". A homeowner is likely to find them confusing.

### 2. Release gate status (live)

**Newton: CLOSED**

| Check | Passed | Detail |
|---|---|---|
| jurisdiction | yes | Newton is a supported market |
| source:ma_parcels | yes | reuse verified for 'Massachusetts Property Tax Parcels (MassGIS Level 3 parcels joined to assessor records)' |
| source:ma_address_locator | yes | reuse verified for 'MassGIS address point geocoder (MASSGIS_POINTS_PRO)' |
| source:ma_nfhl | yes | reuse verified for 'FEMA National Flood Hazard Layer (MassGIS-hosted)' |
| source:ma_zone2 | yes | reuse verified for 'MassDEP Approved Wellhead Protection Areas (Zone II), MassGIS-hosted' |
| source:newton_zoning | **no** | commercial reuse for 'City of Newton Zoning (MapServer layer 5) and overlays' is 'pending', not verified |
| ruleset:MA | **no** | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release |
| ruleset:NEWTON | **no** | NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release |
| sample_reviews | **no** | 0 of 3 required sample reports approved in review |

**Cambridge: CLOSED**

| Check | Passed | Detail |
|---|---|---|
| jurisdiction | yes | Cambridge is a supported market |
| source:ma_parcels | yes | reuse verified for 'Massachusetts Property Tax Parcels (MassGIS Level 3 parcels joined to assessor records)' |
| source:ma_address_locator | yes | reuse verified for 'MassGIS address point geocoder (MASSGIS_POINTS_PRO)' |
| source:ma_nfhl | yes | reuse verified for 'FEMA National Flood Hazard Layer (MassGIS-hosted)' |
| source:ma_zone2 | yes | reuse verified for 'MassDEP Approved Wellhead Protection Areas (Zone II), MassGIS-hosted' |
| source:cambridge_zoning | yes | reuse verified for 'Community Development Department Zoning Districts' |
| source:cambridge_overlays | yes | reuse verified for 'Cambridge Zoning Overlay Districts' |
| source:cambridge_historic | yes | reuse verified for 'Cambridge Historic Districts' |
| source:cambridge_ncd | yes | reuse verified for 'Cambridge Neighborhood Conservation Districts' |
| source:cambridge_landmarks | yes | reuse verified for 'Cambridge Historical Landmarks and Easements' |
| ruleset:MA | **no** | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release |
| ruleset:CAMBRIDGE | **no** | CAMBRIDGE-ADU v2026-12-05.1 is 'not_configured', not approved for release |
| sample_reviews | **no** | 0 of 3 required sample reports approved in review |

**Boston: CLOSED**

| Check | Passed | Detail |
|---|---|---|
| jurisdiction | **no** | Boston is excluded: it zones under its own enabling act (not M.G.L. c.40A), and its ADU regime has not been separately reviewed. |

**Somerville: CLOSED**

| Check | Passed | Detail |
|---|---|---|
| jurisdiction | **no** | municipality 'Somerville' is not supported yet (supported: Newton, Cambridge) |


### 3. Blockers by category

#### Owner decisions and actions
| # | Blocker | Applies to |
|---|---|---|
| O1 | Send the Newton GIS reuse request (gisinfo@newtonma.gov). BuildCheck has not sent any email | Newton |
| O2 | Engage a qualified reviewer (Massachusetts zoning attorney or consultant) for R1-R3 | Both |
| O3 | Decide whether Cambridge is in the launch (it needs rule research) or deferred | Cambridge |
| O4 | Decide whether unencoded Newton pathways (1,200 and 1,500 sq ft) are shown at all (R6) | Newton |
| O5 | Approve terms of sale, refund policy, privacy policy and the disclaimer wording | Both |
| O6 | Choose a payment provider and hosting; approve spending; approve deployment | Both |
| O7 | Define the delivery promise (turnaround time; what happens when a report is "not found" or ambiguous) | Both |
| O8 | Decide whether errors-and-omissions insurance is needed | Both |

#### External permission
| # | Blocker | Status |
|---|---|---|
| P1 | Newton GIS commercial reuse for Zoning MapServer layers 5, 2, 6 and 1 (D1) | **Pending: blocks Newton** |
| P2 | Record the MassGIS policy quotation (D2); confirm no geocoder-specific terms or rate limits (D4) | Low risk; documentation |
| P3 | Cambridge base zoning licence discrepancy (official page PDDL vs Socrata API `license: null`) (D3) | Low risk |

#### Professional review
| # | Blocker |
|---|---|
| PR1 | Reconcile MA-STATE-ADU against 760 CMR 71.00 and G.L. c. 40A; set effective dates; sign off (R1) |
| PR2 | Reconcile NEWTON-ADU against current Sec. 6.7.1, including the conditional and special-permit pathways (R2) |
| PR3 | District classification table: which Newton districts are "single-family residential zoning districts" (R3). **This is the core value of the report** |
| PR4 | Approve or rewrite all engine-level wording (overlay labels, next steps, disclaimers) (R5) |
| PR5 | Floodplain and floodway effect on ADUs (96 Olde Field Rd type cases) and historic district interaction (22 Lake Ave type cases) |

#### Research
| # | Blocker |
|---|---|
| RS1 | Cambridge current ADU provisions after its 2025 reforms (BC-BACKGROUND lead, unverified) |
| RS2 | Newton dimensional standards for ADUs (setbacks, height, lot coverage), at least as a cited summary |
| RS3 | Newton historic review process for ADUs (LHD commission vs demolition delay) |
| RS4 | A replacement for Newton GIS if the permission is refused (option B in `03_DATA_SOURCES`) |

#### Engineering (small; mostly copy and guards)
| # | Blocker | Size (estimate) |
|---|---|---|
| E1 | Customer-safe report copy: hide internal codes and statuses; plain-English district meaning; explain flood and floodway; remove "Reviewer must verify" from customer text | 1-2 days |
| E2 | Resolve the address **before** payment; refuse not-found or ambiguous addresses at intake | 0.5 day |
| E3 | Collect a customer email; terms and refund checkbox | 0.5 day |
| E4 | Stripe Checkout in test mode, then live (after approval), with webhook verification | 1-2 days |
| E5 | CSRF token and rate limiting; production WSGI host and TLS | 1 day |
| E6 | Fulfilment runbook: paid → run CLI → review → PDF → deliver → mark delivered | 0.5 day |
| E7 | Encode the reviewer's district classification table into the Newton ruleset | 0.5 day |
| E8 | Live drift smoke test, run before each order | 0.5 day |

### 4. Fastest path: Newton or Cambridge?

| | Newton | Cambridge |
|---|---|---|
| Data permissions | **Blocked** (P1 pending) | **Clear** (all PDDL, verified) |
| Local rules | Encoded but unverified; 2 of 3 pathways incomplete | **None** |
| Sample value | Higher: local size pathways, historic district and flood findings | Low: state rule only; no explanation of what C-1 means; no dimensional analysis on small lots |
| Professional review scope | State + Newton | State + full Cambridge research |
| Main uncertainty | Whether Newton grants permission (or option C is acceptable) | Rule research scope after the 2025 reforms |

**Recommendation: Newton first, contingent on P1.** Send the Newton permission request now; it costs nothing and
is the critical-path item with the longest external wait. Run professional review (PR1-PR3) in parallel. If Newton
refuses or does not answer, the owner decides between option C (reviewer-verified district from the public map,
which needs a legal view) and switching to Cambridge with the RS1 research. Do not launch Cambridge in its current
state. A report that only restates the state rule is unlikely to be worth $79.

### 5. Minimum work for the first paid order (Newton)

1. P1: Newton permission granted (or option C approved by the owner).
2. PR1-PR3: state and Newton rules reconciled; district classification table; rulesets marked approved with reviewer names.
3. E1, E2, E3: customer-safe copy; address check before payment; email capture.
4. O5: terms, refund policy and privacy policy published.
5. Three reports reviewed and approved through the review CLI (gate requirement), with review minutes recorded.
6. E4 and E5: real checkout and hosting, **only after the owner approves spending and deployment**.
7. E6: manual fulfilment runbook. The owner delivers the PDF by email.

#### Can be deferred past the first order
- Maps and parcel graphics.
- Any language-model presentation layer (the deterministic template is sufficient).
- Cambridge.
- Automatic fulfilment, accounts, analytics dashboards.
- Dimensional analysis (cite the standards and say they were not evaluated), State Plane projection fix, PDF without Node.
- Pricing experiments beyond a single price.

### 6. Effort (ESTIMATES, not measurements)

| Workstream | Estimate | Dependency |
|---|---|---|
| Engineering E1-E8 | about 5-8 working days | None; can start after the owner approves scope |
| Professional review PR1-PR4 | Unknown; depends on the reviewer. Plausibly 1-3 weeks elapsed | O2 |
| Newton permission P1 | Unknown; external | O1 |
| Owner legal pages O5 | 1-2 days with templates plus review | — |
| **Elapsed to first paid order** | **Unlikely to be under 3-4 weeks**, set by P1 and PR1-PR3 rather than engineering | |

### 7. Spending

- **To date: $0** (measured: no purchases, no paid APIs).
- **Launch, one-off (ASSUMPTIONS):** professional regulatory review (largest unknown: several hundred to a few thousand dollars); domain about $10-20 per year; legal page templates $0-200.
- **Running (ASSUMPTIONS):** hosting about $5-25 per month; card processing about $2.59 per $79 order; reviewer time 20-40 minutes per report (not yet measured).

See `06_ENGINEERING/ENGINEERING_REVIEW.md` section 3 for the basis of each figure.

### 8. Critical risks

#### Refund risks
- **"So can I build it?"** Every report ends in "not determined", "needs review", "unknown". A customer who expected an answer will feel the report did not deliver. This is the largest refund risk, and the product cannot remove it by design; it can only set expectations before payment.
- **Address resolves after payment:** a customer pays, then the parcel is "not found" or "ambiguous" (condos, new construction, unusual addresses). Today the order would need a manual refund. Fix: E2.
- **Regulatory GFA is required but most homeowners do not know it.** Without it, every size result is "unknown" or "indicative". The intake form must explain this before payment.
- **Condominiums and two-family homes:** the report flags but cannot resolve them.
- **Stale or wrong data:** Newton assessor data is one fiscal year old; Newton zoning has no published date. A customer who later finds a conflict will ask for a refund.

#### Misunderstanding risks
- **Floodway under-communicated:** 96 Olde Field Rd shows "AE 89%" and "AE FLOODWAY 11%". A homeowner may read "11% floodway" as minor. Floodway restrictions can effectively prohibit new structures in that part of the lot, and the whole parcel is in the SFHA. The report does not say this.
- **Size comparisons read as outcomes:** "within the 1,500 sq ft figure" for a special-permit pathway whose findings are not encoded can be read as "I can build 1,500 sq ft". The report does add "This is a size comparison on..." as a caveat, but the headline comparison comes first.
- **Jargon:** "source_supported_unreconciled", "RULESET_UNRECONCILED", "Status: needs review", "Reviewer must verify". A customer may conclude the report is unfinished. In effect, it is.
- **"Draft" banner** on samples used for marketing.
- **Historic district:** "may need historic commission review" understates that exterior work in a Local Historic District normally requires a certificate before a building permit. That statement itself needs professional confirmation before it is used.
- **Absence findings** ("no overlay found") may be read as clearance, despite the caveat.

#### Value risks
- The free alternative is calling the city planning office, which can answer the district question authoritatively, often at no cost. BuildCheck's value must be speed, clarity and the consolidated checklist, which the current presentation does not deliver.
- Without a reviewed district classification, the report cannot say whether state protections apply. That is the single most valuable statement it could make.
- Without dimensional standards (setbacks, coverage), small-lot owners (90 Gore St: about 2,557 sq ft mapped) get no help with what usually decides feasibility.
- The total addressable volume in two towns is small. The pilot should be treated as a willingness-to-pay test, not a business.
- **Liability perception:** even with disclaimers, a wrong district or rule statement in a paid report is a reputational and possibly legal risk. Professional review exists to manage this.

### 9. Suggested validation experiment (once the minimum work is done)

- Newton only, one price ($79), 10-20 orders, manual fulfilment within a stated turnaround.
- Before payment: show a full sample, state plainly "this report does not tell you whether you will get a permit", and require the GFA explanation to be acknowledged.
- Measure: visits → intake → checkout → paid; refund requests and reasons; review minutes per report; customer follow-up questions.
- Stop or rethink if refunds exceed about 10% or review time makes the unit economics negative. These thresholds are ASSUMPTIONS for the owner to set.


---

<!-- file: 02_REGULATORY_REVIEW/REGULATORY_REVIEW.md -->

## BuildCheck regulatory review package

_Generated 2026-12-06 00:28 UTC from the live configuration on branch `claude/tender-faraday-grnflq`._

This document is self-contained. It lists every regulatory assertion BuildCheck currently makes, where each
came from, how it is evaluated, and what must be checked before any of it can be sold. **No rule in BuildCheck is
approved.** Nothing here should be read as a legal conclusion.

### 1. Provenance labels used in this document

| Label | Meaning |
|---|---|
| **RELAYED** | Provided to BuildCheck by the project owner (relaying ChatGPT research, 2026-12-05). BuildCheck could not open the primary text: mass.gov, newtonma.gov and cambridgema.gov refuse automated requests, and BuildCheck did not try to get around that. |
| **BC-OBSERVED** | Seen directly by BuildCheck in a machine-readable response (API metadata, GIS attributes). |
| **BC-BACKGROUND** | Background knowledge BuildCheck's engineer included to help research. It has **not** been checked against a primary source. Treat it as a lead, not a fact. |
| **ENGINE-TEXT** | Wording hard-coded in BuildCheck's engine or templates (not in a ruleset file). These are also regulatory assertions and need review. |

### 2. Summary of status

| Jurisdiction | Ruleset | Version | Status | Approved for release | Pathways | Requirements |
|---|---|---|---|---|---|---|
| Massachusetts (state) | MA-STATE-ADU | 2026-12-05.1 | source_supported_unreconciled | **No** | 1 | 3 |
| Newton | NEWTON-ADU | 2026-12-05.1 | source_supported_unreconciled | **No** | 3 | 3 |
| Cambridge | CAMBRIDGE-ADU | 2026-12-05.1 | not_configured | **No** | 0 | 0 |

- **State (MA-STATE-ADU):** encoded from RELAYED research on 760 CMR 71.00. Not reconciled against the full text. The central question every report leaves open is whether the parcel's zoning district counts as a "single-family residential zoning district" for state protections. Every report currently flags this as unreviewed.
- **Newton (NEWTON-ADU):** encoded from RELAYED research on Newton Zoning Ordinance Ch. 30 Sec. 6.7.1 and the Newton ADU guidance page. Three pathways are encoded: standard (lesser of 1,000 sq ft or 50%), conditional 1,200 sq ft and special permit 1,500 sq ft. The qualifying conditions for the 1,200 and 1,500 sq ft pathways are **not encoded**. Whether a percentage-of-GFA limit also applies to them is unknown.
- **Cambridge (CAMBRIDGE-ADU):** deliberately `not_configured`. No local rule is applied. Historical pre-reform accessory-apartment rules must not be used.

### 3. How rules are evaluated (deterministic logic)

Source files are included in `code/`: `ruleset.py` (schema validation and evaluation), `rules.py` (input validation, size-screen wrapper, next steps), `screening.py` (original state arithmetic from the handoff) and `engine.py` (report assembly and engine-level issue text).

**Size limits.** These are computed for each pathway in `ruleset._size`.
- `absolute`: limit = `max_sqft`. Result = `within` if proposed ≤ limit, else `above`.
- `lesser_of`: limit = `min(max_sqft, principal_GFA × max_pct / 100)`. This is computed **only** when the GFA provenance is `owner_measured`, `architect_plans` or `permit_record`.
  - With `assessor_record` or `other`, the official result stays `unknown`, and an `indicative_limit_sqft` and `indicative_result` are shown instead.
  - With no GFA supplied, the result is `unknown`.
- With no proposed size, the result is `unknown`.
- Every pathway carries `determination: "not_determined"`. No code path produces eligibility or approval.

**State size screen** (`screening.state_size_screen`, hard-coded): threshold = `min(900, principal_GFA / 2)`. Result is `within_state_size_threshold` if proposed ≤ threshold, otherwise above. `rules.size_screen` blanks the official result when the GFA provenance is `assessor_record`. This duplicates MA-PROTECTED-USE and is ENGINE-TEXT; if the state rule changes, both must change.

**Condition evaluators** (`ruleset._condition`):

| Evaluator | Output status | Logic |
|---|---|---|
| `district_classification` | always `needs_review` | Lists the official district code(s). Classification is never automated. |
| `gfa_provenance` | `unknown` / `supplied` / `not_regulatory` | `unknown` with no GFA. `supplied` when the provenance is regulatory (the figure is customer-supplied and not independently verified). Otherwise `not_regulatory`. |
| `not_in_public_data` | always `unknown` | Used for lawful occupancy. |
| `not_evaluated` | always `not_evaluated` | Used for height and setbacks. |
| `not_encoded` | always `not_evaluated` | Used for the 1,200 qualifying conditions and the 1,500 special-permit findings. |
| `overlay_or_unknown` | `triggered` or `unknown` | `triggered` if the parcel intersects a listed overlay with a share of 1% or more. Otherwise `unknown`, because individual historic-structure status is not in public GIS. |

**Exceptions:** `triggered` if any listed overlay layer (`fema_flood_zones`, `city_floodplains`, `zone2_wellhead`) intersects the parcel at 1% or more of its area. Otherwise `not_triggered_in_published_data`.

**Schema validation** (`ruleset.validate`) runs on every load. It rejects:
- uncited items, citations to unregistered sources and unknown evaluators;
- a `lesser_of` limit without a percentage;
- `approved_for_release: true` unless the status is `approved`, and `approved` without `verification.reviewed_by`;
- an active status with no pathways.

The commercial release gate (`gate.py`) refuses orders unless both the state and the municipal ruleset are approved for release.

### 4. Complete ruleset configurations

The machine-readable files are in `rules/` (identical content). They are rendered here for convenience.

#### MA-STATE-ADU (`rules/ma_state.json`)

| Field | Value |
|---|---|
| Jurisdiction / level | MA / state |
| Version | 2026-12-05.1 |
| Effective date | null (not encoded) |
| Effective date note | Effective date to be confirmed from the 760 CMR 71.00 text during regulatory review. |
| Status | source_supported_unreconciled |
| Approved for release | false |
| Researched by | owner research relayed 2026-12-05 |
| Reviewed by / at | none / none |
| Notes | Provisions below are source-supported research, not a reconciled legal ruleset. BuildCheck could not fetch the regulation text (mass.gov refuses automated access). |

**Citations**

| ID | Source id | Label | URL |
|---|---|---|---|
| 760CMR71 | ma_adu | 760 CMR 71.00 (regulation landing page and text) | https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download |
| 760CMR71-03-LII | ma_adu | 760 CMR 71.03 (secondary reference, Cornell LII) | https://www.law.cornell.edu/regulations/massachusetts/760-CMR-71-03 |

**Pathway `MA-PROTECTED-USE`: State protected-use ADU**

- Project types: detached, attached, internal
- Review: Protected use under state law; some local regulation may still apply
- Size limit = lesser of 900 sq ft or 50% of principal dwelling GFA (regulatory GFA)
- Citation: 760CMR71

| Kind | ID | Evaluator | Overlays | Citation | Text shown to customer |
|---|---|---|---|---|---|
| condition | district_qualifies | district_classification | — | 760CMR71 | State protections depend on the zoning district and applicable statutory conditions, not on the assessor's single-family property classification. |
| condition | regulatory_gfa | gfa_provenance | — | 760CMR71 | The size threshold uses the principal dwelling's regulatory gross floor area; assessor living area is not a substitute. |
| exception | flood_aquifer_special_permit | overlay trigger (≥1%) | fema_flood_zones, city_floodplains, zone2_wellhead | 760CMR71 | Floodplain and aquifer protection overlays can involve special permit pathways under specified conditions. |

**Requirements (displayed as cited statements; not evaluated)**

| ID | Citation | Text |
|---|---|---|
| owner_occupancy_restricted | 760CMR71 | State law restricts municipalities from imposing owner-occupancy requirements on protected-use ADUs. |
| parking_restricted | 760CMR71 | State law restricts parking requirements for protected-use ADUs. |
| local_more_permissive | 760CMR71 | Municipalities may adopt local regulations that are more permissive than the state protections. |


#### NEWTON-ADU (`rules/newton.json`)

| Field | Value |
|---|---|
| Jurisdiction / level | NEWTON / municipal |
| Version | 2026-12-05.1 |
| Effective date | null (not encoded) |
| Effective date note | Adoption/amendment dates of Sec. 6.7.1 to be confirmed when the current ordinance is reconciled. |
| Status | source_supported_unreconciled |
| Approved for release | false |
| Researched by | owner research relayed 2026-12-05 |
| Reviewed by / at | none / none |
| Notes | Source-supported research only. The complete current ordinance, amendments and exceptions have not been reconciled. Conditions for the 1,200 and 1,500 sq ft pathways are not yet encoded. |

**Citations**

| ID | Source id | Label | URL |
|---|---|---|---|
| NZO-6.7.1 | newton_zo_671 | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 | https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 |
| NEWTON-ADU-GUIDE | newton_adu | Newton ADU guidance | https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu |

**Pathway `NEWTON-STANDARD`: Newton standard local ADU pathway**

- Project types: detached, attached, internal
- Review: Standard local pathway (review type to be confirmed against Sec. 6.7.1)
- Size limit = lesser of 1,000 sq ft or 50% of principal dwelling GFA (regulatory GFA)
- Citation: NZO-6.7.1

| Kind | ID | Evaluator | Overlays | Citation | Text shown to customer |
|---|---|---|---|---|---|
| condition | lawful_occupancy | not_in_public_data | — | NZO-6.7.1 | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. |
| condition | height_setbacks | not_evaluated | — | NZO-6.7.1 | Separate height and setback requirements apply. |
| condition | historic_structure | overlay_or_unknown | local_historic_districts | NZO-6.7.1 | Historic structure and historic district requirements may apply. |

**Pathway `NEWTON-CONDITIONAL-1200`: Newton conditional pathway (certain internal and detached ADUs)**

- Project types: internal, detached
- Review: Conditional pathway (qualifying conditions not yet encoded)
- Size limit = 1,200 sq ft (absolute). Note: Whether a share-of-principal-GFA limit also applies has not been reconciled.
- Citation: NZO-6.7.1

| Kind | ID | Evaluator | Overlays | Citation | Text shown to customer |
|---|---|---|---|---|---|
| condition | qualifying_conditions | not_encoded | — | NZO-6.7.1 | Only certain internal and detached ADUs qualify; the qualifying conditions in Sec. 6.7.1 are not yet encoded. |
| condition | lawful_occupancy | not_in_public_data | — | NZO-6.7.1 | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. |
| condition | historic_structure | overlay_or_unknown | local_historic_districts | NZO-6.7.1 | Historic structure and historic district requirements may apply. |

**Pathway `NEWTON-SP-1500`: Newton special permit pathway (detached ADUs)**

- Project types: detached
- Review: Special permit (discretionary)
- Size limit = 1,500 sq ft (absolute). Note: Whether a share-of-principal-GFA limit also applies has not been reconciled.
- Citation: NZO-6.7.1

| Kind | ID | Evaluator | Overlays | Citation | Text shown to customer |
|---|---|---|---|---|---|
| condition | special_permit_findings | not_encoded | — | NZO-6.7.1 | Requires a discretionary special permit; findings and conditions are not encoded. |
| condition | lawful_occupancy | not_in_public_data | — | NZO-6.7.1 | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. |
| condition | historic_structure | overlay_or_unknown | local_historic_districts | NZO-6.7.1 | Historic structure and historic district requirements may apply. |

**Requirements (displayed as cited statements; not evaluated)**

| ID | Citation | Text |
|---|---|---|
| no_additional_parking | NEWTON-ADU-GUIDE | Newton does not require additional parking for an ADU. |
| short_term_rental_restricted | NEWTON-ADU-GUIDE | Newton restricts short-term rental of ADUs. |
| other_standards | NZO-6.7.1 | Separate height, setback, lawful occupancy, historic structure and other requirements apply. |


#### CAMBRIDGE-ADU (`rules/cambridge.json`)

| Field | Value |
|---|---|
| Jurisdiction / level | CAMBRIDGE / municipal |
| Version | 2026-12-05.1 |
| Effective date | null (not encoded) |
| Effective date note | — |
| Status | not_configured |
| Approved for release | false |
| Researched by | — |
| Reviewed by / at | none / none |
| Notes | Current Cambridge ADU provisions have not been reconciled from the current ordinance portal. Outdated pre-reform accessory-apartment rules from historical PDFs must not be implemented. |

**Citations**

| ID | Source id | Label | URL |
|---|---|---|---|
| CZO-CURRENT | cambridge_zoning_ordinance | Cambridge Zoning Ordinance (current) | https://www.cambridgema.gov/cdd/zoninganddevelopment/zoning/ordinance |

_No pathways or requirements: local rules are deliberately not configured._


### 5. Engine-level regulatory assertions (ENGINE-TEXT, outside the ruleset files)

These appear in reports but are hard-coded in Python or templates. They need the same verification.

Extracted automatically from the Python source (all string literals of six or more words outside docstrings and exceptions). Text in `{braces}` is filled at run time. Items that are pure data descriptions rather than regulatory statements are included for completeness. Template wording (`templates/report.html.j2`, in `06_ENGINEERING/source/`) and the interpretation layer (`interpret.py`) also contain fixed sentences; the latter only restates cited facts.

| Location | Text |
|---|---|
| `engine.py:39` | Parcel service publishes no edit date; data currency cannot be confirmed. |
| `engine.py:42` | Parcel service last edited {edit_date}, more than {LAYER_STALE_DAYS} days ago. |
| `engine.py:47` | Assessor record carries no fiscal year; currency unknown. |
| `engine.py:50` | Assessor data is FY{max(fys)}; current fiscal year is FY{cur}. Building data may be out of date. |
| `engine.py:54` | Assessor data is FY{max(fys)} (current is FY{cur}); recent changes may be missing. |
| `engine.py:55` | service edited {edit_date or 'unknown'}; assessor FY{'/'.join(map(str, fys)) or '?'} |
| `engine.py:77` | {address}\|{municipality}\|{report['meta']['generated_at']} |
| `engine.py:128` | Parcel/address source unavailable ({e.kind}): {e.detail}. No property facts were produced. |
| `engine.py:136` | Parcel {res.status.replace('_', ' ')}: {res.reason}. BuildCheck does not guess between parcels. |
| `engine.py:158` | {len(res.records)} assessor records share this parcel (likely a condominium). ADU rights usually require all owners/association consent; facts below are listed per record. |
| `engine.py:169` | {rec.get('USE_CODE')} {rec.get('USE_DESC') or ''} |
| `engine.py:174` | units not recorded (0 or blank in assessor data) |
| `engine.py:177` | conflicts with single-family use code |
| `engine.py:179` | Assessor use code is single-family but UNITS={units}. Existing unit count must be confirmed (a second unit may already exist). |
| `engine.py:185` | Assessor use is '{rec.get('USE_DESC') or rec.get('USE_CODE')}', not single-family. State ADU protections centre on single-family dwellings; local review needed. |
| `engine.py:190` | Residential living area, sq ft (assessor RES_AREA) |
| `engine.py:191` | assessor living area; NOT regulatory gross floor area |
| `engine.py:192` | Building area, sq ft (assessor BLD_AREA) |
| `engine.py:193` | assessor gross building area; definition differs from 760 CMR 71.00 GFA |
| `engine.py:196` | Assessor living area ({res_area}) exceeds building area ({bld_area}). |
| `engine.py:202` | {lot} acres (= {round(lot * SQFT_PER_ACRE)} sq ft) |
| `engine.py:209` | assessor attribute, informational only; official zoning layer governs |
| `engine.py:215` | Mapped parcel area, sq ft (GIS, approximate) |
| `engine.py:217` | computed from MassGIS parcel polygon; parcel maps are not survey-grade |
| `engine.py:224` | Official zoning source unavailable ({e.kind}): {e.detail}. Zoning district is unknown. |
| `engine.py:237` | no zoning polygon intersects the parcel |
| `engine.py:240` | No official zoning polygon intersects the parcel. |
| `engine.py:249` | Parcel lies in more than one zoning district: {codes}. Which district's rules govern an ADU must be confirmed with the city. |
| `engine.py:254` | Minor overlap(s) under 1% of parcel area with  |
| `engine.py:256` | ; likely a mapping artefact, reviewer to confirm. |
| `engine.py:261` | District code {h.code} combines base district {base} with overlay component(s) {', '.join(ov)}; overlay rules not evaluated. |
| `engine.py:268` | Assessor record zoning ({', '.join(sorted(assessor_z))}) differs from official zoning layer ({', '.join(sorted(official))}). Official layer used. |
| `engine.py:272` | Zoning layer publishes no edit date; confirm district against the adopted zoning map. |
| `engine.py:276` | Zoning layer last updated {z.vintage}, over {SOCRATA_STALE_DAYS} days ago. |
| `engine.py:292` | absence in a GIS layer is not a legal determination |
| `engine.py:315` | Local ADU rules for {muni.title()} are not configured in BuildCheck; only state provisions are summarised. Local rules may be more permissive. |
| `engine.py:319` | no rule pathways are configured yet |
| `engine.py:320` | source-supported research, not a reconciled ruleset |
| `engine.py:322` | {rs['ruleset_id']} v{rs['version']} is '{rs['status']}': {what}. Reviewer must verify. |
| `engine.py:329` | LOCAL_PATHWAY_SIZE_{pw['pathway_id']} |
| `engine.py:330` | Proposed size is within the {sz['limit_sqft']} sq ft size limit of '{pw['name']}' ({pw['review']}). Size is one of several conditions; others are unverified or not encoded. |
| `engine.py:334` | Principal dwelling gross floor area (regulatory definition) not supplied; size screen is unknown. Assessor areas are not substituted. |
| `engine.py:337` | Proposed ADU size not supplied; size screen is unknown. |
| `engine.py:340` | Principal GFA came from an assessor record, which is not regulatory gross floor area. Indicative only: {scr['indicative_result'].replace('_', ' ')} (indicative threshold {scr['indicative_threshold_sqft']} sq ft). |
| `engine.py:345` | Proposed {proposed_gfa} sq ft exceeds the state protected-use size threshold of {scr['state_size_threshold_sqft']} sq ft. Local rules may still allow it; requires local review. |
| `engine.py:349` | Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. |
| `engine.py:351` | Existing accessory structures, setbacks, lot coverage, deed restrictions and utility capacity are not in the public datasets used. |
| `engine.py:355` | Check the effective FEMA Flood Insurance Rate Map (FEMA Flood Map Service Center) and ask the city about floodplain ordinance requirements; an elevation certificate from a surveyor may be needed. |
| `engine.py:359` | Contact the local historic district commission about review of new or altered structures before design work. |
| `engine.py:369` | This is public-record research, not a legal opinion, engineering assessment, survey or permit decision. |
| `engine.py:370` | BuildCheck does not determine eligibility or approve any project. Only the municipality can do that. |
| `engine.py:371` | Assessor parcel maps represent property boundaries approximately and are not an authoritative boundary record (MassGIS); the registry of deeds and a licensed surveyor are authoritative. |
| `engine.py:373` | Assessor living or building area is not the regulatory gross floor area used by 760 CMR 71.00. |
| `engine.py:374` | Absence of an overlay or constraint in a GIS layer is not proof that none applies. |
| `engine.py:375` | Rulesets marked other than 'approved' are source-supported research that has not been reconciled with the complete current regulation or ordinance. |
| `engine.py:376` | Data reflects the sources on the retrieval dates shown in the source ledger. |
| `rules.py:17` | Confirm the zoning district and any overlays with the City of Newton Planning & Development Department before design work. |
| `rules.py:19` | Ask Newton Inspectional Services which permits (building, and any site plan review) an ADU of this type requires. |
| `rules.py:23` | Confirm the zoning district with the Cambridge Community Development Department (zoning staff). |
| `rules.py:24` | Ask Cambridge Inspectional Services which permits an ADU of this type requires. |
| `rules.py:28` | Have the principal dwelling's gross floor area measured as defined in 760 CMR 71.00 (assessor living area is not the regulatory figure). |
| `rules.py:30` | Check the deed and any recorded restrictions, easements or condominium documents at the Middlesex South Registry of Deeds. |
| `rules.py:32` | For anything other than an internal conversion, confirm setbacks and lot coverage with a surveyor or architect. |
| `zoning.py:147` | FEMA flood hazard zone (National Flood Hazard Layer) |
| `zoning.py:149` | MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply) |
| `zoning.py:151` | Zone II {a.get('ZII_NUM')} ({a.get('SUPPLIER') or 'supplier n/a'}) |
| `zoning.py:156` | Local Historic District (exterior changes may need historic commission review) |
| `zoning.py:158` | City floodplain/stream buffer (floodplain ordinance may apply) |
| `zoning.py:165` | Cambridge Historic District (historical commission review may apply) |
| `zoning.py:168` | Cambridge Neighborhood Conservation District (commission review may apply) |
| `zoning.py:171` | Cambridge historical landmark or preservation easement |
| `zoning.py:182` | {spec.url} (POST, parcel polygon intersects) |
| `zoning.py:228` | Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map. |
| `zoning.py:246` | Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. Cambridge GIS metadata reports a modification date of 2026-10-05. |
| `zoning.py:263` | {h.code} (share unknown: layer withholds geometry; zone {where} the parcel's interior point) |
| `zoning.py:265` | {h.code} (boundary contact only, ~0% of parcel) |
| `screening.py:10` | Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply. |
| `address.py:13` | Boston is excluded: it zones under its own enabling act (not M.G.L. c.40A), and its ADU regime has not been separately reviewed. |
| `address.py:22` | Chestnut Hill spans Newton, Brookline and Boston; enter the municipality (e.g. Newton) rather than the postal village. |
| `gate.py:64` | required source '{sid}' missing from registry |
| `gate.py:66` | commercial reuse for '{s.get('name', sid)}' is '{s.get('commercial_reuse', 'unknown')}', not verified |
| `gate.py:77` | {rs['ruleset_id']} v{rs['version']} is '{rs['status']}', not approved for release |
| `gate.py:80` | {rs['ruleset_id']} v{rs['version']} approved |
| `gate.py:84` | {n} of {MIN_APPROVED_SAMPLES} required sample reports approved in review |
| `gate.py:86` | release gate could not be evaluated: {type(e).__name__}: {e} |

### 6. Regulatory verification matrix

Also provided as `regulatory_verification_matrix.csv`. "Release impact" says whether the item, if wrong, would block a commercial launch:
- **BLOCKING:** must be verified before release.
- **HIGH:** material to the customer's decision.
- **MEDIUM:** misleading if wrong, but caveated.
- **LOW:** wording.

| Jurisdiction | Rule ID | Implemented requirement | Source | Section | Verification status | Outstanding question | Commercial release impact |
|---|---|---|---|---|---|---|---|
| Massachusetts (state) | MA-STATE-ADU/effective_date | Effective date: null (not encoded). Effective date to be confirmed from the 760 CMR 71.00 text during regulatory review. | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.00 (promulgation); G.L. c.40A | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q1 | HIGH |
| Massachusetts (state) | MA-STATE-ADU/MA-PROTECTED-USE/size | Size limit = lesser of 900 sq ft or 50% of principal dwelling GFA (regulatory GFA). Project types: detached, attached, internal | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.00 (subsection not pinned; GFA definition reported in 71.02) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q3 | BLOCKING |
| Massachusetts (state) | MA-STATE-ADU/MA-PROTECTED-USE/review | Review type: Protected use under state law; some local regulation may still apply | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | not pinned | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | — | MEDIUM |
| Massachusetts (state) | MA-STATE-ADU/MA-PROTECTED-USE/district_qualifies | State protections depend on the zoning district and applicable statutory conditions, not on the assessor's single-family property classification. [evaluator: district_classification] | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.02 definitions (reported) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q2 | BLOCKING |
| Massachusetts (state) | MA-STATE-ADU/MA-PROTECTED-USE/regulatory_gfa | The size threshold uses the principal dwelling's regulatory gross floor area; assessor living area is not a substitute. [evaluator: gfa_provenance] | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.02 Gross Floor Area (reported) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q3 | HIGH |
| Massachusetts (state) | MA-STATE-ADU/MA-PROTECTED-USE/flood_aquifer_special_permit | Floodplain and aquifer protection overlays can involve special permit pathways under specified conditions. [triggered by ≥1% overlap with: fema_flood_zones, city_floodplains, zone2_wellhead] | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.03 (reported; LII secondary) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q5 | HIGH |
| Massachusetts (state) | MA-STATE-ADU/owner_occupancy_restricted | State law restricts municipalities from imposing owner-occupancy requirements on protected-use ADUs. | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.03 (reported) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q4 | HIGH |
| Massachusetts (state) | MA-STATE-ADU/parking_restricted | State law restricts parking requirements for protected-use ADUs. | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.03 (reported) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q4 | HIGH |
| Massachusetts (state) | MA-STATE-ADU/local_more_permissive | Municipalities may adopt local regulations that are more permissive than the state protections. | 760 CMR 71.00 (regulation landing page and text) — https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | 760 CMR 71.00 (subsection not pinned) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q4 | MEDIUM |
| Newton | NEWTON-ADU/effective_date | Effective date: null (not encoded). Adoption/amendment dates of Sec. 6.7.1 to be confirmed when the current ordinance is reconciled. | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Newton ZO Ch. 30 Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q9 | HIGH |
| Newton | NEWTON-ADU/NEWTON-STANDARD/size | Size limit = lesser of 1,000 sq ft or 50% of principal dwelling GFA (regulatory GFA). Project types: detached, attached, internal | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 (subsection not pinned) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q10 | BLOCKING |
| Newton | NEWTON-ADU/NEWTON-STANDARD/review | Review type: Standard local pathway (review type to be confirmed against Sec. 6.7.1) | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q10 | HIGH |
| Newton | NEWTON-ADU/NEWTON-STANDARD/lawful_occupancy | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. [evaluator: not_in_public_data] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q13 | MEDIUM |
| Newton | NEWTON-ADU/NEWTON-STANDARD/height_setbacks | Separate height and setback requirements apply. [evaluator: not_evaluated] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 and dimensional tables | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q14 | HIGH |
| Newton | NEWTON-ADU/NEWTON-STANDARD/historic_structure | Historic structure and historic district requirements may apply. [evaluator: overlay_or_unknown (overlays: local_historic_districts)] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1; G.L. c.40C; Newton historic ordinances | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q17 | HIGH |
| Newton | NEWTON-ADU/NEWTON-CONDITIONAL-1200/size | Size limit = 1,200 sq ft (absolute). Note: Whether a share-of-principal-GFA limit also applies has not been reconciled.. Project types: internal, detached | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 (subsection not pinned) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q11 | BLOCKING |
| Newton | NEWTON-ADU/NEWTON-CONDITIONAL-1200/review | Review type: Conditional pathway (qualifying conditions not yet encoded) | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | not pinned | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | — | MEDIUM |
| Newton | NEWTON-ADU/NEWTON-CONDITIONAL-1200/qualifying_conditions | Only certain internal and detached ADUs qualify; the qualifying conditions in Sec. 6.7.1 are not yet encoded. [evaluator: not_encoded] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q11 | BLOCKING |
| Newton | NEWTON-ADU/NEWTON-CONDITIONAL-1200/lawful_occupancy | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. [evaluator: not_in_public_data] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q13 | MEDIUM |
| Newton | NEWTON-ADU/NEWTON-CONDITIONAL-1200/historic_structure | Historic structure and historic district requirements may apply. [evaluator: overlay_or_unknown (overlays: local_historic_districts)] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1; G.L. c.40C; Newton historic ordinances | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q17 | HIGH |
| Newton | NEWTON-ADU/NEWTON-SP-1500/size | Size limit = 1,500 sq ft (absolute). Note: Whether a share-of-principal-GFA limit also applies has not been reconciled.. Project types: detached | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 (subsection not pinned) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q12 | BLOCKING |
| Newton | NEWTON-ADU/NEWTON-SP-1500/review | Review type: Special permit (discretionary) | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | not pinned | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | — | MEDIUM |
| Newton | NEWTON-ADU/NEWTON-SP-1500/special_permit_findings | Requires a discretionary special permit; findings and conditions are not encoded. [evaluator: not_encoded] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1; special permit criteria | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q12 | BLOCKING |
| Newton | NEWTON-ADU/NEWTON-SP-1500/lawful_occupancy | Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. [evaluator: not_in_public_data] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q13 | MEDIUM |
| Newton | NEWTON-ADU/NEWTON-SP-1500/historic_structure | Historic structure and historic district requirements may apply. [evaluator: overlay_or_unknown (overlays: local_historic_districts)] | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1; G.L. c.40C; Newton historic ordinances | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q17 | HIGH |
| Newton | NEWTON-ADU/no_additional_parking | Newton does not require additional parking for an ADU. | Newton ADU guidance — https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu | Newton ADU guidance page | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q16 | MEDIUM |
| Newton | NEWTON-ADU/short_term_rental_restricted | Newton restricts short-term rental of ADUs. | Newton ADU guidance — https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu | Newton ADU guidance page (underlying ordinance not identified) | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q15 | MEDIUM |
| Newton | NEWTON-ADU/other_standards | Separate height, setback, lawful occupancy, historic structure and other requirements apply. | Newton Zoning Ordinance Ch. 30, Sec. 6.7.1 — https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | Sec. 6.7.1 | source_supported_unreconciled; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q14 | MEDIUM |
| Cambridge | CAMBRIDGE-ADU | No local ADU rule is applied (deliberately not configured). Reports show only the state pathway. | Cambridge Zoning Ordinance (current) — https://www.cambridgema.gov/cdd/zoninganddevelopment/zoning/ordinance | Cambridge Zoning Ordinance (current) | not_configured; approved_for_release=false; reviewed_by=none; NOT APPROVED | Q19-Q21 | BLOCKING |
| Massachusetts (state) | ENGINE/state_size_screen | screening.py: threshold = min(900, principal GFA / 2); duplicates MA-PROTECTED-USE | 760 CMR 71.00 (via handoff) | not pinned | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED | Q3 | BLOCKING |
| All | ENGINE/disclaimers | Report limitations list (engine.LIMITATIONS), incl. 'Assessor living or building area is not the regulatory gross floor area used by 760 CMR 71.00' | engine.py | — | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED | Q3; R5 | HIGH |
| All | ENGINE/overlay_labels | Overlay labels, e.g. 'Local Historic District (exterior changes may need historic commission review)', 'City floodplain/stream buffer (floodplain ordinance may apply)' | zoning.py | — | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED | Q23; R5 | MEDIUM |
| All | ENGINE/next_steps | Standard next steps (rules.py), incl. registry of deeds, GFA measurement per 760 CMR 71.00, setbacks by a surveyor | rules.py | — | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED | Q22; R5 | MEDIUM |
| All | ENGINE/condo_consent | Multiple assessor records: ADU rights 'usually require all owners/association consent' | engine.py | — | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED | Q7 | MEDIUM |
| All | ENGINE/sliver_threshold | Overlaps under 1% of parcel area are treated as slivers (not hits) for zoning, conditions and exceptions | zoning.py SLIVER_SHARE=0.01, used in engine.py | — | BuildCheck design choice; NOT APPROVED | R5 | MEDIUM |
| Massachusetts (state) | ENGINE/boston_excluded | Boston excluded: zones under its own enabling act, not G.L. c.40A | address.py / gate.py | — | ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED (BC-BACKGROUND) | — | LOW |

### 7. Authoritative sources to consult

| Source | URL | Status |
|---|---|---|
| 760 CMR 71.00, Protected Use Accessory Dwelling Units (EOHLC) | https://www.mass.gov/regulations/760-CMR-7100-protected-use-accessory-dwelling-units | official; RELAYED content |
| 760 CMR 71.00 document download | https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download | official; not fetched |
| 760 CMR 71.03 (secondary, Cornell LII) | https://www.law.cornell.edu/regulations/massachusetts/760-CMR-71-03 | secondary; not fetched |
| EOHLC ADU FAQs | https://www.mass.gov/info-details/accessory-dwelling-unit-adu-faqs | official guidance; handoff says updated 2026-10-14; not re-verified |
| M.G.L. c. 40A §1A and §3 (Zoning Act; ADU protections added by the 2024 Affordable Homes Act) | https://malegislature.gov/Laws/GeneralLaws/PartI/TitleVII/Chapter40A | BC-BACKGROUND: confirm the sections and current text |
| Newton Zoning Ordinance Ch. 30 (PDF; Sec. 6.7.1 reported at about p.135) | https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 | official; RELAYED content; confirm this is the current consolidated version |
| Newton ADU guidance | https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu | official guidance; RELAYED |
| Cambridge Zoning Ordinance (current) | https://www.cambridgema.gov/cdd/zoninganddevelopment/zoning/ordinance | official; not reviewed |
| FEMA Flood Map Service Center (effective FIRMs, LOMRs) | https://msc.fema.gov/portal/home | authoritative for flood zones |

### 8. Unresolved questions requiring research

#### State (760 CMR 71.00 and G.L. c. 40A)
1. **Effective dates.** The ruleset has `effective_date: null`. BC-BACKGROUND: the statutory ADU protection is understood to have taken effect on 2 February 2025, with 760 CMR 71.00 promulgated around then. Confirm both dates and any amendments since.
2. **District classification.** What exactly is a "single-family residential zoning district" under 760 CMR 71.02? Does a district that allows two-family or multifamily uses as of right still qualify? Classify each Newton district (SR1, SR2, SR3, MR1-MR3, BU*, MU*, VC*) and each Cambridge district (e.g. C-1, A-1, B, C) for the parcels BuildCheck serves.
3. **Size rule.** Confirm the "lesser of 900 sq ft or 50% of the GFA of the principal dwelling" wording and the 760 CMR 71.02 definition of Gross Floor Area. Is GFA measured including or excluding basements, attics and garages? What happens when the principal dwelling is small (for example, GFA under 1,800 sq ft)?
4. **Permitted restrictions.** Confirm the exact limits on owner-occupancy requirements, parking (including any distance-to-transit rule) and the list of "reasonable regulations" a municipality may still impose: site plan review, dimensional standards, short-term rental restrictions, design standards.
5. **Floodplain and aquifer.** What are the exact conditions under which a municipality may require a special permit in floodplain or aquifer protection overlays? Does a FEMA SFHA alone qualify, or only a local floodplain overlay district? Does a MassDEP Zone II qualify without a local aquifer overlay?
6. **Number of units.** Confirm that the protection covers one ADU per lot. Is there any rule on an existing second unit (relevant to 102 Gore St, where the assessor shows UNITS=2 with a single-family use code)?
7. **Condominiums.** Who must consent when a parcel holds multiple assessor records? The ENGINE-TEXT says ADU rights "usually require all owners/association consent". That is unverified.
8. **Historic districts.** How do the state protections interact with local historic district review under G.L. c. 40C?

#### Newton (Sec. 6.7.1 and guidance)
9. Confirm the current consolidated Sec. 6.7.1 text, its adoption or amendment date and any pending amendments.
10. Standard pathway: confirm "lesser of 1,000 sq ft or 50% of principal dwelling GFA", the review type (by right or administrative) and the districts where it applies.
11. Conditional 1,200 sq ft pathway: what are the qualifying conditions (for example, conversion of an existing structure, internal ADUs only, lot size, building age)? Does a percentage-of-GFA limit also apply?
12. Special permit 1,500 sq ft pathway (detached): what are the findings and criteria, and which board decides? Does a percentage limit also apply?
13. Lawful occupancy: what exactly must the principal dwelling satisfy, and how is it evidenced?
14. Height, setback, lot coverage and FAR standards for each ADU type, plus any design standards.
15. Short-term rental: what is the exact restriction and its source (zoning or a separate ordinance)?
16. Parking: confirm "no additional parking" and whether it applies in every district.
17. Historic: which historic review applies, Newton Historical Commission demolition delay and/or Local Historic District Commission, and how does it interact with ADU approvals?
18. Floodplain: Newton's local floodplain or watershed provisions and their effect on ADUs in a FEMA AE zone or regulatory floodway (96 Olde Field Rd).

#### Cambridge
19. What are the current ADU provisions (post-reform)? BC-BACKGROUND: Cambridge is reported to have adopted citywide residential zoning changes in 2025. Confirm whether and how this changes ADU treatment, and whether any Cambridge district remains a "single-family residential zoning district" for state purposes.
20. Which Cambridge historical commission reviews apply to ADUs in historic districts, neighborhood conservation districts and landmarks?
21. Confirm the meaning of district codes (for example C-1) for ADU purposes.

#### Cross-cutting
22. Confirm both municipalities record deeds at the Middlesex South Registry of Deeds (ENGINE-TEXT next step).
23. Confirm the wording of every overlay label in section 5 ("may need historic commission review" and similar).

### 9. Decisions preventing commercial release

| # | Decision or action | Owner | Effect if not done |
|---|---|---|---|
| R1 | A qualified reviewer reconciles MA-STATE-ADU against 760 CMR 71.00 and c. 40A, then records `reviewed_by` and sets status `approved` | Professional review (attorney or zoning consultant) | Gate stays closed in both towns |
| R2 | Reconcile NEWTON-ADU against current Sec. 6.7.1, including the 1,200/1,500 conditions. Decide whether to show unencoded pathways at all, or drop them until encoded | Professional review + owner decision | Newton stays closed |
| R3 | A district classification table for Newton (and Cambridge, if pursued): which districts are "single-family residential zoning districts" | Professional review | Every report keeps a HIGH "unreviewed" flag, which is the core question customers pay for |
| R4 | Cambridge: research and encode the current provisions, or exclude Cambridge from launch | Owner decision + research | Cambridge stays closed |
| R5 | Approve or replace all ENGINE-TEXT wording (section 5) | Reviewer | Unverified statements reach customers |
| R6 | Decide whether to show pathway size comparisons when the pathway's other conditions are unencoded (for example, "within the 1,500 sq ft figure" for a special-permit pathway) | Owner decision | Customers may read a size comparison as a likely outcome |


---

<!-- file: 03_DATA_SOURCES/DATA_SOURCE_REVIEW.md -->

## BuildCheck data source and licensing review

_Generated 2026-12-06 00:28 UTC. The machine-readable registry is `sources.json` in this folder; section 3 renders it in full._

### 1. Verification provenance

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

### 2. Dataset inventory (data actually queried for reports)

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

### 3. Per-source detail

#### `ma_parcels`: Massachusetts Property Tax Parcels (MassGIS Level 3 parcels joined to assessor records)

| Field | Value |
|---|---|
| Source id | ma_parcels |
| Publisher | MassGIS (Bureau of Geographic Information) |
| Required attribution | Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services |
| Documentation / landing page | https://www.mass.gov/info-details/massgis-data-property-tax-parcels |
| Endpoint | https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0 |
| Catalog item | https://www.arcgis.com/home/item.html?id=73d4c766167848b795f1048cad3919c7 |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | endpoint verified live by BuildCheck; ArcGIS item created 2026-04-02 (matches April 2026 URL change), modified 2026-11-27; Newton FY2026, Cambridge FY2027 assessor data |
| Commercial reuse | verified |
| Reuse basis | MassGIS general data policy permits redistribution and integration into commercial products, applications and derivative works, subject to service-specific restrictions. |
| Reuse evidence URLs | https://www.mass.gov/info-details/learn-about-massgis-data, https://www.mass.gov/info-details/massgis-frequently-asked-questions |
| Reuse verified by (provenance) | owner research relayed 2026-12-05 (mass.gov refuses automated access, so BuildCheck could not fetch the policy itself) |
| Disclaimer | Assessor's parcel mapping is a representation of property boundaries, not an authoritative source. The authoritative record of property boundaries is recorded at the registries of deeds and a legally authoritative map of property boundaries can only be produced by a professional land surveyor. (ArcGIS item licenseInfo, retrieved 2026-12-05) |
| Query notes | Spatial (point/polygon intersects) queries return in ~1s. Attribute-only WHERE filters over ~2.3M rows timed out (>40s) on 2026-12-05, so the engine never relies on them. maxRecordCount 2000. |

#### `ma_address_locator`: MassGIS address point geocoder (MASSGIS_POINTS_PRO)

| Field | Value |
|---|---|
| Source id | ma_address_locator |
| Publisher | MassGIS (Bureau of Geographic Information) |
| Required attribution | Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services |
| Documentation / landing page | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer |
| Endpoint | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | verified live; returns rooftop PointAddress/Subaddress candidates. Fuzzy-matches misspellings (score <100) and may return another town (e.g. '1 Main St, Newton' -> Watertown), so only exact, same-town point matches are accepted. |
| Commercial reuse | verified |
| Reuse basis | MassGIS general data policy (see ma_parcels); no service-specific restriction found in service metadata. |
| Reuse evidence URLs | https://www.mass.gov/info-details/learn-about-massgis-data |
| Reuse verified by (provenance) | owner research relayed 2026-12-05 |

#### `ma_nfhl`: FEMA National Flood Hazard Layer (MassGIS-hosted)

| Field | Value |
|---|---|
| Source id | ma_nfhl |
| Publisher | FEMA; hosted by MassGIS |
| Required attribution | Federal Emergency Management Agency; hosted by Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services |
| Documentation / landing page | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer |
| Endpoint | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0 |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | verified live; returns geometry (polygon share computable); fields FLD_ZONE, ZONE_SUBTY, SFHA_TF, DFIRM_ID, VERSION_ID. Service description: updated monthly; includes LOMRs. Copyright text 'FEMA, MassGIS'. |
| Commercial reuse | verified |
| Reuse basis | Distributed by MassGIS under its general data policy (owner-verified); underlying data is FEMA federal flood data. Service-specific restriction: none found in metadata. |
| Reuse verified by (provenance) | owner research relayed 2026-12-05 (MassGIS policy); service metadata checked by BuildCheck |
| Disclaimer | Effective FIRM panels and Letters of Map Change at the FEMA Flood Map Service Center are authoritative. |

#### `ma_zone2`: MassDEP Approved Wellhead Protection Areas (Zone II), MassGIS-hosted

| Field | Value |
|---|---|
| Source id | ma_zone2 |
| Publisher | MassDEP; hosted by MassGIS |
| Required attribution | MassDEP; hosted by Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services |
| Documentation / landing page | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer |
| Endpoint | https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0 |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | verified live; fields ZII_NUM, PWS_ID, SUPPLIER, TOWN. A state water-supply layer; it is not a municipal aquifer-protection zoning overlay. |
| Commercial reuse | verified |
| Reuse basis | Distributed by MassGIS under its general data policy (owner-verified); no service-specific restriction found in metadata. |
| Reuse verified by (provenance) | owner research relayed 2026-12-05 (MassGIS policy) |

#### `newton_zoning`: City of Newton Zoning (MapServer layer 5) and overlays

| Field | Value |
|---|---|
| Source id | newton_zoning |
| Publisher | City of Newton GIS |
| Required attribution | City of Newton GIS |
| Documentation / landing page | https://www.newtonma.gov/government/information-technology/gis/gis-data-dictionary |
| Endpoint | https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer |
| Open-data repository | https://github.com/NewtonMAGIS/GISData |
| Layers used | {"zoning": 5, "village_center_overlay": 2, "local_historic_districts": 6, "city_floodplains": 1} |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | Query verified (polygon intersects, inSR 4326). Layer 5 field 'Zoning'; LastEdit null on sampled features; no service-level edit date, so data vintage unknown. Newton's FEMA copy (layer 7) withholds geometry; the statewide NFHL is used instead. |
| Commercial reuse | pending |
| Reuse basis | Newton publishes open GIS data. Its GitHub README (fetched by BuildCheck 2026-12-05) states the data 'are subject to the Massachusetts public record law' and are provided without warranty. No explicit commercial-reuse permission for the municipal service. |
| Reuse contact | gisinfo@newtonma.gov (published in the NewtonMAGIS/GISData README) |
| Reuse verified by (provenance) | pending: owner research 2026-12-05 + BuildCheck README check |

#### `cambridge_zoning`: Community Development Department Zoning Districts

| Field | Value |
|---|---|
| Source id | cambridge_zoning |
| Publisher | City of Cambridge GIS |
| Required attribution | City of Cambridge GIS |
| Documentation / landing page | https://www.cambridgema.gov/gis/gisdatadictionary/cdd/cdd_zoningdistricts |
| Dataset | https://data.cambridgema.gov/Planning/Community-Development-Department-Zoning-Districts/yc3q-q3hf |
| Endpoint | https://data.cambridgema.gov/resource/yc3q-q3hf.geojson |
| Metadata endpoint | https://data.cambridgema.gov/api/views/yc3q-q3hf.json |
| Metadata modified (reported) | 2026-10-05 |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | Socrata spatial query verified (intersects); 260 polygons; fields zone_type, zcode, pud_type; Socrata rowsUpdatedAt 2026-12-02; GIS metadata modification date 2026-10-05 (owner-reported). |
| Commercial reuse | verified |
| Licence | PDDL v1.0 |
| Reuse basis | Open Data Commons Public Domain Dedication and License v1.0 per official dataset page. |
| Reuse evidence URLs | https://www.cambridgema.gov/gis/gisdatadictionary/cdd/cdd_zoningdistricts, https://opendatacommons.org/licenses/pddl/1.0/ |
| Reuse verified by (provenance) | owner research relayed 2026-12-05. Note: Socrata API metadata for this dataset shows license=null (other Cambridge layers show PDDL there). |

#### `cambridge_overlays`: Cambridge Zoning Overlay Districts

| Field | Value |
|---|---|
| Source id | cambridge_overlays |
| Publisher | City of Cambridge GIS |
| Required attribution | City of Cambridge GIS |
| Documentation / landing page | https://www.cambridgema.gov/GIS/gisdatadictionary/CDD/CDD_ZoningOverlayDistricts |
| Dataset | https://data.cambridgema.gov/d/bxi3-5pn3 |
| Endpoint | https://data.cambridgema.gov/resource/bxi3-5pn3.geojson |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | spatial query verified; fields name, type, ordnum, article, overlap; rowsUpdatedAt 2026-12-02 |
| Commercial reuse | verified |
| Licence | PDDL v1.0 |
| Reuse basis | Socrata dataset metadata license: 'Open Data Commons Public Domain Dedication and License' (checked by BuildCheck 2026-12-05). |
| Reuse verified by (provenance) | BuildCheck (portal metadata), 2026-12-05 |

#### `cambridge_historic`: Cambridge Historic Districts

| Field | Value |
|---|---|
| Source id | cambridge_historic |
| Publisher | City of Cambridge GIS |
| Required attribution | City of Cambridge GIS |
| Documentation / landing page | https://www.cambridgema.gov/GIS/gisdatadictionary/Historical/HISTORICAL_HistoricDistricts |
| Dataset | https://data.cambridgema.gov/d/s26k-kx4t |
| Endpoint | https://data.cambridgema.gov/resource/s26k-kx4t.geojson |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | spatial query verified; field name; rowsUpdatedAt 2026-12-02 |
| Commercial reuse | verified |
| Licence | PDDL v1.0 |
| Reuse basis | Socrata dataset metadata license PDDL (checked by BuildCheck 2026-12-05). |
| Reuse verified by (provenance) | BuildCheck (portal metadata), 2026-12-05 |

#### `cambridge_ncd`: Cambridge Neighborhood Conservation Districts

| Field | Value |
|---|---|
| Source id | cambridge_ncd |
| Publisher | City of Cambridge GIS |
| Required attribution | City of Cambridge GIS |
| Documentation / landing page | https://www.cambridgema.gov/GIS/gisdatadictionary/Historical/HISTORICAL_NhoodConservationDist |
| Dataset | https://data.cambridgema.gov/d/njvn-npey |
| Endpoint | https://data.cambridgema.gov/resource/njvn-npey.geojson |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | spatial query verified; field name; rowsUpdatedAt 2026-12-02 |
| Commercial reuse | verified |
| Licence | PDDL v1.0 |
| Reuse basis | Socrata dataset metadata license PDDL (checked by BuildCheck 2026-12-05). |
| Reuse verified by (provenance) | BuildCheck (portal metadata), 2026-12-05 |

#### `cambridge_landmarks`: Cambridge Historical Landmarks and Easements

| Field | Value |
|---|---|
| Source id | cambridge_landmarks |
| Publisher | City of Cambridge GIS |
| Required attribution | City of Cambridge GIS |
| Documentation / landing page | https://www.cambridgema.gov/GIS/gisdatadictionary/Historical/HISTORICAL_LandmarksEasements |
| Dataset | https://data.cambridgema.gov/d/9vpk-eve9 |
| Endpoint | https://data.cambridgema.gov/resource/9vpk-eve9.geojson |
| Endpoint verified at | 2026-12-05 |
| Status / currency notes | spatial query verified; fields property_t, historic_n, address; rowsUpdatedAt 2024-07-31 |
| Commercial reuse | verified |
| Licence | PDDL v1.0 |
| Reuse basis | Socrata dataset metadata license PDDL (checked by BuildCheck 2026-12-05). |
| Reuse verified by (provenance) | BuildCheck (portal metadata), 2026-12-05 |

#### `ma_adu`: 760 CMR 71.00: Protected Use Accessory Dwelling Units

| Field | Value |
|---|---|
| Source id | ma_adu |
| Publisher | Executive Office of Housing and Livable Communities |
| Documentation / landing page | https://www.mass.gov/regulations/760-CMR-7100-protected-use-accessory-dwelling-units |
| Document | https://www.mass.gov/doc/760-cmr-71-protected-use-accessory-dwelling-units/download |
| Secondary reference | https://www.law.cornell.edu/regulations/massachusetts/760-CMR-71-03 |
| Status / currency notes | official regulation. Key provisions relayed by owner research 2026-12-05; BuildCheck could not fetch the text (mass.gov 403; cornell host not allowed). |
| Commercial reuse | not_applicable |
| Reuse basis | public law |

#### `ma_faq`: Accessory Dwelling Unit (ADU) FAQs

| Field | Value |
|---|---|
| Source id | ma_faq |
| Publisher | Executive Office of Housing and Livable Communities |
| Documentation / landing page | https://www.mass.gov/info-details/accessory-dwelling-unit-adu-faqs |
| Status / currency notes | official guidance; handoff states updated October 14 2026 (not re-verified: automated retrieval refused) |
| Commercial reuse | not_applicable |
| Reuse basis | public guidance |

#### `newton_adu`: Newton ADU guidance

| Field | Value |
|---|---|
| Source id | newton_adu |
| Publisher | City of Newton Planning |
| Documentation / landing page | https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu |
| Status / currency notes | official local guidance; provisions relayed by owner research 2026-12-05; not fetched by BuildCheck |
| Commercial reuse | not_applicable |
| Reuse basis | public guidance |

#### `newton_zo_671`: Newton Zoning Ordinance, Chapter 30, Section 6.7.1 (Accessory Dwelling Units)

| Field | Value |
|---|---|
| Source id | newton_zo_671 |
| Publisher | City of Newton |
| Documentation / landing page | https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135 |
| Status / currency notes | official ordinance; provisions relayed by owner research 2026-12-05; complete current text, amendments and exceptions not yet reconciled |
| Commercial reuse | not_applicable |
| Reuse basis | public law |

#### `cambridge_zoning_ordinance`: Cambridge Zoning Ordinance (current)

| Field | Value |
|---|---|
| Source id | cambridge_zoning_ordinance |
| Publisher | City of Cambridge Community Development Department |
| Documentation / landing page | https://www.cambridgema.gov/cdd/zoninganddevelopment/zoning/ordinance |
| Status / currency notes | identified; current ADU provisions not yet reconciled. Outdated pre-reform accessory-apartment rules must not be used. |
| Commercial reuse | not_applicable |
| Reuse basis | public law |


### 4. Fields retrieved and used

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

### 5. Currency and update frequency (as observed)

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

### 6. Known accuracy and completeness limitations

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

### 7. Outstanding permissions and verification

| # | Item | Who | Notes |
|---|---|---|---|
| D1 | **Newton GIS commercial reuse permission** for Zoning MapServer layers 5, 2, 6 and 1, including attribution wording | Owner to email gisinfo@newtonma.gov (BuildCheck has not sent anything) | Blocks Newton |
| D2 | Re-confirm the MassGIS general data policy text and record the exact quotation and URL | Owner or ChatGPT (browser) | Currently OWNER-RELAYED |
| D3 | Cambridge base zoning licence: the official page says PDDL (OWNER-RELAYED) but Socrata API metadata shows `license: null` | Owner or ChatGPT | Low risk; record a screenshot or quotation |
| D4 | Confirm that no service-specific terms restrict the MassGIS geocoder (MASSGIS_POINTS_PRO), including rate limits | Owner or ChatGPT | Not found in service metadata |
| D5 | Confirm required attribution and disclaimer wording for FEMA NFHL redistribution | ChatGPT | FEMA data is federal; the MassGIS hosting policy applies to the service |

### 8. Options to reach a compliant launch sooner

| Option | What changes | Quality impact | Assessment |
|---|---|---|---|
| **A. Cambridge first** (all data sources already `verified`) | Launch Cambridge only | Large: Cambridge has **no local rules configured**, so reports carry only state provisions | Data-ready but content-poor. Needs Cambridge rule research (R4) before it is worth $79 |
| **B. Newton without Newton GIS data** | Replace Newton zoning and overlays with a reuse-cleared alternative | Depends on the alternative | Candidates to research (UNVERIFIED): Newton's own open-data repository (github.com/NewtonMAGIS/GISData), whose README says data are "subject to the Massachusetts public record law"; MAPC Zoning Atlas; MassGIS statewide layers. None confirmed as current or commercially licensed |
| **C. Newton with reviewer-verified zoning** | Reviewer reads the district from Newton's public zoning map and records it with a citation; the engine stops redistributing Newton GIS geometry | Small; adds about 3-5 minutes of review per report | **Legal question for the owner:** whether stating a district fact sourced from a public city map is permissible without a licence. Not decided by BuildCheck |
| **D. Drop the Newton city floodplain layer (L1)** | Rely on the statewide NFHL for flood | Small: L1 returned nothing for all three samples; NFHL carries the FEMA zones | Still needs D1 for zoning |
| **E. Drop Newton village center overlay (L2)** | Omit | Small for single-family ADUs; possibly relevant in village centers | Still needs D1 for zoning |
| **F. Drop MassDEP Zone II** | Omit | Small | Already verified; no reason to drop |

**Recommendation:** pursue D1 (a Newton permission email) immediately. It is the cheapest unblocker. Hold option C as a fallback, subject to the owner's legal view. Do not launch Cambridge until its local rules are researched.


---

<!-- file: 04_EVIDENCE_LEDGERS/README.md -->

## 04 Evidence ledgers: how to use

For each sample, this folder contains:

- `<sample>_evidence.md`: human-readable ledger.
  1. Hypothetical inputs.
  2. Parcel match: geocoder candidates and parcel attributes.
  3. Fact-level table: finding, source, record ID, request number, raw fields, retrieval time, dataset currency, transformation, classification, limitations.
  4. Zoning and overlay intersections with shares.
  5. Floor-area and size arithmetic.
  6. How each issue was derived.
  7. The exact queries.
- `<sample>_evidence.csv`: the fact table as CSV.
- `raw_responses/<sample>/`: the recorded API responses the report used, numbered in request order, plus `manifest.json`.
  - Two metadata responses (the MassGIS layer description and the Cambridge Socrata view) are reduced to the fields BuildCheck uses, which removes dataset-owner contact metadata.
  - All other responses are verbatim.
  - Every file was scanned for owner names, mailing addresses, valuations, sale data and email addresses; none are present. The parcel query never requests those fields.
- `reproduce_findings.py`: **standalone** recomputation that does not import BuildCheck. It needs only `pip install shapely`; `pyproj` is optional, for a State Plane cross-check.
- `reproduce_output.txt`: its output, run on 2026-12-06 00:28 UTC with pyproj installed.

### Classification used
- **observed:** copied from a source field.
- **calculated:** deterministic computation on source data: area, overlap share, unit conversion, size arithmetic.
- **observed (absence):** the layer returned no intersecting feature. This is not proof that no constraint applies.
- **unknown:** not available.
- Nothing in the reports is inferred by a language model. The "Summary" section is produced by a deterministic template from these same facts, and each point cites its evidence.

### Key verification points

| Topic | Where to look | Result of independent recomputation |
|---|---|---|
| Floodplain overlap, 96 Olde Field Rd | `96-olde-field-rd-newton_evidence.md` §3; `raw_responses/96-olde-field-rd-newton/08_overlay_*.json` | AE (non-floodway) 88.72% + AE FLOODWAY 11.28% = 100% of the parcel in the SFHA; identical in EPSG:26986 |
| Historic district, 22 Lake Ave | `22-lake-ave-newton_evidence.md` §3; `06_overlay_*.json` | Auburndale LHD covers 100.00% of the parcel |
| Zoning classification | §3 in each ledger | SR3 100% (SR2 0.00%, boundary contact); SR1 100%; C-1 100% |
| Parcel match | §1 in each ledger | One exact PointAddress (score 100) per address; one parcel, matching town and assessor address. 90 Gore St also has a Subaddress "#1" at the same point |
| Floor area | §4 in each ledger | No regulatory GFA in any sample. Assessor RES_AREA and BLD_AREA are shown separately and never treated as regulatory |


---

<!-- file: 04_EVIDENCE_LEDGERS/96-olde-field-rd-newton_evidence.md -->

## Evidence ledger: 96 Olde Field Rd, Newton

Report ID `7e0fbfe3b2c9` · engine 0.2.0 · generated 2026-12-06T00:05:39+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

### Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | detached |
| Proposed ADU size | 750 sq ft |
| Principal dwelling GFA | null (not supplied) |

### 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.191213, y=42.315637 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 96 OLDE FIELD ROAD, NEWTON, MA, 02459 | 100 | PointAddress | NEWTON |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 81051 0073 | F_739695_2940195 | 207 | FEE | 96 | OLDE FIELD RD | 96 OLDE FIELD RD | 2026 |

### 2. Fact-level ledger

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

### 3. Zoning and overlay intersections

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

### 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": null, "basis": "missing_principal_gfa"}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA not supplied; project type covered: True; determination `not_determined`.
- **NEWTON-STANDARD** (source_supported_unreconciled): type `lesser_of`, max 1000 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA not supplied; project type covered: True; determination `not_determined`.
- **NEWTON-CONDITIONAL-1200** (source_supported_unreconciled): type `absolute`, max 1200 sq ft; computed limit 1200; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.
- **NEWTON-SP-1500** (source_supported_unreconciled): type `absolute`, max 1500 sq ft; computed limit 1500; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

### 5. Issues raised and how each was derived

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

### 6. Requests made (exact queries)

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


---

<!-- file: 04_EVIDENCE_LEDGERS/22-lake-ave-newton_evidence.md -->

## Evidence ledger: 22 Lake Ave, Newton

Report ID `72f000ad4551` · engine 0.2.0 · generated 2026-12-06T00:05:38+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

### Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | internal |
| Proposed ADU size | 600 sq ft |
| Principal dwelling GFA | 2364 sq ft, provenance `assessor_record` (copied from assessor RES_AREA by BuildCheck) |

### 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.246028, y=42.341751 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 22 LAKE AVENUE, NEWTON, MA, 02466 | 100 | PointAddress | NEWTON |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 43034 0003 | F_724821_2949676 | 207 | FEE | 22 | LAKE AVE  AUB | 22 LAKE AVE  AUB | 2026 |

### 2. Fact-level ledger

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

### 3. Zoning and overlay intersections

- Zoning `SR1`: share 1.0 (record 4012)
- Overlay `village_center_overlay`: no intersecting feature
- Overlay `local_historic_districts`: `Auburndale` share 1.0 (record 1)
- Overlay `city_floodplains`: no intersecting feature
- Overlay `fema_flood_zones`: no intersecting feature
- Overlay `zone2_wellhead`: no intersecting feature

Zoning vintage: null. Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map.
Sliver threshold: shares below 0.01 of parcel area are listed as slivers.

Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).

### 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": "assessor_record", "basis": "assessor_area_not_regulatory", "indicative_result": "within_state_size_threshold", "indicative_threshold_sqft": 900}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 900 → `within`; project type covered: True; determination `not_determined`.
- **NEWTON-STANDARD** (source_supported_unreconciled): type `lesser_of`, max 1000 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 1000 → `within`; project type covered: True; determination `not_determined`.
- **NEWTON-CONDITIONAL-1200** (source_supported_unreconciled): type `absolute`, max 1200 sq ft; computed limit 1200; result `within`; basis: absolute cap; project type covered: True; determination `not_determined`.
- **NEWTON-SP-1500** (source_supported_unreconciled): type `absolute`, max 1500 sq ft; computed limit 1500; result `within`; basis: absolute cap; project type covered: False; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

### 5. Issues raised and how each was derived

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

### 6. Requests made (exact queries)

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


---

<!-- file: 04_EVIDENCE_LEDGERS/90-gore-st-cambridge_evidence.md -->

## Evidence ledger: 90 Gore St, Cambridge

Report ID `7c3b9d8e4f5a` · engine 0.2.0 · generated 2026-12-06T00:05:40+00:00 by replaying responses recorded from the live sources (see retrieval times). Status: `draft_pending_review`.

### Hypothetical project inputs (NOT property records)

These were chosen by BuildCheck to exercise the report. They are not from the owner or any record.

| Input | Value |
|---|---|
| Project type | attached |
| Proposed ADU size | 900 sq ft |
| Principal dwelling GFA | 2954 sq ft, provenance `assessor_record` (copied from assessor RES_AREA by BuildCheck) |

### 1. Parcel match

Result: **resolved** (exact address point inside one parcel with matching assessor address). Address point used: x=-71.081881, y=42.371842 (WGS84).

Rules applied: accept only locator candidates of type PointAddress/Subaddress whose house number and normalized street equal the input and whose City equals the municipality; query the parcel layer at that point; keep POLY_TYPE FEE/TAX; require exactly one parcel (LOC_ID); require TOWN_ID to match; require the assessor ADDR_NUM/FULL_STR to match the input (village code suffix ignored).

| Candidate | Score | Type | City |
|---|---|---|---|
| 90 GORE STREET, CAMBRIDGE, MA, 02141 | 100 | PointAddress | CAMBRIDGE |
| 90 GORE STREET, #1, CAMBRIDGE, MA, 02141 | 100 | Subaddress | CAMBRIDGE |

| PROP_ID | LOC_ID | TOWN_ID | POLY_TYPE | ADDR_NUM | FULL_STR | SITE_ADDR | FY |
|---|---|---|---|---|---|---|---|
| 23-31 | F_769147_2960788 | 49 | FEE | 90 | GORE ST | 90 GORE ST | 2027 |

### 2. Fact-level ledger

Classification: *observed* = copied from a source field; *calculated* = deterministic computation on source data; *observed (absence)* = the layer returned no feature (not proof that no constraint applies); *unknown* = not available. No fact is inferred by a model.

| # | Reported finding | Source | Source record ID | Request # | Raw response fields | Retrieved | Dataset currency | Transformation | Classification | Limitations / conflicts |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Assessor site address: 90 GORE ST | ma_parcels | 23-31 | 2 | SITE_ADDR=90 GORE ST; FULL_STR=GORE ST; ADDR_NUM=90 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Trimmed SITE_ADDR; village code split from FULL_STR (text after a double space). | observed |  |
| 2 | Assessor parcel ID: 23-31 | ma_parcels | 23-31 | 2 | PROP_ID=23-31; MAP_PAR_ID=23-31 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | PROP_ID copied as-is. | observed |  |
| 3 | MassGIS parcel LOC_ID: F_769147_2960788 | ma_parcels | 23-31 | 2 | LOC_ID=F_769147_2960788 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 4 | Assessor use code: 101 Single Family Residential | ma_parcels | 23-31 | 2 | USE_CODE=101; USE_DESC=Single Family Residential | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | USE_CODE and USE_DESC concatenated. | observed |  |
| 5 | Dwelling units (assessor): 1 | ma_parcels | 23-31 | 2 | UNITS=1 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | 0 or blank reported as unknown; >1 with single-family code flagged as conflict. | observed |  |
| 6 | Year built (assessor): 1840 | ma_parcels | 23-31 | 2 | YEAR_BUILT=1840 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 7 | Residential living area, sq ft (assessor RES_AREA): 1981 | ma_parcels | 23-31 | 2 | RES_AREA=1981 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. Assessor living area, not regulatory GFA. | observed | assessor living area; NOT regulatory gross floor area |
| 8 | Building area, sq ft (assessor BLD_AREA): 2954 | ma_parcels | 23-31 | 2 | BLD_AREA=2954 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. Assessor building area, not regulatory GFA. | observed | assessor gross building area; definition differs from 760 CMR 71.00 GFA |
| 9 | Building style (assessor): ROW-END | ma_parcels | 23-31 | 2 | STYLE=ROW-END | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 10 | Stories (assessor): 2.5 | ma_parcels | 23-31 | 2 | STORIES=2.5 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 11 | Lot size (assessor): 0.0600 acres (= 2,614 sq ft) | ma_parcels | 23-31 | 2 | LOT_SIZE=0.06; LOT_UNITS=Acres | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Acres shown to 4 dp; sq ft = acres x 43,560, rounded. | calculated | assessor figure; not a survey |
| 12 | Zoning attribute in assessor record: C-1 | ma_parcels | 23-31 | 2 | ZONING=C-1 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is; informational only (official layer governs). | observed | assessor attribute, informational only; official zoning layer governs |
| 13 | Assessor fiscal year: 2027 | ma_parcels | 23-31 | 2 | FY=2027 | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Copied as-is. | observed |  |
| 14 | Mapped parcel area, sq ft (GIS, approximate): 2557 | ma_parcels | F_769147_2960788 | 2 | polygon geometry (02_parcel_at_point_f24aaf96.json); Shape__Area=438.15234375 (Web Mercator, unused) | 2026-12-06T00:04:06+00:00 | service edited 2026-11-27; assessor FY2027 | Parcel polygon projected to a local equirectangular plane (kx = 111,320 x cos(lat0) m/deg, ky = 110,574 m/deg); area m2 x 10.7639 = sq ft, rounded. Web Mercator Shape__Area is ignored. | calculated | computed from MassGIS parcel polygon; parcel maps are not survey-grade |
| 15 | Official zoning district(s): C-1 (100% of parcel) | cambridge_zoning | 35 | 5 | C-1: share=1.0 attrs={'zone_type': 'C-1', 'zcode': '35', 'pud_type': None} | 2026-12-06T00:05:40+00:00 | 2026-12-02 | Parcel polygon intersected with every returned district polygon; share = intersection area / parcel area in the local projection; same-code polygons merged; <1% shares listed as slivers. | calculated | Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. Cambridge GIS metadata reports a modification date of 2026-10-05. |
| 16 | Cambridge zoning overlay district: none intersecting in published layer | cambridge_overlays | null | 6 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 17 | Cambridge Historic District (historical commission review may apply): none intersecting in published layer | cambridge_historic | null | 7 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 18 | Cambridge Neighborhood Conservation District (commission review may apply): none intersecting in published layer | cambridge_ncd | null | 8 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 19 | Cambridge historical landmark or preservation easement: none intersecting in published layer | cambridge_landmarks | null | 9 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 20 | FEMA flood hazard zone (National Flood Hazard Layer): none intersecting in published layer | ma_nfhl | null | 10 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |
| 21 | MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply): none intersecting in published layer | ma_zone2 | null | 11 | features=[] (0 returned) | 2026-12-06T00:05:40+00:00 | null | Service returned no intersecting features for the parcel polygon. | observed (absence) | absence in a GIS layer is not a legal determination |

### 3. Zoning and overlay intersections

- Zoning `C-1`: share 1.0 (record 35)
- Overlay `cambridge_zoning_overlays`: no intersecting feature
- Overlay `local_historic_districts`: no intersecting feature
- Overlay `neighborhood_conservation_districts`: no intersecting feature
- Overlay `historic_landmarks`: no intersecting feature
- Overlay `fema_flood_zones`: no intersecting feature
- Overlay `zone2_wellhead`: no intersecting feature

Zoning vintage: 2026-12-02. Socrata rowsUpdatedAt; the portal notes this may not reflect the actual edit date. Cambridge GIS metadata reports a modification date of 2026-10-05.
Sliver threshold: shares below 0.01 of parcel area are listed as slivers.

Independent recomputation from the raw responses: see `reproduce_output.txt` (section for this sample).

### 4. Floor area and size arithmetic

State screen (deterministic): `{"state_size_threshold_sqft": null, "size_screen": "unknown", "eligibility": "not_determined", "note": "Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.", "source": "https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units", "principal_gfa_provenance": "assessor_record", "basis": "assessor_area_not_regulatory", "indicative_result": "within_state_size_threshold", "indicative_threshold_sqft": 900}`

- **MA-PROTECTED-USE** (source_supported_unreconciled): type `lesser_of`, max 900 sq ft, 50% of principal GFA; computed limit null; result `unknown`; basis: principal GFA source 'assessor_record' is not regulatory GFA; indicative limit 900 → `within`; project type covered: True; determination `not_determined`.

Formula: lesser_of limit = min(max_sqft, principal_GFA x pct / 100), computed only when GFA provenance is owner_measured, architect_plans or permit_record. Assessor-sourced GFA yields an *indicative* figure only and the official result stays `unknown`. Absolute limits compare the proposed size directly.

### 5. Issues raised and how each was derived

| Severity | Code | Text | Derivation |
|---|---|---|---|
| high | LOCAL_RULES_NOT_CONFIGURED | Local ADU rules for Cambridge are not configured in BuildCheck; only state provisions are summarised. Local rules may be more permissive. | configuration flag |
| high | DISTRICT_CLASSIFICATION_UNREVIEWED | Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. | policy flag (always raised until district classification is reviewed) |
| warning | RULESET_UNRECONCILED_MA-STATE-ADU | MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. | configuration flag (ruleset status) |
| warning | RULESET_UNRECONCILED_CAMBRIDGE-ADU | CAMBRIDGE-ADU v2026-12-05.1 is 'not_configured': no rule pathways are configured yet. Reviewer must verify. | configuration flag (ruleset status) |
| warning | GFA_FROM_ASSESSOR | Principal GFA came from an assessor record, which is not regulatory gross floor area. Indicative only: within state size threshold (indicative threshold 900 sq ft). | input provenance flag |

### 6. Requests made (exact queries)

POST requests carry their form parameters URL-encoded in the URL shown. Raw responses are in `raw_responses/90-gore-st-cambridge/`.

1. **MassGIS address locator** (geocoder) · GET · HTTP 200 · retrieved 2026-12-06T00:04:06+00:00 · features null · sha256 `8b9397c0b5432000…` · file `01_geocoder_9c2f98e4.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates?Address=90 GORE ST&City=Cambridge&Region=MA&outSR=4326&outFields=Match_addr,Addr_type,Score,City,Postal,AddNum,StPreDir,StName,StType,StDir,SubAddr&maxLocations=10&f=json`
2. **MassGIS tax parcels** (parcel_at_point) · GET · HTTP 200 · retrieved 2026-12-06T00:04:06+00:00 · features 1 · sha256 `a6520e6147ecfad3…` · file `02_parcel_at_point_f24aaf96.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query?geometry=-71.081881,42.371842&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,MAP_PAR_ID,LOC_ID,PROP_ID,POLY_TYPE,TOWN_ID,SITE_ADDR,ADDR_NUM,FULL_STR,LOCATION,CITY,ZIP,USE_CODE,USE_DESC,ZONING,YEAR_BUILT,BLD_AREA,RES_AREA,UNITS,NUM_ROOMS,STYLE,STORIES,LOT_SIZE,LOT_UNITS,FY,LAST_EDIT,Shape__Area&returnGeometry=true&outSR=4326&f=json`
3. **MassGIS parcel layer metadata** (parcel_layer_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `dc3d6262222bce03…` · file `03_parcel_layer_metadata_2f1144ad.json`  
   `https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0?f=json`
4. **Cambridge zoning dataset metadata** (zoning_metadata) · GET · HTTP 200 · retrieved 2026-12-06T00:04:18+00:00 · features null · sha256 `b3e6090c04528cb9…` · file `04_zoning_metadata_845a56a5.json`  
   `https://data.cambridgema.gov/api/views/yc3q-q3hf.json`
5. **Cambridge zoning districts** (zoning) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 1 · sha256 `17bcdc8b9d034237…` · file `05_zoning_229d1d8a.json`  
   `https://data.cambridgema.gov/resource/yc3q-q3hf.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
6. **Cambridge zoning overlay districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `06_overlay_7acbe3da.json`  
   `https://data.cambridgema.gov/resource/bxi3-5pn3.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
7. **Cambridge historic districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:07+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `07_overlay_90a494a5.json`  
   `https://data.cambridgema.gov/resource/s26k-kx4t.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
8. **Cambridge neighborhood conservation districts** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `08_overlay_82df58e2.json`  
   `https://data.cambridgema.gov/resource/njvn-npey.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
9. **Cambridge landmarks and easements** (overlay) · GET · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `5083a7843bc5f875…` · file `09_overlay_c47bf9d6.json`  
   `https://data.cambridgema.gov/resource/9vpk-eve9.geojson?$where=intersects(the_geom, 'POLYGON ((-71.0818181504989 42.3719297008323, -71.0818830559418 42.3716617305142, -71.0819768630343 42.371673733765, -71.0819131005959 42.3719424213154, -71.0818181504989 42.3719297008323))')&$limit=50`
10. **FEMA NFHL flood hazard zones** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:04:08+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `10_overlay_105a010a.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query?geometry={"rings": [[[-71.0818181504989, 42.3719297008323], [-71.0818830559418, 42.3716617305142], [-71.0819549364367, 42.371670882098], [-71.0819768630343, 42.371673733765], [-71.0819131005959, 42.3719424213154], [-71.0818181504989, 42.3719297008323]]], "spatialReference": {"wkid": 4326}}&geometryType=esriGeometryPolygon&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=true&outSR=4326&f=json`
11. **MassDEP Zone II wellhead protection** (overlay) · POST · HTTP 200 · retrieved 2026-12-06T00:04:11+00:00 · features 0 · sha256 `e7fff91cfcfcd253…` · file `11_overlay_b8f94f2d.json`  
   `https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query?geometry={"rings": [[[-71.0818181504989, 42.3719297008323], [-71.0818830559418, 42.3716617305142], [-71.0819549364367, 42.371670882098], [-71.0819768630343, 42.371673733765], [-71.0819131005959, 42.3719424213154], [-71.0818181504989, 42.3719297008323]]], "spatialReference": {"wkid": 4326}}&geometryType=esriGeometryPolygon&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=true&outSR=4326&f=json`


---

<!-- file: 05_STOREFRONT/STOREFRONT_REVIEW.md -->

## 05 Storefront prototype review

`buildcheck/storefront.py` (source in `06_ENGINEERING/source/`) is a **local-only prototype**. It has never been
deployed, has no payment provider and cannot charge anyone. The screenshots were taken on 2026-12-06 00:28 UTC from two
throwaway local servers on 127.0.0.1, each with a temporary database:

- one with the **release gate enforced** (the real configuration);
- one in **TEST MODE** (gate bypassed, every page labelled), used only to show checkout and order status, because the real gate refuses every order.

### Screens (desktop 1280 px and mobile iPhone 13 emulation)

| # | Screen | Mode | Files |
|---|---|---|---|
| 01 | Landing page: value proposition, $79 price, market status, sample report links, intake form | gate | `desktop_01_*`, `mobile_01_*` |
| 02 | Address and project intake, filled in | gate | `*_02_intake_filled.png` |
| 03 | Supported market, release gate closed: Newton | gate | `*_03_release_gate_blocked_newton.png` |
| 04 | Supported market, release gate closed: Cambridge | gate | `*_04_release_gate_blocked_cambridge.png` |
| 05 | Unsupported market ("Somewhere else") | gate | `*_05_unsupported_market.png` |
| 06 | Input validation error (GFA without provenance) | gate | `*_06_input_validation_error.png` |
| 07 | Sample report preview (first screen of the 22 Lake Ave HTML sample) | gate | `*_07_sample_report_preview_first_screen.png` |
| 08 | Landing in TEST MODE | test | `*_08_test_mode_landing.png` |
| 09 | Mock checkout (awaiting payment) | test | `*_09_mock_checkout_awaiting_payment.png` |
| 10 | Order confirmation and status after simulated payment | test | `*_10_order_confirmation_status_paid.png` |

`STOREFRONT_COPY.md` holds the exact visible text of every screen. `server_request_log.txt` shows what the
server logs: method, route pattern and status only, with no addresses or order IDs.

### Simulated, incomplete or not production-ready

| Area | Current state | Needed for production |
|---|---|---|
| Payment | **Simulated.** "Simulate payment" button; idempotency key per order; no card entry; no provider | Stripe Checkout (test mode first), verified webhook, refunds |
| Hosting | Python stdlib `wsgiref` on 127.0.0.1; refuses other hosts | Real WSGI server, TLS, domain, hosting decision (owner approval required) |
| Address check before payment | **Not done.** Intake validates the form and market only. Parcel resolution runs later (CLI), so a customer could pay for an address that resolves "not found" or "ambiguous" | Run parcel resolution at intake (cheap: 2 requests, about 1 s) and refuse unresolved addresses before payment |
| Fulfilment link | **None.** A paid order does not trigger research. The operator runs the CLI and advances status manually (`python -m buildcheck.storefront advance`) | Queue or manual runbook; report storage; delivery |
| Delivery | None. No email is sent (by design: no email without approval) | Manual email by the operator at first |
| Customer contact | **No email field is collected**, so delivery is impossible without adding one | Email capture plus consent copy |
| Order access | Unguessable order URL only; no account | Acceptable for a pilot |
| Legal pages | **No terms of sale, refund policy or privacy policy** | Required before taking money |
| Security | Autoescaping, CSP, no-store, no third-party scripts, POST for addresses. **No CSRF token, no rate limiting** | Add before public exposure |
| Storage | Local SQLite in `out/` (gitignored) | Managed storage and backups |
| Analytics | None (by design) | Privacy-safe funnel counts (visits, checkout starts, paid) per the handoff, without addresses |
| Market list | Newton, Cambridge, "Somewhere else". Boston cannot be selected in the UI (blocked server-side as excluded) | As is |
| Copy | Says "a reviewed report"; reports are reviewed only once the workflow is used. Shows "Release checks not yet passed" with internal reasons (the copy notes it appears in this local prototype only) | Customer-safe wording; hide internal reasons |
| Samples | Linked samples are unreviewed drafts with the DRAFT banner | Use approved samples once reviewed |
| Pricing | Fixed $79 constant (`PRICE_CENTS`) | $79-129 test plan per the handoff |


---

<!-- file: 05_STOREFRONT/STOREFRONT_COPY.md -->

## Storefront customer-facing copy (exact visible text)

_Captured 2026-12-06 00:28 UTC with Playwright `innerText` from the local prototype. Screens 01-07 use the real configuration (release gate enforced); 08-10 use TEST MODE, where the gate is bypassed and every page is labelled. Text is reproduced verbatim, including any wording that needs revision._

### 01_landing_pricing_markets_samples

Route: `/`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
BuildCheck: ADU public-record research for Massachusetts homes

A reviewed report on your property's public records: parcel data, mapped zoning district and overlays (historic, flood, water supply), the state and local ADU rule pathways that may apply, what is unknown, and questions to ask the city, each with its source.

$79

Markets
Newton: not yet taking orders
Cambridge: not yet taking orders
Sample reports
22 Lake Ave, Newton: local historic district (PDF)
96 Olde Field Rd, Newton: FEMA flood zone (PDF)
90 Gore St, Cambridge: no mapped overlays; local rules not yet configured (PDF)

Samples are unreviewed drafts and show exactly what the engine produces.

Check your address
Street address
City
Newton
Cambridge
Somewhere else
ADU type
detached
attached
internal
Proposed ADU size, sq ft (optional)
Main house gross floor area, sq ft (optional)
Where the floor area comes from
(not provided)
owner_measured
architect_plans
permit_record
assessor_record
other
Check availability

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 02_intake_filled

Route: `/`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
BuildCheck: ADU public-record research for Massachusetts homes

A reviewed report on your property's public records: parcel data, mapped zoning district and overlays (historic, flood, water supply), the state and local ADU rule pathways that may apply, what is unknown, and questions to ask the city, each with its source.

$79

Markets
Newton: not yet taking orders
Cambridge: not yet taking orders
Sample reports
22 Lake Ave, Newton: local historic district (PDF)
96 Olde Field Rd, Newton: FEMA flood zone (PDF)
90 Gore St, Cambridge: no mapped overlays; local rules not yet configured (PDF)

Samples are unreviewed drafts and show exactly what the engine produces.

Check your address
Street address
City
Newton
Cambridge
Somewhere else
ADU type
detached
attached
internal
Proposed ADU size, sq ft (optional)
Main house gross floor area, sq ft (optional)
Where the floor area comes from
(not provided)
owner_measured
architect_plans
permit_record
assessor_record
other
Check availability

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 03_release_gate_blocked_newton

Route: `/check`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
Not available yet

BuildCheck is not taking orders for Newton yet.

No order was created and nothing was charged.

Release checks not yet passed (shown in this local prototype only):
commercial reuse for 'City of Newton Zoning (MapServer layer 5) and overlays' is 'pending', not verified
MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release
NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release
0 of 3 required sample reports approved in review

Back

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 04_release_gate_blocked_cambridge

Route: `/check`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
Not available yet

BuildCheck is not taking orders for Cambridge yet.

No order was created and nothing was charged.

Release checks not yet passed (shown in this local prototype only):
MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled', not approved for release
CAMBRIDGE-ADU v2026-12-05.1 is 'not_configured', not approved for release
0 of 3 required sample reports approved in review

Back

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 05_unsupported_market

Route: `/check`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
Not available yet

BuildCheck does not cover this location yet. municipality 'Other' is not supported yet (supported: Newton, Cambridge)

No order was created and nothing was charged.

Back

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 06_input_validation_error

Route: `/check`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
BuildCheck: ADU public-record research for Massachusetts homes

A reviewed report on your property's public records: parcel data, mapped zoning district and overlays (historic, flood, water supply), the state and local ADU rule pathways that may apply, what is unknown, and questions to ask the city, each with its source.

$79

Markets
Newton: not yet taking orders
Cambridge: not yet taking orders
Sample reports
22 Lake Ave, Newton: local historic district (PDF)
96 Olde Field Rd, Newton: FEMA flood zone (PDF)
90 Gore St, Cambridge: no mapped overlays; local rules not yet configured (PDF)

Samples are unreviewed drafts and show exactly what the engine produces.

Check your address

Please check the form: principal GFA needs a provenance, one of ('owner_measured', 'architect_plans', 'permit_record', 'assessor_record', 'other').

Street address
City
Newton
Cambridge
Somewhere else
ADU type
detached
attached
internal
Proposed ADU size, sq ft (optional)
Main house gross floor area, sq ft (optional)
Where the floor area comes from
(not provided)
owner_measured
architect_plans
permit_record
assessor_record
other
Check availability

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 07_sample_report_preview_first_screen

Route: `/samples/22-lake-ave-newton.html`

```text
ADU public-record research

22 Lake Ave, Newton, Massachusetts · Report 72f000ad4551 · generated 2026-12-06T00:05:38+00:00 · engine 0.2.0

DRAFT, pending human review. Not for delivery to a customer.

What this is: a summary of public records about this property and the rules that may matter for an accessory dwelling unit (ADU). It is not a determination that an ADU is allowed or eligible, and it is not legal, engineering or permitting advice. Only the municipality can decide.

Project as submitted
Project type
internal
Proposed ADU size
600 sq ft
Principal dwelling GFA
2,364 sq ft (source: assessor_record)
Parcel match
resolved (exact address point inside one parcel with matching assessor address)
Summary

Drafted from the structured evidence in this report (template). Each point lists the evidence it relies on.

Address matched to an assessor parcel. Assessor parcel ID: 43034 0003; Assessor site address: 22 LAKE AVE AUB (assessor village code AUB); Assessor fiscal year: 2026. [Assessor parcel ID; Assessor site address; Assessor fiscal year]
Mapped official zoning district(s): SR1 (100% of parcel) (Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map.). [Official zoning district(s)]
Parcel intersects Local Historic District (exterior changes may need historic commission review): Auburndale (100% of parcel). [OVERLAY_LOCAL_HISTORIC_DISTRICTS]
Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. [DISTRICT_CLASSIFICATION_UNREVIEWED]
State protected-use ADU: the size comparison is unknown because required inputs are missing or unverified. [State protected-use ADU; Customer inputs]
Newton standard local ADU pathway: the size comparison is unknown because required inputs are missing or unverified. [Newton standard local ADU pathway; Customer inputs]
Newton conditional pathway (certain internal and detached ADUs): the proposed 600 sq ft is within the 1,200 sq ft size figure computed for this pathway. This is a size comparison only; no determination has been made. [Newton conditional pathway (certain internal and detached ADUs); Customer inputs]
Questions to ask the municipality
Please confirm how this applies to the property: State protections depend on the zoning district and applicable statutory conditions, not on the assessor's single-family property classification. Status: needs review; Official district(s): SR1. District classification for state protections has not been reviewed. [MA-STATE-ADU district_qualifies]
Please confirm how this applies to the property: Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. Status: unknown; not available from the public datasets used. [NEWTON-ADU lawful_occupancy]
Please confirm how this applies to the property: Separate height and setback requirements apply. Status: not evaluated; site-specific; not determinable from public GIS data. [NEWTON-ADU height_setbacks]
Please confirm how this applies to the property: Historic structure and historic district requirements may apply. Status: triggered; parcel intersects: Auburndale. [NEWTON-ADU historic_structure]
Please confirm how this applies to the property: Only certain internal and detached ADUs qualify; the qualifying conditions in Sec. 6.7.1 are not yet encoded. Status: not evaluated; condition not yet encoded; requires review. [NEWTON-ADU qualifying_conditions]
Please confirm how this applies to the property: Requires a discretionary special permit; findings and conditions are not encoded. Status: not evaluated; condition not yet encoded; requires review. [NEWTON-ADU special_permit_findings]
Caveats
Existing accessory structures, setbacks, lot coverage, deed restrictions and utility capacity are not in the public datasets used. [Missing information]
MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. [RULESET_UNRECONCILED_MA-STATE-ADU]
NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. [RULESET_UNRECONCILED_NEWTON-ADU]
Potential issues to look into
HIGH Parcel intersects Local Historic District (exterior changes may need historic commission review): Auburndale (100% of parcel). [OVERLAY_LOCAL_HISTORIC_DISTRICTS]
HIGH Whether this zoning district is a 'single-family residential zoning district' for state ADU protections has not been reviewed by BuildCheck. [DISTRICT_CLASSIFICATION_UNREVIEWED]
WARNING Zoning layer publishes no edit date; confirm district against the adopted zoning map. [ZONING_VINTAGE_UNKNOWN]
WARNING MA-STATE-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. [RULESET_UNRECONCILED_MA-STATE-ADU]
WARNING NEWTON-ADU v2026-12-05.1 is 'source_supported_unreconciled': source-supported research, not a reconciled ruleset. Reviewer must verify. [RULESET_UNRECONCILED_NEWTON-ADU]
WARNING Principal GFA came from an assessor record, which is not regulatory gross floor area. Indicative only: within state size threshold (indicative threshold 900 sq ft). [GFA_FROM_ASSESSOR]
INFO Assessor data is FY2026 (current is FY2027); recent changes may be missing. [PRIOR_FY_ASSESSOR]
INFO Proposed size is within the 1,200 sq ft size limit of 'Newton conditional pathway (certain internal and detached ADUs)' (Conditional pathway (qualifying conditions not yet encoded)). Size is one of several conditions; others are unverified or not encoded. [LOCAL_PATHWAY_SIZE_NEWTON-CONDITIONAL-1200]
State size screen (arithmetic only)
Result
unknown
State size threshold
unknown
Indicative only
within state size threshold (threshold 900 sq ft, from assessor area)
Eligibility
not determined

Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply. Rule: 760 CMR 71.00.

Property facts
Fact	Value	Source
Assessor site address	22 LAKE AVE AUB
assessor village code AUB
	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Assessor parcel ID	43034 0003	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
MassGIS parcel LOC_ID	F_724821_2949676	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Assessor use code	1010 Single Family Residential	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Dwelling units (assessor)	Unknown: units not recorded (0 or blank in assessor data)	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Year built (assessor)	1929	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Residential living area, sq ft (assessor RES_AREA)	2,364
assessor living area; NOT regulatory gross floor area
	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Building area, sq ft (assessor BLD_AREA)	3,647
assessor gross building area; definition differs from 760 CMR 71.00 GFA
	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Building style (assessor)	Colonial	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Stories (assessor)	2.75	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Lot size (assessor)	0.2548 acres (= 11,099 sq ft)
assessor figure; not a survey
	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Zoning attribute in assessor record	SR1
assessor attribute, informational only; official zoning layer governs
	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Assessor fiscal year	2026	MassGIS · record 43034 0003 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Mapped parcel area, sq ft (GIS, approximate)	12,029
computed from MassGIS parcel polygon; parcel maps are not survey-grade
	MassGIS · record F_724821_2949676 · retrieved 2026-12-06 · service edited 2026-11-27; assessor FY2026
Official zoning district(s)	SR1 (100% of parcel)
Newton's Zoning service publishes no edit date and sampled features have LastEdit null; data vintage unknown. Confirm against the official zoning map.
	City of Newton GIS · record 4012 · retrieved 2026-12-06 · vintage unknown
Village Center Overlay District	none intersecting in published layer
absence in a GIS layer is not a legal determination
	City of Newton GIS · retrieved 2026-12-06 · vintage unknown
Local Historic District (exterior changes may need historic commission review)	Auburndale (100% of parcel)	City of Newton GIS · record 1 · retrieved 2026-12-06 · vintage unknown
City floodplain/stream buffer (floodplain ordinance may apply)	none intersecting in published layer
absence in a GIS layer is not a legal determination
	City of Newton GIS · retrieved 2026-12-06 · vintage unknown
FEMA flood hazard zone (National Flood Hazard Layer)	none intersecting in published layer
absence in a GIS layer is not a legal determination
	FEMA; hosted by MassGIS · retrieved 2026-12-06
MassDEP Zone II wellhead protection area (water supply; local aquifer protection rules may apply)	none intersecting in published layer
absence in a GIS layer is not a legal determination
	MassDEP; hosted by MassGIS · retrieved 2026-12-06
Rule pathways (size arithmetic and conditions only)

Each pathway shows whether the proposed size fits that pathway's size limit and the status of its other conditions. No pathway result is a determination of eligibility.

MA-STATE-ADU v2026-12-05.1 · source supported unreconciled
Provisions below are source-supported research, not a reconciled legal ruleset. BuildCheck could not fetch the regulation text (mass.gov refuses automated access).

Pathway	Size	Conditions / exceptions
State protected-use ADU
Protected use under state law; some local regulation may still apply
760 CMR 71.00 (regulation landing page and text)
	unknown
principal GFA source 'assessor_record' is not regulatory GFA; indicative only: within 900 sq ft
	
needs review: State protections depend on the zoning district and applicable statutory conditions, not on the assessor's single-family property classification. (Official district(s): SR1. District classification for state protections has not been reviewed.)
not regulatory: The size threshold uses the principal dwelling's regulatory gross floor area; assessor living area is not a substitute. (GFA source 'assessor_record' is not regulatory GFA)
not triggered in published data: Floodplain and aquifer protection overlays can involve special permit pathways under specified conditions.
State law restricts municipalities from imposing owner-occupancy requirements on protected-use ADUs. [760CMR71, unverified research]
State law restricts parking requirements for protected-use ADUs. [760CMR71, unverified research]
Municipalities may adopt local regulations that are more permissive than the state protections. [760CMR71, unverified research]

NEWTON-ADU v2026-12-05.1 · source supported unreconciled
Source-supported research only. The complete current ordinance, amendments and exceptions have not been reconciled. Conditions for the 1,200 and 1,500 sq ft pathways are not yet encoded.

Pathway	Size	Conditions / exceptions
Newton standard local ADU pathway
Standard local pathway (review type to be confirmed against Sec. 6.7.1)
Newton Zoning Ordinance Ch. 30, Sec. 6.7.1
	unknown
principal GFA source 'assessor_record' is not regulatory GFA; indicative only: within 1,000 sq ft
	
unknown: Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. (not available from the public datasets used)
not evaluated: Separate height and setback requirements apply. (site-specific; not determinable from public GIS data)
triggered: Historic structure and historic district requirements may apply. (parcel intersects: Auburndale)

Newton conditional pathway (certain internal and detached ADUs)
Conditional pathway (qualifying conditions not yet encoded)
Newton Zoning Ordinance Ch. 30, Sec. 6.7.1
	within 1,200 sq ft limit
absolute cap; Whether a share-of-principal-GFA limit also applies has not been reconciled.
	
not evaluated: Only certain internal and detached ADUs qualify; the qualifying conditions in Sec. 6.7.1 are not yet encoded. (condition not yet encoded; requires review)
unknown: Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. (not available from the public datasets used)
triggered: Historic structure and historic district requirements may apply. (parcel intersects: Auburndale)

Newton special permit pathway (detached ADUs)
Special permit (discretionary)
Does not cover project type 'internal'
Newton Zoning Ordinance Ch. 30, Sec. 6.7.1
	within 1,500 sq ft limit
absolute cap; Whether a share-of-principal-GFA limit also applies has not been reconciled.
	
not evaluated: Requires a discretionary special permit; findings and conditions are not encoded. (condition not yet encoded; requires review)
unknown: Lawful occupancy requirements apply; lawful status of the existing dwelling is not available from public GIS data. (not available from the public datasets used)
triggered: Historic structure and historic district requirements may apply. (parcel intersects: Auburndale)
Newton does not require additional parking for an ADU. [NEWTON-ADU-GUIDE, unverified research]
Newton restricts short-term rental of ADUs. [NEWTON-ADU-GUIDE, unverified research]
Separate height, setback, lawful occupancy, historic structure and other requirements apply. [NZO-6.7.1, unverified research]
Missing information
Existing accessory structures, setbacks, lot coverage, deed restrictions and utility capacity are not in the public datasets used.
Suggested next steps with the municipality
Confirm the zoning district and any overlays with the City of Newton Planning & Development Department before design work.
Ask Newton Inspectional Services which permits (building, and any site plan review) an ADU of this type requires.
Have the principal dwelling's gross floor area measured as defined in 760 CMR 71.00 (assessor living area is not the regulatory figure).
Check the deed and any recorded restrictions, easements or condominium documents at the Middlesex South Registry of Deeds.
For anything other than an internal conversion, confirm setbacks and lot coverage with a surveyor or architect.
Contact the local historic district commission about review of new or altered structures before design work.
Source ledger
Source	Reuse terms and attribution
MassGIS address point geocoder (MASSGIS_POINTS_PRO)
MassGIS (Bureau of Geographic Information) · https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer
endpoint: https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates
	commercial reuse: verified
MassGIS general data policy (see ma_parcels); no service-specific restriction found in service metadata.
Attribution: Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services

760 CMR 71.00: Protected Use Accessory Dwelling Units
Executive Office of Housing and Livable Communities · https://www.mass.gov/regulations/760-CMR-7100-protected-use-accessory-dwelling-units
	commercial reuse: not applicable
public law

FEMA National Flood Hazard Layer (MassGIS-hosted)
FEMA; hosted by MassGIS · https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer
endpoint: https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0
	commercial reuse: verified
Distributed by MassGIS under its general data policy (owner-verified); underlying data is FEMA federal flood data. Service-specific restriction: none found in metadata.
Attribution: Federal Emergency Management Agency; hosted by Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services
Disclaimer: Effective FIRM panels and Letters of Map Change at the FEMA Flood Map Service Center are authoritative.

Massachusetts Property Tax Parcels (MassGIS Level 3 parcels joined to assessor records)
MassGIS (Bureau of Geographic Information) · https://www.mass.gov/info-details/massgis-data-property-tax-parcels
endpoint: https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0
	commercial reuse: verified
MassGIS general data policy permits redistribution and integration into commercial products, applications and derivative works, subject to service-specific restrictions.
Attribution: Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services
Disclaimer: Assessor's parcel mapping is a representation of property boundaries, not an authoritative source. The authoritative record of property boundaries is recorded at the registries of deeds and a legally authoritative map of property boundaries can only be produced by a professional land surveyor. (ArcGIS item licenseInfo, retrieved 2026-12-05)

MassDEP Approved Wellhead Protection Areas (Zone II), MassGIS-hosted
MassDEP; hosted by MassGIS · https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer
endpoint: https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0
	commercial reuse: verified
Distributed by MassGIS under its general data policy (owner-verified); no service-specific restriction found in metadata.
Attribution: MassDEP; hosted by Bureau of Geographic Information (MassGIS), Commonwealth of Massachusetts, Executive Office of Technology and Security Services

Newton ADU guidance
City of Newton Planning · https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu
	commercial reuse: not applicable
public guidance

Newton Zoning Ordinance, Chapter 30, Section 6.7.1 (Accessory Dwelling Units)
City of Newton · https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135
	commercial reuse: not applicable
public law

City of Newton Zoning (MapServer layer 5) and overlays
City of Newton GIS · https://www.newtonma.gov/government/information-technology/gis/gis-data-dictionary
endpoint: https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer
	commercial reuse: pending
Newton publishes open GIS data. Its GitHub README (fetched by BuildCheck 2026-12-05) states the data 'are subject to the Massachusetts public record law' and are provided without warranty. No explicit commercial-reuse permission for the municipal service.
Attribution: City of Newton GIS

Requests made for this report (9):

Retrieved (UTC)	Request	Status	SHA-256 (first 12)
2026-12-06T00:03:55+00:00	GET https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MASSGIS_POINTS_PRO/GeocodeServer/findAddressCandidates?Address=22+LAKE+AVE&City=Newton&Region=MA&outSR=4326&outFields=Match_addr%2CAddr_type%2CScore%2CCity…	200	d7845bbdce9d
2026-12-06T00:03:55+00:00	GET https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query?geometry=-71.246028%2C42.341751&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialR…	200	e8c4104a48b7
2026-12-06T00:04:18+00:00	GET https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0?f=json	200	dc3d6262222b
2026-12-06T00:03:56+00:00	POST https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/5/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.2457685603293%2C+42.3418297844853%5D%2C+%5B-71.245908928061…	200	088299e3a79e
2026-12-06T00:03:56+00:00	POST https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/2/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.2457685603293%2C+42.3418297844853%5D%2C+%5B-71.245908928061…	200	3cbf770661d3
2026-12-06T00:03:56+00:00	POST https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/6/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.2457685603293%2C+42.3418297844853%5D%2C+%5B-71.245908928061…	200	b15427dbe90f
2026-12-06T00:03:56+00:00	POST https://gisweb.newtonma.gov/server/rest/services/Zoning/MapServer/1/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.2457685603293%2C+42.3418297844853%5D%2C+%5B-71.245908928061…	200	6d57617e6ae4
2026-12-06T00:03:57+00:00	POST https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/FEMA/FEMA_National_Flood_Hazard_Layer/FeatureServer/0/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.24576856…	200	e7fff91cfcfc
2026-12-06T00:03:58+00:00	POST https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/IWPA_Zone2/FeatureServer/0/query?geometry=%7B%22rings%22%3A+%5B%5B%5B-71.2459889812918%2C+42.3419032227354%5D%2C+%5B-71.2457685603293%2C+42.3418297844…	200	e7fff91cfcfc
Limitations
This is public-record research, not a legal opinion, engineering assessment, survey or permit decision.
BuildCheck does not determine eligibility or approve any project. Only the municipality can do that.
Assessor parcel maps represent property boundaries approximately and are not an authoritative boundary record (MassGIS); the registry of deeds and a licensed surveyor are authoritative.
Assessor living or building area is not the regulatory gross floor area used by 760 CMR 71.00.
Absence of an overlay or constraint in a GIS layer is not proof that none applies.
Rulesets marked other than 'approved' are source-supported research that has not been reconciled with the complete current regulation or ordinance.
Data reflects the sources on the retrieval dates shown in the source ledger.
Reviewer checklist
☐ Parcel and address match confirmed on the MassGIS property viewer or assessor database.
☐ Zoning district(s) and overlays confirmed against the municipality's adopted zoning map.
☐ Each rule pathway, requirement and citation checked against current official text; unreconciled items labelled as such or removed.
☐ No statement implies approval, eligibility or a permit outcome.
☐ Each summary point, question and caveat is supported by the evidence it cites; nothing in the summary goes beyond the report body.
☐ Every property fact has a source or is marked unknown; at least three facts spot-checked against the source.
☐ Customer inputs (project type, sizes, GFA provenance) reflected correctly; missing-data items accurate.
☐ No unnecessary personal information (owner names, contact details) in the report.
☐ Review time recorded.
```

### 08_test_mode_landing

Route: `/`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
TEST MODE: release gate bypassed for local testing. Orders are marked as test orders.
BuildCheck: ADU public-record research for Massachusetts homes

A reviewed report on your property's public records: parcel data, mapped zoning district and overlays (historic, flood, water supply), the state and local ADU rule pathways that may apply, what is unknown, and questions to ask the city, each with its source.

$79

Markets
Newton: not yet taking orders (test orders allowed)
Cambridge: not yet taking orders (test orders allowed)
Sample reports
22 Lake Ave, Newton: local historic district (PDF)
96 Olde Field Rd, Newton: FEMA flood zone (PDF)
90 Gore St, Cambridge: no mapped overlays; local rules not yet configured (PDF)

Samples are unreviewed drafts and show exactly what the engine produces.

Check your address
Street address
City
Newton
Cambridge
Somewhere else
ADU type
detached
attached
internal
Proposed ADU size, sq ft (optional)
Main house gross floor area, sq ft (optional)
Where the floor area comes from
(not provided)
owner_measured
architect_plans
permit_record
assessor_record
other
Check availability

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 09_mock_checkout_awaiting_payment

Route: `/order/<id>`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
TEST MODE: release gate bypassed for local testing. Orders are marked as test orders.
Order ZMVCqQMGBow6D8Zh

Test order.

Status: Awaiting payment (mock checkout).
Newton · internal ADU · 600 sq ft proposed
Mock checkout

Total: $79

Simulate payment (no card, nothing charged)
History
2026-12-06T00:14:01+00:00: awaiting payment (order created)

Keep this page's link; it is the only way to see this order.

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```

### 10_order_confirmation_status_paid

Route: `/order/<id>`

```text
Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.
TEST MODE: release gate bypassed for local testing. Orders are marked as test orders.
Order ZMVCqQMGBow6D8Zh

Test order.

Status: Payment received (simulated). Research is queued.
Newton · internal ADU · 600 sq ft proposed
History
2026-12-06T00:14:01+00:00: awaiting payment (order created)
2026-12-06T00:14:01+00:00: paid (simulated payment mock_ab302095ead2)

Keep this page's link; it is the only way to see this order.

BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is reviewed by a person before delivery.
```


---

<!-- file: 06_ENGINEERING/ARCHITECTURE.md -->

## BuildCheck architecture overview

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

### Modules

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

### Data files
- `sources.json`: source registry (endpoints, reuse status, attribution, disclaimers). Read by the gate and the report.
- `rules/*.json`: rulesets (schema 1.0).
- `tests/fixtures/http/`: recorded live responses (re-recorded 2026-12-06), used by tests and samples.
- `samples/`: generated sample reports.
- `reviews/`: review log (empty: no report has been reviewed).

### External calls per report (measured)
- Newton: 9 requests: geocoder 1, parcel query 1, parcel layer metadata 1, Newton MapServer layers 5/2/6/1 (4), NFHL 1, Zone II 1.
- Cambridge: 11 requests: geocoder 1, parcel query 1, parcel layer metadata 1, Socrata zoning data + metadata (2), overlays, historic, NCD and landmarks (4), NFHL 1, Zone II 1.
- All are free public endpoints with no API key. BuildCheck sends no customer data other than the address and the parcel geometry.

### Design rules enforced in code
- Never guess: ambiguous or unmatched parcels stop the report (status `incomplete`).
- Every fact carries a source or is marked unknown.
- No code path produces "eligible", "approved" or "allowed". The interpretation validator bans these words.
- Assessor floor area is never treated as regulatory GFA.
- The release gate fails closed. Rulesets cannot be marked approved without a named reviewer.


---

<!-- file: 06_ENGINEERING/ENGINEERING_REVIEW.md -->

## BuildCheck engineering review

_Generated 2026-12-06 00:28 UTC. Engine version 0.2.0. All measurements below were taken in this session's cloud
development container. Nothing is estimated unless it is labelled **ASSUMPTION**._

Source code is in `source/` (the `buildcheck/` package, templates, PDF script and package scripts) and `tests/`.
See `ARCHITECTURE.md` for the module map, `README.md` for the original brief and `STATUS.md` for the sprint log.

### 1. Test results

**106 passed in 1.20s** (pytest, run in this session).

| File | Tests | Passed | Failed |
|---|---|---|---|
| tests/test_address.py | 11 | 11 | 0 |
| tests/test_engine.py | 29 | 29 | 0 |
| tests/test_gate_review.py | 10 | 10 | 0 |
| tests/test_interpret.py | 19 | 19 | 0 |
| tests/test_rulesets.py | 21 | 21 | 0 |
| tests/test_screening.py | 5 | 5 | 0 |
| tests/test_storefront.py | 11 | 11 | 0 |

Full verbose output: `test_results.txt`. Coverage: `coverage.txt` (summary below).

#### What the tests are based on

| Kind | Tests | What it means |
|---|---|---|
| **Recorded-live replay** | Most engine tests (`test_engine.py`), the three sample addresses plus others (102 Gore St, 7 Springfield St, 246 Walnut St, 1 Main St, the misspelt "33 Schol St"), parcel and zoning | Responses were recorded from the real public endpoints on 2026-12-06 and are replayed byte-for-byte (`tests/fixtures/http/`, 604 KB). They prove the logic on real data **as it was that day**. They do not detect upstream schema or data drift |
| **Artificial (stubbed)** | `SyntheticBranches` (3 tests: two parcels at one point, assessor address mismatch, parcel in another town); failure tests (simulated `ConnectionError`, `SourceError`, ArcGIS error body, replay miss) | Hand-built responses covering branches the real data does not exercise |
| **Pure logic** | `test_address.py`, `test_screening.py`, `test_rulesets.py` (schema rejection cases, evaluator outcomes, size arithmetic), `test_interpret.py` (validator rejects uncited points, invented numbers, banned words, foreign URLs) | No network involved |
| **Storefront** | `test_storefront.py` (11): gate refusal, unsupported/excluded markets, validation, idempotent mock payment, test-mode labelling, CSP header, log redaction | In-process WSGI calls; no browser |
| **Gate and review** | `test_gate_review.py` (10): fail-closed behaviour, approval requires reviewer, review recording | Uses temporary files |

#### Coverage

```
Name                       Stmts   Miss  Cover   Missing
--------------------------------------------------------
buildcheck/__init__.py         0      0   100%
buildcheck/address.py         75      0   100%
buildcheck/cli.py             36     36     0%   9-55
buildcheck/engine.py         229     15    93%   28-29, 38, 46, 99-100, 113-115, 124-125, 195, 205, 236-239
buildcheck/gate.py            52      2    96%   64, 75
buildcheck/http.py            98     14    86%   98, 104-117, 131-132
buildcheck/interpret.py      187      5    97%   164, 191-192, 267, 300
buildcheck/parcels.py         84      4    95%   89, 99, 105-106
buildcheck/provenance.py      36      1    97%   36
buildcheck/report.py          22     10    55%   22-32
buildcheck/review.py          94     31    67%   53, 131-160, 164
buildcheck/rules.py           29      0   100%
buildcheck/ruleset.py        117      8    93%   35, 37, 39, 52, 55, 58, 69, 71
buildcheck/screening.py        8      0   100%
buildcheck/storefront.py     211     36    83%   176, 186, 194, 227-228, 271, 306, 328-331, 335-360, 364
buildcheck/zoning.py         177     19    89%   58, 62-63, 100, 103, 113-115, 140, 192-198, 260-263
--------------------------------------------------------
TOTAL                       1455    181    88%
```

#### Coverage gaps that matter
- `cli.py` 0%: the command used to generate every report has no test. It was exercised manually for the samples.
- `report.py` 55%: PDF rendering is not tested (it needs Node and Playwright).
- `review.py` 67%: the CLI entry point is not tested; the recording function is.
- No live smoke test: nothing detects when an upstream layer renames a field or changes its schema. Each such change would degrade facts to "unknown" silently (or raise `SourceError`, depending on where it occurs).
- No property-based or fuzz testing of address normalisation.

### 2. Measured performance (no estimates)

Method: `scripts/qa_benchmark.py` (included). **Replay** runs the engine and HTML rendering against the recorded
responses (no network). **PDF** renders the HTML with headless Chromium. **Live** runs make the real requests to
the public endpoints. Live runs are few (n=2 per sample) because they load public services; treat them as
indicative, not as a latency distribution.

Measured 2026-12-06T00:12:48+00:00 on Linux x86_64, Python 3.13.18 (cloud development container; not a production host).

| Sample | Replay: engine + HTML (no network) | PDF render | Live end-to-end runs | Requests |
|---|---|---|---|---|
| 96-olde-field-rd-newton | 0.015 s (min 0.014, max 0.065, n=5) | 0.72 s | 5.49 s, 4.22 s | 9 |
| 22-lake-ave-newton | 0.007 s (min 0.007, max 0.008, n=5) | 0.47 s | 3.09 s, 1.98 s | 9 |
| 90-gore-st-cambridge | 0.007 s (min 0.007, max 0.009, n=5) | 0.47 s | 3.66 s, 18.67 s | 11 |

Raw data, including per-request timings: `benchmark.json`.

Observations:
- Report generation time is dominated by the public endpoints, not BuildCheck code.
- The slowest observed live run was 90 Gore St at 18.67 s: two Cambridge Socrata requests took 10.2 s and 5.9 s. The same requests took under 1 s in the other run.
- MassDEP Zone II took 2.7 s in one Newton run.
- The PDF render takes under 1 s after the browser launches.

#### External API calls per report (measured)

| Sample | Requests per report | By host |
|---|---|---|
| 96-olde-field-rd-newton | 9 | arcgisserver.digital.mass.gov: 3, services1.arcgis.com: 2, gisweb.newtonma.gov: 4 |
| 22-lake-ave-newton | 9 | arcgisserver.digital.mass.gov: 3, services1.arcgis.com: 2, gisweb.newtonma.gov: 4 |
| 90-gore-st-cambridge | 11 | arcgisserver.digital.mass.gov: 3, services1.arcgis.com: 2, data.cambridgema.gov: 6 |

No API keys are used. None of these services charges per request. Published rate limits were not found for any of
them (see `03_DATA_SOURCES`, item D4).

### 3. Costs

#### Measured
- **Spending to date: $0.** No services were purchased; no paid APIs are used.
- **Marginal data cost per report: $0** (free public endpoints, measured: 9 or 11 requests per report).
- **Compute per report:** under 0.1 s of CPU for the engine and HTML, plus under 1 s for the PDF, on the development container.

#### Not measured: ASSUMPTIONS to be confirmed by the owner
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

### 4. Review workflow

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

### 5. Failure modes and recovery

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

### 6. Known bugs and technical debt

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
