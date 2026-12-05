# BuildCheck — engineering handoff v0.1

Goal: validate three unrelated paid $79 ADU public-record research reports in 14 days, budget $150. Newton and Cambridge are candidate test markets, not yet supported. Do not accept payments until coverage and fulfillment are tested. No legal, engineering or permit approval conclusions.

## Build order
1. Inspect source registry and verify current endpoint metadata, license, fields, freshness and query behavior. The parcel service URL is a candidate; discover the current link from MassGIS (changed April 2026). Use three real public test addresses, never invent results.
2. Build a Python CLI accepting address, municipality, project type, proposed size, optional principal dwelling gross floor area and its provenance. Resolve exact parcel or return ambiguous/not found; never guess. Query official zoning geometry using parcel intersection, flag multiple districts. Record source URLs, retrieval date, record IDs and data vintage for every fact.
3. Add deterministic state screening with local exceptions explicitly reviewed, no automatic approval. Boston excluded until separate legal regime reviewed. Distinguish assessor living area from regulatory gross floor area. Missing inputs remain unknown.
4. Render report HTML/PDF with facts, state/local rule excerpts or paraphrases, potential issues, missing data, municipal next steps, source ledger and limitations. Human review required before delivery.
5. Build storefront only after three sample reports pass review. Use simple static landing page, address intake, server-side supported-town gate, Stripe hosted checkout in test mode, verified webhook, idempotent order handling, private report storage and email delivery. Never expose secrets or customer addresses in analytics. No live payments or deployment without owner approval.
6. Publish five genuinely useful search pages after review; test $79 first five customers, then $129. Track qualified visits, checkout starts, paid orders, fulfillment minutes, refunds and acquisition costs. Stop or revise if zero purchases after 150 qualified visits; if fewer visitors, distribution remains untested.

## Acceptance criteria
- Every property fact has a source or is explicitly unknown.
- No fake records, no unsupported eligibility claims, no silent fallback from ambiguous parcel matches.
- Tests cover missing area, invalid area, 900 sqft cap, local rules, conflicting records, multi-parcel address, network failure, unsupported municipality and stale source.
- Aim for under 15 minutes review per report during pilot; at 270 orders/month even this is 67.5 hours/month, so scale requires further automation.
- No scraping restricted portals; verify commercial reuse rights and rate limits first.

## Claude Code instruction
Read this README, sources.json and screening.py. Run the existing tests. Implement the first real parcel and zoning integration, inspect actual source responses and document results. Do not build checkout before the data acceptance gate. Commit small changes, add tests, and report blockers. Ask only for essential credentials or decisions. Do not purchase services or deploy publicly.
