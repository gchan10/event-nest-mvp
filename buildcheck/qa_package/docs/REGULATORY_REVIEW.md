# BuildCheck regulatory review package

_Generated {{GENERATED}} from the live configuration on branch `claude/tender-faraday-grnflq`._

This document is self-contained. It lists every regulatory assertion BuildCheck currently makes, where each
came from, how it is evaluated, and what must be checked before any of it can be sold. **No rule in BuildCheck is
approved.** Nothing here should be read as a legal conclusion.

## 1. Provenance labels used in this document

| Label | Meaning |
|---|---|
| **RELAYED** | Provided to BuildCheck by the project owner (relaying ChatGPT research, 2026-12-05). BuildCheck could not open the primary text: mass.gov, newtonma.gov and cambridgema.gov refuse automated requests, and BuildCheck did not try to get around that. |
| **BC-OBSERVED** | Seen directly by BuildCheck in a machine-readable response (API metadata, GIS attributes). |
| **BC-BACKGROUND** | Background knowledge BuildCheck's engineer included to help research. It has **not** been checked against a primary source. Treat it as a lead, not a fact. |
| **ENGINE-TEXT** | Wording hard-coded in BuildCheck's engine or templates (not in a ruleset file). These are also regulatory assertions and need review. |

## 2. Summary of status

| Jurisdiction | Ruleset | Version | Status | Approved for release | Pathways | Requirements |
|---|---|---|---|---|---|---|
{{RULESET_SUMMARY}}

- **State (MA-STATE-ADU):** encoded from RELAYED research on 760 CMR 71.00. Not reconciled against the full text. The central question every report leaves open is whether the parcel's zoning district counts as a "single-family residential zoning district" for state protections. Every report currently flags this as unreviewed.
- **Newton (NEWTON-ADU):** encoded from RELAYED research on Newton Zoning Ordinance Ch. 30 Sec. 6.7.1 and the Newton ADU guidance page. Three pathways are encoded: standard (lesser of 1,000 sq ft or 50%), conditional 1,200 sq ft and special permit 1,500 sq ft. The qualifying conditions for the 1,200 and 1,500 sq ft pathways are **not encoded**. Whether a percentage-of-GFA limit also applies to them is unknown.
- **Cambridge (CAMBRIDGE-ADU):** deliberately `not_configured`. No local rule is applied. Historical pre-reform accessory-apartment rules must not be used.

## 3. How rules are evaluated (deterministic logic)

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

## 4. Complete ruleset configurations

The machine-readable files are in `rules/` (identical content). They are rendered here for convenience.

{{RULESETS}}

## 5. Engine-level regulatory assertions (ENGINE-TEXT, outside the ruleset files)

These appear in reports but are hard-coded in Python or templates. They need the same verification.

{{ENGINE_ASSERTIONS}}

## 6. Regulatory verification matrix

Also provided as `regulatory_verification_matrix.csv`. "Release impact" says whether the item, if wrong, would block a commercial launch:
- **BLOCKING:** must be verified before release.
- **HIGH:** material to the customer's decision.
- **MEDIUM:** misleading if wrong, but caveated.
- **LOW:** wording.

{{MATRIX}}

## 7. Authoritative sources to consult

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

## 8. Unresolved questions requiring research

### State (760 CMR 71.00 and G.L. c. 40A)
1. **Effective dates.** The ruleset has `effective_date: null`. BC-BACKGROUND: the statutory ADU protection is understood to have taken effect on 2 February 2025, with 760 CMR 71.00 promulgated around then. Confirm both dates and any amendments since.
2. **District classification.** What exactly is a "single-family residential zoning district" under 760 CMR 71.02? Does a district that allows two-family or multifamily uses as of right still qualify? Classify each Newton district (SR1, SR2, SR3, MR1-MR3, BU*, MU*, VC*) and each Cambridge district (e.g. C-1, A-1, B, C) for the parcels BuildCheck serves.
3. **Size rule.** Confirm the "lesser of 900 sq ft or 50% of the GFA of the principal dwelling" wording and the 760 CMR 71.02 definition of Gross Floor Area. Is GFA measured including or excluding basements, attics and garages? What happens when the principal dwelling is small (for example, GFA under 1,800 sq ft)?
4. **Permitted restrictions.** Confirm the exact limits on owner-occupancy requirements, parking (including any distance-to-transit rule) and the list of "reasonable regulations" a municipality may still impose: site plan review, dimensional standards, short-term rental restrictions, design standards.
5. **Floodplain and aquifer.** What are the exact conditions under which a municipality may require a special permit in floodplain or aquifer protection overlays? Does a FEMA SFHA alone qualify, or only a local floodplain overlay district? Does a MassDEP Zone II qualify without a local aquifer overlay?
6. **Number of units.** Confirm that the protection covers one ADU per lot. Is there any rule on an existing second unit (relevant to 102 Gore St, where the assessor shows UNITS=2 with a single-family use code)?
7. **Condominiums.** Who must consent when a parcel holds multiple assessor records? The ENGINE-TEXT says ADU rights "usually require all owners/association consent". That is unverified.
8. **Historic districts.** How do the state protections interact with local historic district review under G.L. c. 40C?

### Newton (Sec. 6.7.1 and guidance)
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

### Cambridge
19. What are the current ADU provisions (post-reform)? BC-BACKGROUND: Cambridge is reported to have adopted citywide residential zoning changes in 2025. Confirm whether and how this changes ADU treatment, and whether any Cambridge district remains a "single-family residential zoning district" for state purposes.
20. Which Cambridge historical commission reviews apply to ADUs in historic districts, neighborhood conservation districts and landmarks?
21. Confirm the meaning of district codes (for example C-1) for ADU purposes.

### Cross-cutting
22. Confirm both municipalities record deeds at the Middlesex South Registry of Deeds (ENGINE-TEXT next step).
23. Confirm the wording of every overlay label in section 5 ("may need historic commission review" and similar).

## 9. Decisions preventing commercial release

| # | Decision or action | Owner | Effect if not done |
|---|---|---|---|
| R1 | A qualified reviewer reconciles MA-STATE-ADU against 760 CMR 71.00 and c. 40A, then records `reviewed_by` and sets status `approved` | Professional review (attorney or zoning consultant) | Gate stays closed in both towns |
| R2 | Reconcile NEWTON-ADU against current Sec. 6.7.1, including the 1,200/1,500 conditions. Decide whether to show unencoded pathways at all, or drop them until encoded | Professional review + owner decision | Newton stays closed |
| R3 | A district classification table for Newton (and Cambridge, if pursued): which districts are "single-family residential zoning districts" | Professional review | Every report keeps a HIGH "unreviewed" flag, which is the core question customers pay for |
| R4 | Cambridge: research and encode the current provisions, or exclude Cambridge from launch | Owner decision + research | Cambridge stays closed |
| R5 | Approve or replace all ENGINE-TEXT wording (section 5) | Reviewer | Unverified statements reach customers |
| R6 | Decide whether to show pathway size comparisons when the pathway's other conditions are unencoded (for example, "within the 1,500 sq ft figure" for a special-permit pathway) | Owner decision | Customers may read a size comparison as a likely outcome |
