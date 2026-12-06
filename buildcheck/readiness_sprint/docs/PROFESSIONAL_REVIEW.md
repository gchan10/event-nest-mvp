# BuildCheck: request for professional review

_Prepared 6 December 2026 for a Massachusetts land-use attorney or zoning professional. Nothing in BuildCheck
has been professionally reviewed. All rulesets are unapproved and the commercial release gate is closed._

## What BuildCheck is

BuildCheck sells a $79 research report for one Newton or Cambridge property. The report summarizes public
records (parcel, zoning, FEMA flood, historic and water-supply mapping) and the ADU rules we have researched, then
gives the homeowner questions to ask the city. **It never states that an ADU is allowed.** Every report is
reviewed by a person before delivery.

## What we are asking

We are asking you to confirm or correct a short list of statements, and to tell us where our customer wording
overreaches. **We have deliberately narrowed the scope** to keep this review small:

| In scope now | Deferred: no review needed yet |
|---|---|
| The state protected-use ADU (760 CMR 71.00) | Newton's 1,200 sq ft conditional pathway |
| Newton's standard ADU pathway (Sec. 6.7.1) | Newton's 1,500 sq ft special-permit pathway |
| Whether Newton and Cambridge residence districts count as single-family residential zoning districts | Cambridge's local ADU provisions (not configured; reports say so) |
| The customer-facing wording listed in section E | |

The deferred pathways are already hidden from customers. Reports name them, but show no size comparison and
say their conditions have not been reconciled. We would come back to them only after the in-scope items pass.

**How to answer.** For each item, mark **Confirm**, **Correct** (with the right text or citation) or **Cannot
say** (and why). A pin-cite to the subsection is enough; no memo is needed. Items marked ★ block release.

**How the research was done.** Each statement was researched from the official sources linked below. Items
marked _relayed_ came from an outside reviewer's research. They are not yet independently confirmed, because the
mass.gov, newtonma.gov and Cornell LII pages refuse automated access from our research environment.

---

## A. Directly sourced facts: does the source say this?

| # | What BuildCheck states | Source we rely on | Your answer |
|---|---|---|---|
| A1 ★ | 760 CMR 71.00 is the state protected-use ADU regulation and is dated 31 January 2025 (_relayed_). We do not state an effective date. | [mass.gov 760 CMR 71.00](https://www.mass.gov/regulations/760-CMR-7100-protected-use-accessory-dwelling-units) | Confirm the date. What effective date should be shown? |
| A2 ★ | The state size limit for a protected-use ADU is the lesser of 900 sq ft or one-half of the principal dwelling's gross floor area. | 760 CMR 71.00 (subsection not pinned) | Confirm, and pin-cite. |
| A3 ★ | The comparison uses "gross floor area" as the regulation defines it, which differs from assessor living area. | [760 CMR 71.02](https://www.law.cornell.edu/regulations/massachusetts/760-CMR-71-02) | Confirm. Is there a short plain-English description of the definition we may quote? |
| A4 ★ | A single-family residential zoning district includes districts where single-family dwellings are allowed by right or by special permit (_relayed_). | 760 CMR 71.02 | Confirm the definition as paraphrased. |
| A5 | A municipality may require a special permit for an ADU in a flood or aquifer protection overlay. A mapped FEMA zone or Zone II area does not by itself establish that such a permit is required; that depends on the municipality's adopted overlay provisions (_relayed_). | [760 CMR 71.03](https://www.law.cornell.edu/regulations/massachusetts/760-CMR-71-03) | Confirm, including the "does not by itself" framing. |
| A6 | Municipalities are restricted from imposing owner-occupancy requirements, and restricted in parking requirements, for protected-use ADUs. | 760 CMR 71.03 | Confirm, and say whether "restricted" should be "prohibited" or carry exceptions (e.g. transit distance). |
| A7 | Municipalities may adopt rules more permissive than the state protections. | 760 CMR 71.00 (not pinned) | Confirm, and pin-cite. |
| A8 ★ | Newton standard pathway: an ADU of up to the lesser of 1,000 sq ft or 50% of the principal dwelling's gross floor area, for detached, attached and internal ADUs. | [Newton ZO Sec. 6.7.1, p.135](https://www.newtonma.gov/home/showpublisheddocument/29823/638887019852292948#page=135) | Confirm the figures, the GFA basis and the project types. Is any review (site plan, administrative) required? |
| A9 | Newton does not require additional parking for an ADU, and restricts short-term rental of ADUs. | [Newton ADU page](https://www.newtonma.gov/government/planning/zoning-and-development/zoning-updates/accessory-dwelling-units-adu) (guidance, not ordinance text) | Confirm, and give the ordinance section if one exists. |
| A10 | Separate height, setback, lawful-occupancy and historic requirements apply in Newton. We list them as "to confirm with the city" and do not evaluate them. | Sec. 6.7.1 | Confirm this list is complete enough for a homeowner's first conversation with the city. |

_Deferred (recorded, not shown to customers):_ Newton's conditional pathway carries a 50% GFA limitation, and
certain detached ADUs between 1,000 and 1,200 sq ft must meet existing-structure conditions (p.136, _relayed_).

## B. Deterministic calculations: is the arithmetic the right test?

| # | What the software does | Your answer |
|---|---|---|
| B1 ★ | Size limit = min(cap, percentage × principal GFA). The ADU is "within" the figure when proposed ≤ limit. The state cap is 900 sq ft at 50%; Newton's standard is 1,000 sq ft at 50%. | Is "≤" right (is a limit of exactly one-half inclusive)? Is anything else part of the size test? |
| B2 | A computed comparison is shown only when the homeowner's GFA comes from their own measurement, architect's plans or a permit record. Assessor figures give an "indicative" result only, labelled as such. | Is this distinction appropriate? Should owner-measured figures also be indicative only? |
| B3 | Flood percentages are the share of the mapped parcel polygon that falls inside FEMA zones (e.g. 88.72% AE and 11.28% AE floodway at 96 Olde Field Rd). We say they describe the lot, not a building footprint. | Any objection to presenting parcel-level percentages to a homeowner? |
| B4 | Overlaps under 1% of the lot are treated as mapping slivers, not hits. Assessor and mapped lot areas that differ by more than 5% are flagged, without choosing either. | Acceptable thresholds for a research report? |

## C. Unresolved interpretation questions

| # | Question | Where it matters |
|---|---|---|
| C1 ★ | Where Newton's standard pathway is more permissive than the state (1,000 vs 900 sq ft), may we present both side by side, as we do now, without saying which governs? | Every Newton report, page 3 |
| C2 | For an internal ADU in a local historic district, we say exterior changes such as a new entrance, egress windows, stairs or equipment *may* need historic commission review. Is that accurate under G.L. c.40C and Newton's ordinance? Does an internal ADU with no exterior change need any review? | 22 Lake Ave (Auburndale LHD) |
| C3 | For a lot partly in the regulatory floodway, we avoid saying construction is prohibited or that a special permit is required. We ask the homeowner to confirm with the city which floodplain provisions apply. Is that the right level of caution, or does Newton's floodplain overlay clearly restrict accessory structures in the floodway? | 96 Olde Field Rd |
| C4 | Newton's "lawful occupancy" condition: what must a homeowner show, and is it fair to say this cannot be checked from public GIS data? | Newton reports |

## D. District classification questions

State protections depend on the lot being in a single-family residential zoning district (A4). BuildCheck
reports the official district code and does not decide this. Please mark each district:

| District | Single-family allowed by right? | By special permit? | Counts for 760 CMR 71? |
|---|---|---|---|
| Newton SR1, SR2, SR3 (Single Residence) | | | |
| Newton MR1, MR2, MR3 (Multi Residence) | | | |
| Cambridge Residence A-1, A-2, B | | | |
| Cambridge Residence C, C-1, C-1A, C-2 | | | |

| # | Question |
|---|---|
| D1 ★ | Once the table is filled in, may the report say "this district is a single-family residential zoning district for the state ADU regulation" for confirmed districts? Today it only quotes the definition. |
| D2 | For a lot split between two districts (BuildCheck flags these), which district governs? Or should we always refer the homeowner to the city? |

## E. Disclaimer and scope questions

| # | Item for review |
|---|---|
| E1 ★ | **Page-1 disclaimer:** "This report summarizes public records and researched rules. It does not determine whether an ADU is allowed, is not legal, engineering or survey advice, and does not replace the city's review." Is this sufficient for a $79 consumer product in Massachusetts? |
| E2 | **Floodway explanation shown to customers:** "The stream channel and adjacent land that must be kept open to carry the base (1%-annual-chance) flood; floodways usually carry the strictest floodplain limits." **Flood headline:** "These are mapped hazards, not a finding that a particular permit is required." Accurate and appropriately hedged? |
| E3 | **Departments named in action plans:** Newton Planning & Development Department; Newton Inspectional Services Department; Newton Historical Commission / the commission for the local historic district; Cambridge Community Development Department (zoning staff); Cambridge Inspectional Services Department; Cambridge Historical Commission. Are these the right first contacts for each question? |
| E4 | **Labels:** requirements are marked "Researched" (taken from the cited source) or "Confirm" (must be checked with the city). Is "Researched" acceptable before your review, or should every item read "Confirm" until you approve it? |
| E5 | **Scope:** is it acceptable to sell a Cambridge report that covers the state rules only and states clearly that Cambridge's local ADU rules are not covered? |
| E6 | **Draft policies** (storefront pages /terms, /refund and /privacy). These include a full refund whenever BuildCheck cannot produce a reliable report. They need counsel review before any sale, especially the limitation-of-liability placeholder. |

---

## What happens with your answers

- **Confirmed items** are recorded in the ruleset with your name and date. The ruleset is marked approved only
  when every ★ item in its jurisdiction is confirmed.
- **Corrected items** change the ruleset and the sample reports. You would see the revised samples before approval.
- **The release gate stays closed** until both rulesets are approved and three sample reports have passed human
  review. Data-reuse permission for Newton GIS must also be confirmed.

**Minimum to unlock Newton:** A1–A4, A8, B1, C1, D1 (Newton rows) and E1, which is 9 items. **Cambridge
additionally needs** D1 (Cambridge rows) and E5.

The full machine-generated regulatory verification matrix
(`regulatory_verification_matrix.csv`) maps every encoded rule element to these question numbers.
