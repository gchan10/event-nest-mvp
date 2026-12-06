"""Assemble the product-readiness sprint package (ZIP) from the live configuration.

Inputs (produce them first):
  python3 -m pytest -v -p no:cacheprovider  > readiness_sprint/generated/test_results.txt
  coverage report                           > readiness_sprint/generated/coverage.txt
  bash scripts/qa_storefront_screens.sh readiness_sprint/generated/storefront
  the three sample CLI commands in README.md                    -> samples/

Writes readiness_sprint/generated/regulatory_verification_matrix.{csv,md} and
readiness_sprint/dist/BuildCheck_Product_Readiness_Sprint.zip. Never changes rulesets, the gate, reports or
sources; refuses to build if the gate is open or the privacy/secret scan finds anything.
"""
from __future__ import annotations

import csv
import io
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from build_qa_package import (GENERATED, JURIS, RULE_FILES, RULESETS, SAMPLES, cite, copy, git_commit,  # noqa: E402
                              scan, size_text, table, write)
import build_qa_package  # noqa: E402
from buildcheck import gate  # noqa: E402

# Placeholder used in the storefront screenshots; in JSON-escaped text it follows "\\n".
build_qa_package.EMAIL_ALLOW.update({"owner@example.com", "nowner@example.com"})

SPRINT = ROOT / "readiness_sprint"
GEN = SPRINT / "generated"
DIST = SPRINT / "dist"
PKG = "BuildCheck_Product_Readiness_Sprint"

# (rule element) -> (section as cited, professional-review question, customer display, release impact)
# Question numbers refer to readiness_sprint/docs/PROFESSIONAL_REVIEW.md.
ANNOT = {
    ("MA-STATE-ADU", "_regulation_date"): ("760 CMR 71.00", "A1", "Appendix B", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:size"): ("760 CMR 71.00 (subsection not pinned)", "A2; B1", "Page 3 size table", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:review"): ("760 CMR 71.00", "A2", "Page 3", "MEDIUM"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:district_qualifies"): ("760 CMR 71.02 (definition)", "A4; D1", "Page 3 'Which districts'", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:regulatory_gfa"): ("760 CMR 71.02 (gross floor area)", "A3; B2", "Page 3 GFA explainer", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:flood_aquifer_special_permit"): ("760 CMR 71.03", "A5; C3; E2", "Page 1 headline (flood lots), page 4 questions", "HIGH"),
    ("MA-STATE-ADU", "owner_occupancy_restricted"): ("760 CMR 71.03", "A6", "Page 3 topics: Researched", "HIGH"),
    ("MA-STATE-ADU", "parking_restricted"): ("760 CMR 71.03", "A6", "Page 3 topics: Researched", "HIGH"),
    ("MA-STATE-ADU", "local_more_permissive"): ("760 CMR 71.00 (not pinned)", "A7; C1", "Page 3", "MEDIUM"),
    ("NEWTON-ADU", "_regulation_date"): ("Newton ZO Ch. 30 Sec. 6.7.1", "A8", "Appendix B (ordinance edition undated)", "HIGH"),
    ("NEWTON-ADU", "NEWTON-STANDARD:size"): ("Sec. 6.7.1, p.135", "A8; B1; C1", "Page 3 size table", "BLOCKING"),
    ("NEWTON-ADU", "NEWTON-STANDARD:review"): ("Sec. 6.7.1", "A8", "Page 3", "HIGH"),
    ("NEWTON-ADU", "NEWTON-CONDITIONAL-1200:size"): ("Sec. 6.7.1, p.136", "deferred", "Suppressed: named, not compared", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-CONDITIONAL-1200:review"): ("Sec. 6.7.1, p.136", "deferred", "Suppressed", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-CONDITIONAL-1200:qualifying_conditions"): ("Sec. 6.7.1, p.136", "deferred", "Suppressed", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-SP-1500:size"): ("Sec. 6.7.1", "deferred", "Suppressed: named, not compared", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-SP-1500:review"): ("Sec. 6.7.1", "deferred", "Suppressed", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-SP-1500:special_permit_findings"): ("Sec. 6.7.1; special permit criteria", "deferred", "Suppressed", "DEFERRED"),
    ("NEWTON-ADU", "NEWTON-STANDARD:lawful_occupancy"): ("Sec. 6.7.1", "C4; A10", "Page 3 topics: Confirm", "MEDIUM"),
    ("NEWTON-ADU", "NEWTON-STANDARD:height_setbacks"): ("Sec. 6.7.1 and dimensional tables", "A10", "Page 3 topics: Confirm", "HIGH"),
    ("NEWTON-ADU", "NEWTON-STANDARD:historic_structure"): ("Sec. 6.7.1; G.L. c.40C", "C2; A10", "Page 1 headline (LHD lots), page 3 topics", "HIGH"),
    ("NEWTON-ADU", "no_additional_parking"): ("Newton ADU guidance page", "A9", "Page 3 topics: Researched", "MEDIUM"),
    ("NEWTON-ADU", "short_term_rental_restricted"): ("Newton ADU guidance page", "A9", "Page 3 topics: Researched", "MEDIUM"),
    ("NEWTON-ADU", "other_standards"): ("Sec. 6.7.1", "A10", "Page 3 topics: Confirm", "MEDIUM"),
    ("CAMBRIDGE-ADU", "_not_configured"): ("Cambridge Zoning Ordinance (current)", "D1; E5", "Page 1 headline: not yet covered", "BLOCKING"),
}
HEADERS = ["Jurisdiction", "Rule ID", "Implemented requirement", "Source", "Section", "Customer display",
           "Research findings (relayed, unverified)", "Verification status", "Professional-review question",
           "Release impact"]


def annot(rid, key):
    if (rid, key) in ANNOT:
        return ANNOT[(rid, key)]
    pid, _, tail = key.partition(":")
    if tail in ("lawful_occupancy", "historic_structure"):
        return ANNOT[(rid, f"NEWTON-STANDARD:{tail}")][:2] + ("Suppressed pathway", "DEFERRED")
    return ("not pinned", "—", "—", "MEDIUM")


def status(rs):
    v = rs["verification"]
    return (f"{rs['status']}; approved_for_release={str(rs['approved_for_release']).lower()}; "
            f"reviewed_by={v.get('reviewed_by') or 'none'}; NOT APPROVED")


def matrix_rows():
    rows = []
    for f in RULE_FILES:
        rs = RULESETS[f]
        rid, j, vs = rs["ruleset_id"], JURIS.get(rs["jurisdiction"], rs["jurisdiction"]), status(rs)
        findings = {fd["citation"]: [] for fd in rs.get("findings", [])}
        for fd in rs.get("findings", []):
            findings[fd["citation"]].append(fd["text"])

        def add(rule_id, text, cid, key, display=None):
            src, _ = cite(rs, cid)
            sec, q, disp, imp = annot(rid, key)
            rows.append([j, rule_id, text, src, sec, display or disp, " ".join(findings.get(cid, [])) or "—",
                         vs, q, imp])

        if rs["status"] == "not_configured":
            src = "; ".join(f"{c['label']} — {c['url']}" for c in rs["citations"])
            sec, q, disp, imp = ANNOT[(rid, "_not_configured")]
            rows.append([j, rid, "No local ADU rule is applied (deliberately not configured). Reports show the state "
                         "pathway only and say that local rules are not covered.", src, sec, disp, "—", vs, q, imp])
            continue
        add(f"{rid}/regulation_date", f"Regulation date: {rs.get('regulation_date') or 'not encoded'}; effective "
            f"date: {rs['effective_date'] or 'not encoded'}. {rs.get('effective_date_note', '')}",
            rs["citations"][0]["id"], "_regulation_date")
        for p in rs["pathways"]:
            pid = p["id"]
            disp = None if p["customer_display"] == "full" else f"Suppressed: {p['suppression_reason']}"
            add(f"{rid}/{pid}/size", size_text(p["size_limit"]) + f". Project types: {', '.join(p['project_types'])}",
                p["citation"], f"{pid}:size", disp)
            add(f"{rid}/{pid}/review", f"Review type: {p['review']}", p["citation"], f"{pid}:review", disp)
            for c in p["conditions"]:
                add(f"{rid}/{pid}/{c['id']}", f"{c['text']} [evaluator: {c['evaluator']}]", c["citation"],
                    f"{pid}:{c['id']}", disp)
            for e in p["exceptions"]:
                add(f"{rid}/{pid}/{e['id']}", f"{e['text']} [{e['kind']}: reported as mapped exposure when the lot "
                    f"overlaps {', '.join(e['triggers'])} by 1% or more]", e["citation"], f"{pid}:{e['id']}")
        for r in rs["requirements"]:
            add(f"{rid}/{r['id']}", r["text"], r["citation"], r["id"])
    eng = "ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED"
    rows += [
        ["All", "PRESENTATION/disclaimer", "Page-1 disclaimer and PDF footer: not a determination; not legal, "
         "engineering or survey advice", "templates/report.html.j2, html_to_pdf.cjs", "—", "Every page", "—", eng,
         "E1", "BLOCKING"],
        ["All", "PRESENTATION/flood_text", "Floodway / SFHA explanations and flood headline wording",
         "presentation.py, report.html.j2", "—", "Pages 1-2 (flood lots)", "—", eng, "E2; C3", "HIGH"],
        ["All", "PRESENTATION/departments", "Department names, roles and links in the action plan",
         "presentation.py DEPARTMENTS", "—", "Page 4", "—", eng, "E3", "MEDIUM"],
        ["All", "PRESENTATION/labels", "'Researched' vs 'Confirm' labels on requirement topics", "presentation.py",
         "—", "Page 3", "—", eng, "E4", "MEDIUM"],
        ["All", "ENGINE/gfa_provenance", "Computed size comparison only for owner-measured, architect or permit GFA; "
         "assessor GFA gives an indicative result", "ruleset.py REGULATORY_PROVENANCE", "—", "Page 3", "—", eng,
         "B2", "HIGH"],
        ["All", "ENGINE/thresholds", "1% sliver threshold for overlaps; 5% lot-area discrepancy flag",
         "zoning.py SLIVER_SHARE, engine.py LOT_AREA_TOLERANCE", "—", "Pages 1-2", "—",
         "BuildCheck design choice; NOT APPROVED", "B3; B4", "MEDIUM"],
        ["All", "ENGINE/district_names", "District code to name mapping (Newton SR/MR, Cambridge Residence)",
         "presentation.py DISTRICT_NAMES", "—", "Page 1 zoning", "—", eng, "D1", "MEDIUM"],
        ["All", "STOREFRONT/policies", "Draft terms, refund (full refund if no reliable report) and privacy pages",
         "storefront.py", "—", "Storefront", "—", "DRAFT for owner and counsel", "E6", "BLOCKING"],
    ]
    return rows


def main(argv):
    for m in ("Newton", "Cambridge"):
        assert not gate.check_release(m).allowed, f"gate open for {m}; refusing to build"
    rows = matrix_rows()
    buf = io.StringIO()
    csv.writer(buf).writerows([HEADERS, *rows])
    write(GEN / "regulatory_verification_matrix.csv", buf.getvalue())
    write(GEN / "regulatory_verification_matrix.md",
          f"# Regulatory verification matrix\n\n_Generated {GENERATED} from the live rulesets (commit "
          f"`{git_commit()}`). Question numbers refer to PROFESSIONAL_REVIEW.md. No ruleset is approved._\n\n"
          + table(HEADERS, rows) + "\n")

    out = DIST / PKG
    if out.exists():
        shutil.rmtree(out)
    files = {
        "README.md": SPRINT / "docs" / "SPRINT_SUMMARY.md",
        "PROFESSIONAL_REVIEW.md": SPRINT / "docs" / "PROFESSIONAL_REVIEW.md",
        "STATUS.md": ROOT / "STATUS.md",
        "regulatory/regulatory_verification_matrix.csv": GEN / "regulatory_verification_matrix.csv",
        "regulatory/regulatory_verification_matrix.md": GEN / "regulatory_verification_matrix.md",
        "tests/test_results.txt": GEN / "test_results.txt",
        "tests/coverage.txt": GEN / "coverage.txt",
        "storefront/storefront_copy.json": GEN / "storefront" / "storefront_copy.json",
        "storefront/server_request_log.txt": GEN / "storefront" / "server_request_log.txt",
    }
    for f in RULE_FILES:
        files[f"regulatory/rules/{f}.json"] = ROOT / "rules" / f"{f}.json"
    for s in SAMPLES:
        for ext in ("pdf", "html", "json"):
            files[f"reports/{s}.{ext}"] = ROOT / "samples" / f"{s}.{ext}"
    for p in sorted((GEN / "storefront").glob("*.png")):
        files[f"storefront/screenshots/{p.name}"] = p
    for rel, src in files.items():
        copy(src, out / rel)

    problems = scan(out, [a.split("=", 1)[1] for a in argv if a.startswith("--forbid=")])
    if problems:
        print("PRIVACY/SECRET SCAN FAILED:\n  " + "\n  ".join(problems))
        return 1
    z = DIST / f"{PKG}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                zf.write(p, Path(PKG) / p.relative_to(out))
    print(f"package: {z} ({z.stat().st_size / 1e6:.1f} MB, {len(files)} files); matrix rows: {len(rows)}; "
          "privacy/secret scan: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
