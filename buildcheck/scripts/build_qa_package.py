"""Assemble the BuildCheck independent QA package (ZIP + consolidated Markdown).

Inputs (produce them first, in this order):
  python3 -m pytest -v            > qa_package/generated/test_results.txt   (paths sanitised)
  coverage report                 > qa_package/generated/coverage.txt
  python3 scripts/qa_benchmark.py                 -> qa_package/generated/benchmark.json
  bash scripts/qa_storefront_screens.sh           -> qa_package/generated/storefront/
  python3 scripts/qa_evidence.py [pyproj_path]    -> qa_package/generated/evidence/

Hand-written documents live in qa_package/docs/ with {{PLACEHOLDERS}} this script fills from the live
configuration (rulesets, source registry, release gate, measurements). Output:
  qa_package/dist/BuildCheck_Independent_QA_Package/      (folder tree)
  qa_package/dist/BuildCheck_Independent_QA_Package.zip
  qa_package/dist/BuildCheck_QA_Review.md                 (all review documents in one file)

The script never changes rulesets, the gate, reports or sources. It fails if the privacy/secret scan finds
anything.
"""
from __future__ import annotations

import ast
import csv
import datetime as dt
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from buildcheck import gate  # noqa: E402
from buildcheck.engine import ENGINE_VERSION  # noqa: E402

DOCS = ROOT / "qa_package" / "docs"
GEN = ROOT / "qa_package" / "generated"
DIST = ROOT / "qa_package" / "dist"
PKG_NAME = "BuildCheck_Independent_QA_Package"
SAMPLES = ["96-olde-field-rd-newton", "22-lake-ave-newton", "90-gore-st-cambridge"]
RULE_FILES = ["ma_state", "newton", "cambridge"]
NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
GENERATED = NOW.strftime("%Y-%m-%d %H:%M UTC")


def jload(p: Path):
    return json.loads(p.read_text())


def md_cell(v) -> str:
    if v is None or v == "":
        return "—"
    s = v if isinstance(v, str) else json.dumps(v)
    return s.replace("|", "\\|").replace("\n", " ")


def table(headers, rows) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(md_cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def fill(text: str, values: dict) -> str:
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{[A-Z_]+\}\}", text)
    if left:
        raise SystemExit(f"unfilled placeholders: {sorted(set(left))}")
    return text


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


# ---------------------------------------------------------------- rulesets and regulatory matrix
RULESETS = {f: jload(ROOT / "rules" / f"{f}.json") for f in RULE_FILES}
SOURCES = {s["id"]: s for s in jload(ROOT / "sources.json")}

# Reviewer-facing annotations for each encoded element: (section as cited, open questions, release impact).
# Sections are only as precise as the relayed research; none has been pinned to a subsection by BuildCheck.
ANNOT = {
    ("MA-STATE-ADU", "_effective_date"): ("760 CMR 71.00 (promulgation); G.L. c.40A", "Q1", "HIGH"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:size"): ("760 CMR 71.00 (subsection not pinned; GFA definition reported in 71.02)", "Q3", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:district_qualifies"): ("760 CMR 71.02 definitions (reported)", "Q2", "BLOCKING"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:regulatory_gfa"): ("760 CMR 71.02 Gross Floor Area (reported)", "Q3", "HIGH"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:flood_aquifer_special_permit"): ("760 CMR 71.03 (reported; LII secondary)", "Q5", "HIGH"),
    ("MA-STATE-ADU", "MA-PROTECTED-USE:project_types"): ("760 CMR 71.00", "Q6", "MEDIUM"),
    ("MA-STATE-ADU", "owner_occupancy_restricted"): ("760 CMR 71.03 (reported)", "Q4", "HIGH"),
    ("MA-STATE-ADU", "parking_restricted"): ("760 CMR 71.03 (reported)", "Q4", "HIGH"),
    ("MA-STATE-ADU", "local_more_permissive"): ("760 CMR 71.00 (subsection not pinned)", "Q4", "MEDIUM"),
    ("NEWTON-ADU", "_effective_date"): ("Newton ZO Ch. 30 Sec. 6.7.1", "Q9", "HIGH"),
    ("NEWTON-ADU", "NEWTON-STANDARD:size"): ("Sec. 6.7.1 (subsection not pinned)", "Q10", "BLOCKING"),
    ("NEWTON-ADU", "NEWTON-STANDARD:review"): ("Sec. 6.7.1", "Q10", "HIGH"),
    ("NEWTON-ADU", "NEWTON-CONDITIONAL-1200:size"): ("Sec. 6.7.1 (subsection not pinned)", "Q11", "BLOCKING"),
    ("NEWTON-ADU", "NEWTON-CONDITIONAL-1200:qualifying_conditions"): ("Sec. 6.7.1", "Q11", "BLOCKING"),
    ("NEWTON-ADU", "NEWTON-SP-1500:size"): ("Sec. 6.7.1 (subsection not pinned)", "Q12", "BLOCKING"),
    ("NEWTON-ADU", "NEWTON-SP-1500:special_permit_findings"): ("Sec. 6.7.1; special permit criteria", "Q12", "BLOCKING"),
    ("NEWTON-ADU", "*:lawful_occupancy"): ("Sec. 6.7.1", "Q13", "MEDIUM"),
    ("NEWTON-ADU", "*:height_setbacks"): ("Sec. 6.7.1 and dimensional tables", "Q14", "HIGH"),
    ("NEWTON-ADU", "*:historic_structure"): ("Sec. 6.7.1; G.L. c.40C; Newton historic ordinances", "Q17", "HIGH"),
    ("NEWTON-ADU", "no_additional_parking"): ("Newton ADU guidance page", "Q16", "MEDIUM"),
    ("NEWTON-ADU", "short_term_rental_restricted"): ("Newton ADU guidance page (underlying ordinance not identified)", "Q15", "MEDIUM"),
    ("NEWTON-ADU", "other_standards"): ("Sec. 6.7.1", "Q14", "MEDIUM"),
    ("CAMBRIDGE-ADU", "_not_configured"): ("Cambridge Zoning Ordinance (current)", "Q19-Q21", "BLOCKING"),
}

JURIS = {"MA": "Massachusetts (state)", "NEWTON": "Newton", "CAMBRIDGE": "Cambridge"}


def verification_status(rs: dict) -> str:
    v = rs["verification"]
    return (f"{rs['status']}; approved_for_release={str(rs['approved_for_release']).lower()}; "
            f"reviewed_by={v.get('reviewed_by') or 'none'}; NOT APPROVED")


def cite(rs: dict, cid: str) -> tuple[str, str]:
    c = next((c for c in rs["citations"] if c["id"] == cid), None)
    return (f"{c['label']} — {c['url']}", c["label"]) if c else (cid, cid)


def annot(rid: str, key: str):
    if (rid, key) in ANNOT:
        return ANNOT[(rid, key)]
    tail = key.split(":")[-1]
    return ANNOT.get((rid, f"*:{tail}"), ("not pinned", "—", "MEDIUM"))


def size_text(sl: dict) -> str:
    if sl["type"] == "lesser_of":
        s = (f"Size limit = lesser of {sl['max_sqft']:,} sq ft or {sl['max_pct_principal_gfa']}% of principal "
             f"dwelling GFA ({sl['gfa_basis']} GFA)")
    else:
        s = f"Size limit = {sl['max_sqft']:,} sq ft (absolute)"
    if sl.get("note"):
        s += f". Note: {sl['note']}"
    return s


def matrix_rows() -> list[list[str]]:
    rows = []
    for f in RULE_FILES:
        rs = RULESETS[f]
        rid, j, vs = rs["ruleset_id"], JURIS.get(rs["jurisdiction"], rs["jurisdiction"]), verification_status(rs)

        def add(rule_id, text, cid, key, extra_q=""):
            src, _ = cite(rs, cid)
            sec, q, imp = annot(rid, key)
            rows.append([j, rule_id, text, src, sec, vs, (q + (f"; {extra_q}" if extra_q else "")), imp])

        if rs["status"] == "not_configured":
            src = "; ".join(f"{c['label']} — {c['url']}" for c in rs["citations"])
            sec, q, imp = ANNOT[(rid, "_not_configured")]
            rows.append([j, f"{rid}", "No local ADU rule is applied (deliberately not configured). Reports show only "
                         "the state pathway.", src, sec, vs, q, imp])
            continue
        cid0 = rs["citations"][0]["id"]
        add(f"{rid}/effective_date", f"Effective date: {rs['effective_date'] or 'null (not encoded)'}. "
            f"{rs.get('effective_date_note', '')}", cid0, "_effective_date")
        for p in rs["pathways"]:
            pid = p["id"]
            add(f"{rid}/{pid}/size", size_text(p["size_limit"]) + f". Project types: {', '.join(p['project_types'])}",
                p["citation"], f"{pid}:size")
            add(f"{rid}/{pid}/review", f"Review type: {p['review']}", p["citation"], f"{pid}:review")
            for c in p["conditions"]:
                ov = f" (overlays: {', '.join(c['overlays'])})" if c.get("overlays") else ""
                add(f"{rid}/{pid}/{c['id']}", f"{c['text']} [evaluator: {c['evaluator']}{ov}]", c["citation"],
                    f"{pid}:{c['id']}")
            for e in p["exceptions"]:
                add(f"{rid}/{pid}/{e['id']}", f"{e['text']} [triggered by ≥1% overlap with: {', '.join(e['triggers'])}]",
                    e["citation"], f"{pid}:{e['id']}")
        for r in rs["requirements"]:
            add(f"{rid}/{r['id']}", r["text"], r["citation"], r["id"])
    # Engine-level assertions (hard-coded)
    eng = "ENGINE-TEXT (not in a ruleset; unreviewed); NOT APPROVED"
    rows += [
        ["Massachusetts (state)", "ENGINE/state_size_screen", "screening.py: threshold = min(900, principal GFA / 2); "
         "duplicates MA-PROTECTED-USE", "760 CMR 71.00 (via handoff)", "not pinned", eng, "Q3", "BLOCKING"],
        ["All", "ENGINE/disclaimers", "Report limitations list (engine.LIMITATIONS), incl. 'Assessor living or building "
         "area is not the regulatory gross floor area used by 760 CMR 71.00'", "engine.py", "—", eng, "Q3; R5", "HIGH"],
        ["All", "ENGINE/overlay_labels", "Overlay labels, e.g. 'Local Historic District (exterior changes may need "
         "historic commission review)', 'City floodplain/stream buffer (floodplain ordinance may apply)'",
         "zoning.py", "—", eng, "Q23; R5", "MEDIUM"],
        ["All", "ENGINE/next_steps", "Standard next steps (rules.py), incl. registry of deeds, GFA measurement per "
         "760 CMR 71.00, setbacks by a surveyor", "rules.py", "—", eng, "Q22; R5", "MEDIUM"],
        ["All", "ENGINE/condo_consent", "Multiple assessor records: ADU rights 'usually require all owners/association "
         "consent'", "engine.py", "—", eng, "Q7", "MEDIUM"],
        ["All", "ENGINE/sliver_threshold", "Overlaps under 1% of parcel area are treated as slivers (not hits) for "
         "zoning, conditions and exceptions", "zoning.py SLIVER_SHARE=0.01, used in engine.py", "—",
         "BuildCheck design choice; NOT APPROVED", "R5", "MEDIUM"],
        ["Massachusetts (state)", "ENGINE/boston_excluded", "Boston excluded: zones under its own enabling act, not "
         "G.L. c.40A", "address.py / gate.py", "—", eng + " (BC-BACKGROUND)", "—", "LOW"],
    ]
    return rows


MATRIX_HEADERS = ["Jurisdiction", "Rule ID", "Implemented requirement", "Source", "Section",
                  "Verification status", "Outstanding question", "Commercial release impact"]


def ruleset_summary_rows() -> str:
    rows = []
    for f in RULE_FILES:
        rs = RULESETS[f]
        rows.append("| " + " | ".join(md_cell(x) for x in [
            JURIS.get(rs["jurisdiction"]), rs["ruleset_id"], rs["version"], rs["status"],
            "**No**" if not rs["approved_for_release"] else "yes", len(rs["pathways"]), len(rs["requirements"])]) + " |")
    return "\n".join(rows)


def render_ruleset(f: str) -> str:
    rs = RULESETS[f]
    v = rs["verification"]
    out = [f"### {rs['ruleset_id']} (`rules/{f}.json`)", "",
           table(["Field", "Value"], [
               ["Jurisdiction / level", f"{rs['jurisdiction']} / {rs['level']}"],
               ["Version", rs["version"]], ["Effective date", rs["effective_date"] or "null (not encoded)"],
               ["Effective date note", rs.get("effective_date_note")], ["Status", rs["status"]],
               ["Approved for release", rs["approved_for_release"]], ["Researched by", v.get("researched_by")],
               ["Reviewed by / at", f"{v.get('reviewed_by') or 'none'} / {v.get('reviewed_at') or 'none'}"],
               ["Notes", v.get("notes")]]), "", "**Citations**", "",
           table(["ID", "Source id", "Label", "URL"],
                 [[c["id"], c["source_id"], c["label"], c["url"]] for c in rs["citations"]]), ""]
    for p in rs["pathways"]:
        out += [f"**Pathway `{p['id']}`: {p['name']}**", "",
                f"- Project types: {', '.join(p['project_types'])}", f"- Review: {p['review']}",
                f"- {size_text(p['size_limit'])}", f"- Citation: {p['citation']}", ""]
        rows = [["condition", c["id"], c["evaluator"], ", ".join(c.get("overlays") or []) or "—", c["citation"], c["text"]]
                for c in p["conditions"]]
        rows += [["exception", e["id"], "overlay trigger (≥1%)", ", ".join(e["triggers"]), e["citation"], e["text"]]
                 for e in p["exceptions"]]
        if rows:
            out += [table(["Kind", "ID", "Evaluator", "Overlays", "Citation", "Text shown to customer"], rows), ""]
    if rs["requirements"]:
        out += ["**Requirements (displayed as cited statements; not evaluated)**", "",
                table(["ID", "Citation", "Text"], [[r["id"], r["citation"], r["text"]] for r in rs["requirements"]]), ""]
    if not rs["pathways"]:
        out += ["_No pathways or requirements: local rules are deliberately not configured._", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- engine-level text (AST extraction)
ENGINE_TEXT_FILES = ["engine.py", "rules.py", "zoning.py", "screening.py", "address.py", "gate.py"]


def _str_of(node) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(v.value)
            else:
                parts.append("{" + ast.unparse(v.value) + "}")
        return "".join(parts)
    return None


def engine_text() -> list[tuple[str, int, str]]:
    found = []
    for name in ENGINE_TEXT_FILES:
        path = ROOT / "buildcheck" / name
        tree = ast.parse(path.read_text())
        docstrings = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body:
                b = n.body[0]
                if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant):
                    docstrings.add(id(b.value))
        skip = set()
        for n in ast.walk(tree):  # strings inside raise statements and f-string internals
            if isinstance(n, ast.Raise):
                skip |= {id(x) for x in ast.walk(n)}
            if isinstance(n, ast.JoinedStr):
                skip |= {id(x) for x in n.values}
        seen = set()
        for n in ast.walk(tree):
            if id(n) in docstrings or id(n) in skip:
                continue
            s = _str_of(n)
            if not s:
                continue
            words = re.findall(r"[A-Za-z]{2,}", s)
            if len(words) < 6 or s.startswith(("http", "SELECT", "<")) or "\n" in s.strip():
                continue
            key = (name, s)
            if key in seen:
                continue
            seen.add(key)
            found.append((name, n.lineno, s))
    return sorted(found, key=lambda t: (ENGINE_TEXT_FILES.index(t[0]), t[1]))


def engine_assertions_md() -> str:
    rows = [[f"`{f}:{line}`", s] for f, line, s in engine_text()]
    intro = ("Extracted automatically from the Python source (all string literals of six or more words outside "
             "docstrings and exceptions). Text in `{braces}` is filled at run time. Items that are pure data "
             "descriptions rather than regulatory statements are included for completeness. Template wording "
             "(`templates/report.html.j2`, in `06_ENGINEERING/source/`) and the interpretation layer "
             "(`interpret.py`) also contain fixed sentences; the latter only restates cited facts.\n\n")
    return intro + table(["Location", "Text"], rows)


# ---------------------------------------------------------------- data sources
def sources_md() -> str:
    out = []
    order = ["ma_parcels", "ma_address_locator", "ma_nfhl", "ma_zone2", "newton_zoning", "cambridge_zoning",
             "cambridge_overlays", "cambridge_historic", "cambridge_ncd", "cambridge_landmarks",
             "ma_adu", "ma_faq", "newton_adu", "newton_zo_671", "cambridge_zoning_ordinance"]
    order += [k for k in SOURCES if k not in order]
    labels = {"id": "Source id", "publisher": "Publisher", "url": "Documentation / landing page",
              "endpoint": "Endpoint", "metadata_endpoint": "Metadata endpoint", "item": "Catalog item",
              "dataset": "Dataset", "document": "Document", "layers": "Layers used", "open_data_repo": "Open-data repository",
              "secondary": "Secondary reference", "verified_at": "Endpoint verified at", "status": "Status / currency notes",
              "metadata_modified_reported": "Metadata modified (reported)", "commercial_reuse": "Commercial reuse",
              "license": "Licence", "reuse_basis": "Reuse basis", "reuse_evidence": "Reuse evidence URLs",
              "reuse_verified_by": "Reuse verified by (provenance)", "reuse_contact": "Reuse contact",
              "attribution": "Required attribution", "disclaimer": "Disclaimer", "query_notes": "Query notes"}
    for sid in order:
        s = SOURCES[sid]
        rows = [[labels.get(k, k), (", ".join(v) if isinstance(v, list) and all(isinstance(x, str) for x in v)
                                    else v)] for k, v in s.items() if k != "name"]
        out += [f"### `{sid}`: {s.get('name')}", "", table(["Field", "Value"], rows), ""]
    return "\n".join(out)


# ---------------------------------------------------------------- samples, engineering, gate
def input_table() -> str:
    rows = []
    for s in SAMPLES:
        r = jload(ROOT / "samples" / f"{s}.json")["request"]
        rows.append([s, r.get("address"), r.get("municipality"), r.get("project_type"),
                     r.get("proposed_gfa_sqft"), r.get("principal_gfa_sqft"), r.get("principal_gfa_provenance")])
    return ("Exact inputs (from each report's `request` block):\n\n" +
            table(["Sample", "Address", "Town", "Project type (hypothetical)", "Proposed sq ft (hypothetical)",
                   "Principal GFA (copied from assessor)", "GFA provenance label"], rows))


def sample_generated_at() -> str:
    return ", ".join(sorted({jload(ROOT / "samples" / f"{s}.json")["meta"]["generated_at"] for s in SAMPLES}))


def test_summary() -> str:
    t = (GEN / "test_results.txt").read_text()
    last = [ln for ln in t.splitlines() if re.search(r"\d+ passed", ln)]
    counts = {}
    for m in re.finditer(r"^(tests/test_\w+\.py)::\S+ (PASSED|FAILED|ERROR|SKIPPED)", t, re.M):
        counts.setdefault(m.group(1), {}).setdefault(m.group(2), 0)
        counts[m.group(1)][m.group(2)] += 1
    rows = [[f, sum(v.values()), v.get("PASSED", 0), v.get("FAILED", 0) + v.get("ERROR", 0)] for f, v in counts.items()]
    return (f"**{last[-1].strip(' =') if last else 'unknown'}** (pytest, run in this session).\n\n" +
            table(["File", "Tests", "Passed", "Failed"], rows))


def tests_line() -> str:
    t = (GEN / "test_results.txt").read_text()
    m = re.findall(r"(\d+ passed[^=]*)", t)
    cov = re.search(r"^TOTAL.*?(\d+%)\s*$", (GEN / "coverage.txt").read_text(), re.M)
    return f"{m[-1].strip() if m else 'unknown'}; line coverage {cov.group(1) if cov else 'unknown'}"


def benchmark_md():
    b = jload(GEN / "benchmark.json")
    rows, req_rows = [], []
    for s, d in b["samples"].items():
        r = d["replay_engine_plus_html_seconds"]
        live = [x["total_seconds"] for x in d.get("live_runs", [])]
        rows.append([s, f"{r['median']:.3f} s (min {r['min']:.3f}, max {r['max']:.3f}, n={r['n']})",
                     f"{d['pdf_render_seconds']:.2f} s", ", ".join(f"{x:.2f} s" for x in live) or "not run",
                     d["requests_per_report"]])
        req_rows.append([s, d["requests_per_report"], ", ".join(f"{h}: {n}" for h, n in d["requests_by_host"].items())])
    head = f"Measured {b['measured_at']} on {b['machine']}.\n\n"
    bt = head + table(["Sample", "Replay: engine + HTML (no network)", "PDF render", "Live end-to-end runs",
                       "Requests"], rows)
    return bt, table(["Sample", "Requests per report", "By host"], req_rows)


def gate_md() -> str:
    out = []
    for m in ["Newton", "Cambridge", "Boston", "Somerville"]:
        g = gate.check_release(m)
        out += [f"**{m}: {'OPEN' if g.allowed else 'CLOSED'}**", "",
                table(["Check", "Passed", "Detail"], [[c["name"], "yes" if c["passed"] else "**no**", c["detail"]]
                                                       for c in g.checks]), ""]
        assert not g.allowed, f"gate unexpectedly open for {m}; refusing to build a package that says otherwise"
    return "\n".join(out)


def storefront_copy_md() -> str:
    c = jload(GEN / "storefront" / "storefront_copy.json")
    out = ["# Storefront customer-facing copy (exact visible text)", "",
           f"_Captured {GENERATED} with Playwright `innerText` from the local prototype. Screens 01-07 use the real "
           "configuration (release gate enforced); 08-10 use TEST MODE, where the gate is bypassed and every page is "
           "labelled. Text is reproduced verbatim, including any wording that needs revision._", ""]
    for k, v in c.items():
        text = v if isinstance(v, str) else v.get("text") or json.dumps(v, indent=1)
        url = "" if isinstance(v, str) else f"Route: `{re.sub(r'/order/[A-Za-z0-9_-]+', '/order/<order-id>', re.sub(r'https?://127\.0\.0\.1:\d+', '', v.get('url', '')))}`"
        out += [f"## {k}", "", url, "", "```text", text.strip(), "```", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- privacy / secret scan
EMAIL_ALLOW = {"gisinfo@newtonma.gov"}
SCAN = [
    (r'"(OWNER1|OWN_ADDR|OWN_CITY|OWN_STATE|OWN_ZIP|OWN_CO|LS_PRICE|LS_DATE|BLDG_VAL|LAND_VAL|OTHER_VAL|TOTAL_VAL)"\s*:',
     "assessor owner/valuation/sale field with value"),
    (r"\b(sk|pk|rk)_(live|test)_[A-Za-z0-9]{8,}", "payment API key"),
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS key"),
    (r"\bgh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"\bxox[abp]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "credential assignment"),
    (r"(?<![A-Za-z0-9.|(])(/home/[a-z]+/|/ro" r"ot/|/tmp/cl" r"aude)", "local filesystem path"),
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def scan(root: Path, extra_forbidden: list[str]) -> list[str]:
    problems = []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() in {".png", ".pdf"}:
            continue
        try:
            t = p.read_text()
        except UnicodeDecodeError:
            continue
        rel = p.relative_to(root)
        for pat, what in SCAN:
            if re.search(pat, t):
                problems.append(f"{rel}: {what}")
        for e in set(EMAIL_RE.findall(t)) - EMAIL_ALLOW:
            if not e.endswith((".png", ".js", ".py")):
                problems.append(f"{rel}: email address {e!r}")
        for f in extra_forbidden:
            if f and f.lower() in t.lower():
                problems.append(f"{rel}: forbidden string")
        if ("nest" + "kit") in t.lower() and rel.name not in {"README.md", "STATUS.md", "00_START_HERE.md",
                                                        "BuildCheck_QA_Review.md"}:
            problems.append(f"{rel}: mentions the unrelated app")
    return problems


# ---------------------------------------------------------------- assembly
def copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def write(dst: Path, text: str):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text)


def doc(name: str, values: dict) -> str:
    return fill((DOCS / name).read_text(), values)


def main(argv: list[str]) -> int:
    forbidden = [a.split("=", 1)[1] for a in argv if a.startswith("--forbid=")]
    out = DIST / PKG_NAME
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    bench_md, req_md = benchmark_md()
    rows = matrix_rows()
    base = {"GENERATED": GENERATED, "ENGINE": ENGINE_VERSION, "COMMIT": git_commit()}
    vals = {
        **base, "TESTS": tests_line(), "GENERATED_AT": sample_generated_at(), "INPUT_TABLE": input_table(),
        "RULESET_SUMMARY": ruleset_summary_rows(), "RULESETS": "\n\n".join(render_ruleset(f) for f in RULE_FILES),
        "ENGINE_ASSERTIONS": engine_assertions_md(), "MATRIX": table(MATRIX_HEADERS, rows), "SOURCES": sources_md(),
        "TEST_SUMMARY": test_summary(), "COVERAGE": (GEN / "coverage.txt").read_text().strip(),
        "BENCHMARK_TABLE": bench_md, "REQUESTS_TABLE": req_md, "GATE": gate_md(),
    }
    docs = {
        "00_START_HERE.md": doc("00_START_HERE.md", vals),
        "01_SAMPLE_REPORTS/README.md": doc("SAMPLE_REPORTS_README.md", vals),
        "02_REGULATORY_REVIEW/REGULATORY_REVIEW.md": doc("REGULATORY_REVIEW.md", vals),
        "03_DATA_SOURCES/DATA_SOURCE_REVIEW.md": doc("DATA_SOURCE_REVIEW.md", vals),
        "04_EVIDENCE_LEDGERS/README.md": doc("EVIDENCE_README.md", vals),
        "05_STOREFRONT/STOREFRONT_REVIEW.md": doc("STOREFRONT_REVIEW.md", vals),
        "05_STOREFRONT/STOREFRONT_COPY.md": storefront_copy_md(),
        "06_ENGINEERING/ARCHITECTURE.md": doc("ARCHITECTURE.md", vals),
        "06_ENGINEERING/ENGINEERING_REVIEW.md": doc("ENGINEERING_REVIEW.md", vals),
        "07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md": doc("COMMERCIAL_READINESS.md", vals),
    }
    for rel, text in docs.items():
        write(out / rel, text)

    # 01 samples (unedited copies)
    for s in SAMPLES:
        for ext in ("pdf", "html", "json"):
            copy(ROOT / "samples" / f"{s}.{ext}", out / "01_SAMPLE_REPORTS" / f"{s}.{ext}")
    # 02 rulesets, matrix CSV, evaluation code
    for f in RULE_FILES:
        copy(ROOT / "rules" / f"{f}.json", out / "02_REGULATORY_REVIEW" / "rules" / f"{f}.json")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(MATRIX_HEADERS)
    w.writerows(rows)
    write(out / "02_REGULATORY_REVIEW" / "regulatory_verification_matrix.csv", buf.getvalue())
    for f in ("ruleset.py", "rules.py", "screening.py", "engine.py", "gate.py"):
        copy(ROOT / "buildcheck" / f, out / "02_REGULATORY_REVIEW" / "code" / f)
    # 03 sources
    copy(ROOT / "sources.json", out / "03_DATA_SOURCES" / "sources.json")
    # 04 evidence
    shutil.copytree(GEN / "evidence", out / "04_EVIDENCE_LEDGERS", dirs_exist_ok=True)
    # 05 storefront
    for p in sorted((GEN / "storefront").glob("*.png")):
        copy(p, out / "05_STOREFRONT" / "screenshots" / p.name)
    copy(GEN / "storefront" / "server_request_log.txt", out / "05_STOREFRONT" / "server_request_log.txt")
    # 06 engineering
    e = out / "06_ENGINEERING"
    for f in ("README.md", "STATUS.md", "requirements.txt"):
        copy(ROOT / f, e / f)
    for f in ("test_results.txt", "coverage.txt", "benchmark.json"):
        copy(GEN / f, e / f)
    for p in sorted((ROOT / "buildcheck").glob("*.py")) + [ROOT / "buildcheck" / "html_to_pdf.cjs"]:
        copy(p, e / "source" / "buildcheck" / p.name)
    for p in sorted((ROOT / "buildcheck" / "templates").iterdir()):
        copy(p, e / "source" / "buildcheck" / "templates" / p.name)
    for p in sorted((ROOT / "scripts").iterdir()):
        if p.is_file():
            copy(p, e / "source" / "scripts" / p.name)
    for p in sorted((ROOT / "tests").glob("*.py")):
        copy(p, e / "tests" / p.name)
    write(e / "tests" / "FIXTURES_NOTE.md",
          "The full fixture set (`tests/fixtures/http/`, 604 KB of recorded responses for all test addresses) is not "
          "included. The responses used by the three sample reports are in `04_EVIDENCE_LEDGERS/raw_responses/`. "
          "The tests cannot be run from this archive alone; the results of the last run are in `../test_results.txt`.\n")

    # consolidated Markdown
    parts = [
        ("00_START_HERE.md", docs["00_START_HERE.md"]),
        ("01_SAMPLE_REPORTS/README.md", docs["01_SAMPLE_REPORTS/README.md"]),
        ("07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md", docs["07_COMMERCIAL_READINESS/COMMERCIAL_READINESS.md"]),
        ("02_REGULATORY_REVIEW/REGULATORY_REVIEW.md", docs["02_REGULATORY_REVIEW/REGULATORY_REVIEW.md"]),
        ("03_DATA_SOURCES/DATA_SOURCE_REVIEW.md", docs["03_DATA_SOURCES/DATA_SOURCE_REVIEW.md"]),
        ("04_EVIDENCE_LEDGERS/README.md", docs["04_EVIDENCE_LEDGERS/README.md"]),
    ]
    for s in SAMPLES:
        parts.append((f"04_EVIDENCE_LEDGERS/{s}_evidence.md", (GEN / "evidence" / f"{s}_evidence.md").read_text()))
    parts += [
        ("05_STOREFRONT/STOREFRONT_REVIEW.md", docs["05_STOREFRONT/STOREFRONT_REVIEW.md"]),
        ("05_STOREFRONT/STOREFRONT_COPY.md", docs["05_STOREFRONT/STOREFRONT_COPY.md"]),
        ("06_ENGINEERING/ARCHITECTURE.md", docs["06_ENGINEERING/ARCHITECTURE.md"]),
        ("06_ENGINEERING/ENGINEERING_REVIEW.md", docs["06_ENGINEERING/ENGINEERING_REVIEW.md"]),
    ]
    toc = "\n".join(f"{i + 1}. `{rel}`" for i, (rel, _) in enumerate(parts))
    demote = lambda t: re.sub(r"^(#{1,5}) ", r"#\1 ", t, flags=re.M)  # noqa: E731
    consolidated = (f"# BuildCheck QA review: consolidated document\n\n_Built {GENERATED}, commit `{base['COMMIT']}`. "
                    "This file contains every review document from `BuildCheck_Independent_QA_Package.zip` in one "
                    "place. The archive also holds the sample PDFs, HTML and JSON, raw API responses, ruleset files, "
                    "screenshots, source code and CSV files referred to below. Headings are demoted one level._\n\n"
                    f"## Contents\n\n{toc}\n\n" +
                    "\n\n".join(f"---\n\n<!-- file: {rel} -->\n\n{demote(text)}" for rel, text in parts))
    write(out / "BuildCheck_QA_Review.md", consolidated)
    write(DIST / "BuildCheck_QA_Review.md", consolidated)

    problems = scan(out, forbidden)
    if problems:
        print("PRIVACY/SECRET SCAN FAILED:\n  " + "\n  ".join(problems))
        return 1

    zpath = DIST / f"{PKG_NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                z.write(p, Path(PKG_NAME) / p.relative_to(out))
    n = sum(1 for p in out.rglob("*") if p.is_file())
    print(f"package: {zpath} ({zpath.stat().st_size / 1e6:.1f} MB, {n} files)")
    print(f"consolidated: {DIST / 'BuildCheck_QA_Review.md'} ({(DIST / 'BuildCheck_QA_Review.md').stat().st_size / 1e3:.0f} KB)")
    print(f"matrix rows: {len(rows)}; engine text items: {len(engine_text())}; privacy/secret scan: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
