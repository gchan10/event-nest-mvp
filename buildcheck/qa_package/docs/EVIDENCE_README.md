# 04 Evidence ledgers: how to use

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
- `reproduce_output.txt`: its output, run on {{GENERATED}} with pyproj installed.

## Classification used
- **observed:** copied from a source field.
- **calculated:** deterministic computation on source data: area, overlap share, unit conversion, size arithmetic.
- **observed (absence):** the layer returned no intersecting feature. This is not proof that no constraint applies.
- **unknown:** not available.
- Nothing in the reports is inferred by a language model. The "Summary" section is produced by a deterministic template from these same facts, and each point cites its evidence.

## Key verification points

| Topic | Where to look | Result of independent recomputation |
|---|---|---|
| Floodplain overlap, 96 Olde Field Rd | `96-olde-field-rd-newton_evidence.md` §3; `raw_responses/96-olde-field-rd-newton/08_overlay_*.json` | AE (non-floodway) 88.72% + AE FLOODWAY 11.28% = 100% of the parcel in the SFHA; identical in EPSG:26986 |
| Historic district, 22 Lake Ave | `22-lake-ave-newton_evidence.md` §3; `06_overlay_*.json` | Auburndale LHD covers 100.00% of the parcel |
| Zoning classification | §3 in each ledger | SR3 100% (SR2 0.00%, boundary contact); SR1 100%; C-1 100% |
| Parcel match | §1 in each ledger | One exact PointAddress (score 100) per address; one parcel, matching town and assessor address. 90 Gore St also has a Subaddress "#1" at the same point |
| Floor area | §4 in each ledger | No regulatory GFA in any sample. Assessor RES_AREA and BLD_AREA are shown separately and never treated as regulatory |
