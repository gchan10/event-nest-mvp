# BuildCheck commercial readiness assessment

_Generated {{GENERATED}}. The release gate was evaluated live by `gate.check_release()` when this package was
built. It is **closed for every market**, and nothing in this package changes that._

## 1. Verdict

**BuildCheck is not ready to take a paid order.** The engineering is sound for a pilot: deterministic, cited,
fail-closed and tested. But the product a customer would receive today does not yet answer the question they
would be paying for ("Can I build an ADU here, and how big?") with enough confidence or clarity to justify $79.

Three gaps decide this:

1. **No reviewed rules.** Every ruleset is unverified, and the central legal question (does this zoning district qualify for state ADU protection?) is flagged "unreviewed" in every report.
2. **No Newton data permission.** Newton is the only market with local rules encoded, and its zoning data reuse is pending.
3. **Customer-facing presentation.** Reports read like an internal audit trail: codes, statuses, "Reviewer must verify". A homeowner is likely to find them confusing.

## 2. Release gate status (live)

{{GATE}}

## 3. Blockers by category

### Owner decisions and actions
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

### External permission
| # | Blocker | Status |
|---|---|---|
| P1 | Newton GIS commercial reuse for Zoning MapServer layers 5, 2, 6 and 1 (D1) | **Pending: blocks Newton** |
| P2 | Record the MassGIS policy quotation (D2); confirm no geocoder-specific terms or rate limits (D4) | Low risk; documentation |
| P3 | Cambridge base zoning licence discrepancy (official page PDDL vs Socrata API `license: null`) (D3) | Low risk |

### Professional review
| # | Blocker |
|---|---|
| PR1 | Reconcile MA-STATE-ADU against 760 CMR 71.00 and G.L. c. 40A; set effective dates; sign off (R1) |
| PR2 | Reconcile NEWTON-ADU against current Sec. 6.7.1, including the conditional and special-permit pathways (R2) |
| PR3 | District classification table: which Newton districts are "single-family residential zoning districts" (R3). **This is the core value of the report** |
| PR4 | Approve or rewrite all engine-level wording (overlay labels, next steps, disclaimers) (R5) |
| PR5 | Floodplain and floodway effect on ADUs (96 Olde Field Rd type cases) and historic district interaction (22 Lake Ave type cases) |

### Research
| # | Blocker |
|---|---|
| RS1 | Cambridge current ADU provisions after its 2025 reforms (BC-BACKGROUND lead, unverified) |
| RS2 | Newton dimensional standards for ADUs (setbacks, height, lot coverage), at least as a cited summary |
| RS3 | Newton historic review process for ADUs (LHD commission vs demolition delay) |
| RS4 | A replacement for Newton GIS if the permission is refused (option B in `03_DATA_SOURCES`) |

### Engineering (small; mostly copy and guards)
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

## 4. Fastest path: Newton or Cambridge?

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

## 5. Minimum work for the first paid order (Newton)

1. P1: Newton permission granted (or option C approved by the owner).
2. PR1-PR3: state and Newton rules reconciled; district classification table; rulesets marked approved with reviewer names.
3. E1, E2, E3: customer-safe copy; address check before payment; email capture.
4. O5: terms, refund policy and privacy policy published.
5. Three reports reviewed and approved through the review CLI (gate requirement), with review minutes recorded.
6. E4 and E5: real checkout and hosting, **only after the owner approves spending and deployment**.
7. E6: manual fulfilment runbook. The owner delivers the PDF by email.

### Can be deferred past the first order
- Maps and parcel graphics.
- Any language-model presentation layer (the deterministic template is sufficient).
- Cambridge.
- Automatic fulfilment, accounts, analytics dashboards.
- Dimensional analysis (cite the standards and say they were not evaluated), State Plane projection fix, PDF without Node.
- Pricing experiments beyond a single price.

## 6. Effort (ESTIMATES, not measurements)

| Workstream | Estimate | Dependency |
|---|---|---|
| Engineering E1-E8 | about 5-8 working days | None; can start after the owner approves scope |
| Professional review PR1-PR4 | Unknown; depends on the reviewer. Plausibly 1-3 weeks elapsed | O2 |
| Newton permission P1 | Unknown; external | O1 |
| Owner legal pages O5 | 1-2 days with templates plus review | — |
| **Elapsed to first paid order** | **Unlikely to be under 3-4 weeks**, set by P1 and PR1-PR3 rather than engineering | |

## 7. Spending

- **To date: $0** (measured: no purchases, no paid APIs).
- **Launch, one-off (ASSUMPTIONS):** professional regulatory review (largest unknown: several hundred to a few thousand dollars); domain about $10-20 per year; legal page templates $0-200.
- **Running (ASSUMPTIONS):** hosting about $5-25 per month; card processing about $2.59 per $79 order; reviewer time 20-40 minutes per report (not yet measured).

See `06_ENGINEERING/ENGINEERING_REVIEW.md` section 3 for the basis of each figure.

## 8. Critical risks

### Refund risks
- **"So can I build it?"** Every report ends in "not determined", "needs review", "unknown". A customer who expected an answer will feel the report did not deliver. This is the largest refund risk, and the product cannot remove it by design; it can only set expectations before payment.
- **Address resolves after payment:** a customer pays, then the parcel is "not found" or "ambiguous" (condos, new construction, unusual addresses). Today the order would need a manual refund. Fix: E2.
- **Regulatory GFA is required but most homeowners do not know it.** Without it, every size result is "unknown" or "indicative". The intake form must explain this before payment.
- **Condominiums and two-family homes:** the report flags but cannot resolve them.
- **Stale or wrong data:** Newton assessor data is one fiscal year old; Newton zoning has no published date. A customer who later finds a conflict will ask for a refund.

### Misunderstanding risks
- **Floodway under-communicated:** 96 Olde Field Rd shows "AE 89%" and "AE FLOODWAY 11%". A homeowner may read "11% floodway" as minor. Floodway restrictions can effectively prohibit new structures in that part of the lot, and the whole parcel is in the SFHA. The report does not say this.
- **Size comparisons read as outcomes:** "within the 1,500 sq ft figure" for a special-permit pathway whose findings are not encoded can be read as "I can build 1,500 sq ft". The report does add "This is a size comparison on..." as a caveat, but the headline comparison comes first.
- **Jargon:** "source_supported_unreconciled", "RULESET_UNRECONCILED", "Status: needs review", "Reviewer must verify". A customer may conclude the report is unfinished. In effect, it is.
- **"Draft" banner** on samples used for marketing.
- **Historic district:** "may need historic commission review" understates that exterior work in a Local Historic District normally requires a certificate before a building permit. That statement itself needs professional confirmation before it is used.
- **Absence findings** ("no overlay found") may be read as clearance, despite the caveat.

### Value risks
- The free alternative is calling the city planning office, which can answer the district question authoritatively, often at no cost. BuildCheck's value must be speed, clarity and the consolidated checklist, which the current presentation does not deliver.
- Without a reviewed district classification, the report cannot say whether state protections apply. That is the single most valuable statement it could make.
- Without dimensional standards (setbacks, coverage), small-lot owners (90 Gore St: about 2,557 sq ft mapped) get no help with what usually decides feasibility.
- The total addressable volume in two towns is small. The pilot should be treated as a willingness-to-pay test, not a business.
- **Liability perception:** even with disclaimers, a wrong district or rule statement in a paid report is a reputational and possibly legal risk. Professional review exists to manage this.

## 9. Suggested validation experiment (once the minimum work is done)

- Newton only, one price ($79), 10-20 orders, manual fulfilment within a stated turnaround.
- Before payment: show a full sample, state plainly "this report does not tell you whether you will get a permit", and require the GFA explanation to be acknowledged.
- Measure: visits → intake → checkout → paid; refund requests and reasons; review minutes per report; customer follow-up questions.
- Stop or rethink if refunds exceed about 10% or review time makes the unit economics negative. These thresholds are ASSUMPTIONS for the owner to set.
