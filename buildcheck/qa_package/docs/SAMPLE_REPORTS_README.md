# 01 Sample reports: read me first

These are the **actual current outputs** of the BuildCheck engine (v{{ENGINE}}) for three real residential
properties. They have **not** been edited, improved or selected for this review. Each report exists in three forms:

- `*.pdf`: what a customer would receive.
- `*.html`: the same content; links are clickable.
- `*.json`: the complete structured output: every fact with its source query, retrieval time and record ID;
  rule pathways; the interpretation layer's cited summary; the request ledger; and the source registry entries used.

All three were generated on {{GENERATED_AT}} by replaying responses recorded from the live public sources that
day. Running the engine live gives the same output while the sources are unchanged; see
`06_ENGINEERING/benchmark.json` for live runs.

## What is real and what is hypothetical

| Element | Real property record? | Notes |
|---|---|---|
| Address, parcel, assessor facts, zoning district, overlays, flood zones | **Yes**: public records, cited per fact | See `04_EVIDENCE_LEDGERS/` |
| **Project type** | **No: hypothetical** | Chosen by BuildCheck to exercise different pathways |
| **Proposed ADU size** | **No: hypothetical** | Chosen by BuildCheck |
| **Principal dwelling GFA** | **No: copied from assessor fields by BuildCheck** and labelled `assessor_record` | 22 Lake Ave used assessor RES_AREA (2,364); 90 Gore St used assessor BLD_AREA (2,954). This inconsistency is noted as a QA finding. 96 Olde Field Rd: not supplied |

{{INPUT_TABLE}}

In the reports, these inputs appear under **"Project as submitted"**. A real customer would supply them. The
reports themselves do not label them as hypothetical, because the template assumes customer-supplied values.

## What each sample demonstrates

| Sample | Key findings | What to scrutinise |
|---|---|---|
| **96 Olde Field Rd, Newton** (detached, 750 sq ft) | Official zoning SR3 (100%; SR2 touches the boundary at about 0%). **FEMA Zone AE: 100% of the parcel is in the Special Flood Hazard Area**, reported as "AE 89%" plus "AE FLOODWAY 11%". The state flood/aquifer special-permit exception is triggered | Whether "89% AE + 11% floodway" communicates that the whole lot is in the SFHA; how the floodway is explained; size comparisons shown "within 1,200 / 1,500" while GFA is unknown and those pathways' conditions are unencoded |
| **22 Lake Ave, Newton** (internal, 600 sq ft) | SR1 (100%). **Auburndale Local Historic District (100%)**. Historic condition triggered. Indicative size results only (assessor area) | Historic district wording and next steps; mapped lot area 12,029 sq ft vs assessor 11,099 sq ft (not flagged in the report) |
| **90 Gore St, Cambridge** (attached, 900 sq ft) | C-1 (100%). No overlays, historic or flood zones. **Cambridge local rules are not configured**, so only the state pathway appears | Whether this report has enough value for a customer; no explanation of what C-1 means; small lot (2,557 sq ft mapped) with no dimensional analysis; geocoder shows a "#1" subaddress (not surfaced) |

## Features not currently supported
- **Maps:** none. Reports contain no map or parcel graphic.
- Dimensional analysis (setbacks, height, lot coverage, FAR).
- Plain-English explanations of district codes.
- Delivery packaging: reports carry a "DRAFT, pending human review" banner until a reviewer approves them via the review CLI, which re-renders the HTML. The PDF must then be re-rendered.
