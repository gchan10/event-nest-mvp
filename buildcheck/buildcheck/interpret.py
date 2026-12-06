"""Provider-independent interpretation layer: structured evidence in, validated structured summary out.

    evidence = build_evidence(report)          # flat list of items with stable ids (F1, I2, P1, R3, ...)
    result   = interpret(report, provider)     # provider output, validated; template fallback

Design rules
- A provider sees ONLY the evidence JSON (no URLs to browse, no free-form report). It must return an object
  matching OUTPUT_SCHEMA: summary_points, questions_for_municipality and caveats, each item
  {"text": str, "cites": [evidence ids]}.
- validate() rejects: unknown or missing citations; any number in the text that does not appear in the cited
  evidence; requirement-like sentences that cite neither rule/pathway evidence nor an item that itself states
  the requirement; eligibility, approval or outcome language;
  URLs; extra keys or wrong shapes.
- TemplateProvider is deterministic, costs nothing and is the default. If any other provider raises or its
  output fails validation, the template output is used and the rejection reasons are recorded.
- CallableProvider wraps any function that takes build_request(evidence) and returns JSON (str or dict). A
  model-backed adapter can be written against it later (for example using a provider's structured-output /
  JSON-schema mode with OUTPUT_SCHEMA). None is wired in: no SDK, no API key, no API cost.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Callable, Protocol

EVIDENCE_VERSION = "1.0"
RULE_KINDS = {"pathway", "rule"}
LIMITS = {"summary_points": (1, 10), "questions_for_municipality": (0, 8), "caveats": (0, 6)}
MAX_TEXT = 500

_ITEM_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["text", "cites"],
    "properties": {"text": {"type": "string", "maxLength": MAX_TEXT},
                   "cites": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
}
OUTPUT_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": list(LIMITS),
    "properties": {k: {"type": "array", "minItems": lo, "maxItems": hi, "items": _ITEM_SCHEMA}
                   for k, (lo, hi) in LIMITS.items()},
}

INSTRUCTIONS = """You write the plain-English summary of a property public-record research report.
Use ONLY the evidence items provided. Every output item must cite the ids of the evidence it relies on.
- Do not add facts, numbers, places, dates or requirements that are not in the cited evidence.
- Any statement of a rule or requirement must cite a 'pathway' or 'rule' evidence item.
- Never state or imply that the project is eligible, approved, permitted, allowed, compliant or likely to
  succeed. Size comparisons are comparisons only; every determination is 'not determined'.
- Questions for the municipality should target unknown, needs_review, triggered or not_evaluated items.
- Caveats should cover missing information and unreconciled rulesets.
Return a single JSON object matching the output schema, with no other text."""

_NUM = re.compile(r"\d+(?:[.,]\d+)*")
_URL = re.compile(r"https?://|www\.", re.I)
_REQUIREMENT = re.compile(
    r"\b(must|required?|requires|requirements?|shall|prohibit\w*|not allowed|restrict\w*|limit\w*|maximum|"
    r"minimum|at most|up to|no more than|special permit)\b", re.I)
# The state definition of a "single-family residential zoning district" (760 CMR 71.02, as researched) describes
# districts, not the customer's project, so this exact phrase is masked before the outcome-language scan.
_DEFINITION = re.compile(r"single-family (?:homes|dwellings) are allowed by right or by special permit", re.I)
BANNED = [
    (re.compile(r"\beligib\w*", re.I), "eligibility language"),
    (re.compile(r"\b(?:is|are|will be|would be|has been|have been|be)\s+(?:approved|permitted|allowed|"
                r"compliant|legal)\b", re.I), "approval/outcome language"),
    (re.compile(r"\bqualif(?:y|ies|ied)\s+(?:for|as|under)\b", re.I), "qualification claim"),
    (re.compile(r"\bby[- ]right\b", re.I), "by-right claim"),
    (re.compile(r"\bguarantee\w*", re.I), "guarantee language"),
    (re.compile(r"\bcompl(?:y|ies|iant)\b", re.I), "compliance claim"),
    (re.compile(r"\blegal(?:ly)?\b", re.I), "legal conclusion"),
    (re.compile(r"\byou (?:can|may|will be able to|are able to) (?:build|construct|add|proceed)\b", re.I),
     "outcome claim"),
    (re.compile(r"\bcan be built\b", re.I), "outcome claim"),
    (re.compile(r"\b(?:likely|expected) to be (?:approved|granted|allowed)\b", re.I), "outcome prediction"),
    (re.compile(r"\bno (?:issues|problems|obstacles|restrictions)\b", re.I), "absence-of-issues claim"),
]


class InterpretationError(RuntimeError):
    pass


def _numbers(s: str) -> set[str]:
    out = set()
    for tok in _NUM.findall(s):
        tok = tok.replace(",", "")
        if "." in tok:
            tok = tok.rstrip("0").rstrip(".")
        out.add(tok.lstrip("0") or "0")
    return out


def fmt_num(n) -> str:
    return f"{n:,}" if isinstance(n, int) else str(n)


# --------------------------------------------------------------------------- evidence

def build_evidence(report: dict) -> dict:
    items: list[dict] = []

    def add(prefix, kind, label, text, **extra):
        n = sum(1 for i in items if i["id"].startswith(prefix)) + 1
        item = {"id": f"{prefix}{n}", "kind": kind, "label": label, "text": text, **extra}
        items.append(item)
        return item["id"]

    req = report.get("request", {})
    gfa = req.get("principal_gfa_sqft")
    add("Q", "input", "Customer inputs",
        f"Project type: {req.get('project_type') or 'not given'}; proposed ADU size: "
        f"{fmt_num(req['proposed_gfa_sqft']) + ' sq ft' if req.get('proposed_gfa_sqft') else 'not given'}; principal dwelling "
        f"GFA: {fmt_num(gfa) + ' sq ft (' + str(req.get('principal_gfa_provenance')) + ')' if gfa else 'not given'}.")
    for f in report.get("facts", []):
        val = "unknown" if f["status"] == "unknown" else (
            f"conflict: {f['value']}" if f["status"] == "conflict" else str(f["value"]))
        note = f" ({f['note']})" if f.get("note") else ""
        add("F", "fact", f["label"], f"{f['label']}: {val}{note}", key=f["key"], status=f["status"],
            source_id=f.get("source_id"))
    for i in report.get("issues", []):
        add("I", "issue", i["code"], i["text"], severity=i["severity"], code=i["code"])
    rs_by_id = {rs["ruleset_id"]: rs for rs in report.get("rulesets", [])}
    cond_ids: dict[tuple, str] = {}
    for pw in report.get("pathways", []):
        sz = pw["size"]
        lim = f"{fmt_num(sz['limit_sqft'])} sq ft" if sz.get("limit_sqft") is not None else "unknown"
        rule = (f"lesser of {fmt_num(sz['max_sqft'])} sq ft or {sz['max_pct_principal_gfa']}% of principal GFA"
                if sz["type"] == "lesser_of" else f"{fmt_num(sz['max_sqft'])} sq ft")
        proposed = req.get("proposed_gfa_sqft")
        add("P", "pathway", pw["name"],
            f"{pw['name']} ({pw['ruleset_id']}, {pw['ruleset_status']}): {pw['review']}. Project type covered: "
            f"{'yes' if pw['project_type_covered'] else 'no'}. Size figure: {rule}; computed figure: {lim}; proposed: "
            f"{fmt_num(proposed) + ' sq ft' if proposed else 'not given'}; comparison: {sz['result']}"
            f"{' (' + sz['basis'] + ')' if sz.get('basis') and sz['result'] == 'unknown' else ''}. "
            f"Determination: not determined.",
            pathway_id=pw["pathway_id"], size_result=sz["result"], figure=lim,
            proposed=f"{fmt_num(proposed)} sq ft" if proposed else None, covered=pw["project_type_covered"],
            citation=pw["citation"]["label"])
        for c in pw.get("conditions", []) + pw.get("exceptions", []):
            key = (pw["ruleset_id"], c["id"], c["status"], c.get("detail"))
            if key in cond_ids:
                continue
            cond_ids[key] = add("R", "rule", f"{pw['ruleset_id']} {c['id']}",
                                f"{c['text']} Status: {c['status'].replace('_', ' ')}{'; ' + c['detail'].rstrip('.') if c.get('detail') else ''}.",
                                status=c["status"], ruleset_id=pw["ruleset_id"],
                                citation=_cite_label(rs_by_id.get(pw["ruleset_id"]), c["citation"]))
    for rs in report.get("rulesets", []):
        for q in rs.get("requirements", []):
            add("R", "rule", f"{rs['ruleset_id']} {q['id']}", f"{q['text']} (ruleset status: {rs['status']})",
                status="requirement", ruleset_id=rs["ruleset_id"], citation=_cite_label(rs, q["citation"]))
    for m in report.get("missing", []):
        add("M", "missing", "Missing information", m)
    for s in report.get("next_steps", []):
        add("S", "next_step", "Next step", s)
    for it in items:
        it["numbers"] = sorted(_numbers(it["text"]))
    body = {"evidence_version": EVIDENCE_VERSION, "report_id": report.get("meta", {}).get("report_id"),
            "municipality": req.get("municipality"), "status": report.get("meta", {}).get("status"),
            "items": items}
    body["sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    return body


def _cite_label(rs, cid):
    for c in (rs or {}).get("citations", []):
        if c["id"] == cid:
            return c["label"]
    return cid


# --------------------------------------------------------------------------- validation

def validate(output, evidence: dict) -> list[str]:
    errs: list[str] = []
    if not isinstance(output, dict):
        return ["output is not a JSON object"]
    extra = set(output) - set(LIMITS)
    if extra:
        errs.append(f"unexpected keys: {sorted(extra)}")
    by_id = {i["id"]: i for i in evidence["items"]}
    for section, (lo, hi) in LIMITS.items():
        lst = output.get(section)
        if not isinstance(lst, list):
            errs.append(f"{section}: missing or not a list")
            continue
        if not lo <= len(lst) <= hi:
            errs.append(f"{section}: {len(lst)} items, expected {lo}-{hi}")
        for n, item in enumerate(lst):
            where = f"{section}[{n}]"
            if not isinstance(item, dict) or set(item) != {"text", "cites"}:
                errs.append(f"{where}: item must be an object with exactly 'text' and 'cites'")
                continue
            text, cites = item["text"], item["cites"]
            if not isinstance(text, str) or not text.strip():
                errs.append(f"{where}: empty text")
                continue
            if len(text) > MAX_TEXT:
                errs.append(f"{where}: text longer than {MAX_TEXT} characters")
            if not isinstance(cites, list) or not cites or not all(isinstance(c, str) for c in cites):
                errs.append(f"{where}: no citations")
                continue
            unknown = [c for c in cites if c not in by_id]
            if unknown:
                errs.append(f"{where}: unknown evidence ids {unknown}")
                continue
            cited = [by_id[c] for c in cites]
            allowed = set().union(*(set(i["numbers"]) for i in cited))
            stray = sorted(_numbers(text) - allowed)
            if stray:
                errs.append(f"{where}: numbers {stray} do not appear in cited evidence {cites}")
            if _REQUIREMENT.search(text) and not any(
                    i["kind"] in RULE_KINDS or _REQUIREMENT.search(i["text"]) for i in cited):
                errs.append(f"{where}: requirement-like statement cites no rule, pathway or requirement evidence")
            if _URL.search(text):
                errs.append(f"{where}: contains a URL")
            scan = _DEFINITION.sub("<definition>", text)
            for rx, why in BANNED:
                if rx.search(scan):
                    errs.append(f"{where}: {why} ('{rx.search(scan).group(0)}')")
    return errs


# --------------------------------------------------------------------------- providers

class Provider(Protocol):
    name: str

    def generate(self, evidence: dict) -> dict: ...


def build_request(evidence: dict) -> dict:
    """Everything a model-backed provider needs: instructions, output JSON schema and the evidence."""
    return {"instructions": INSTRUCTIONS, "output_schema": OUTPUT_SCHEMA, "evidence": evidence}


class TemplateProvider:
    """Deterministic, offline. Builds every sentence from evidence items it cites."""
    name = "template"

    def generate(self, evidence: dict) -> dict:
        items = evidence["items"]
        facts = {i["key"]: i for i in items if i["kind"] == "fact" and i["status"] != "unknown"}
        inputs = next(i for i in items if i["kind"] == "input")
        summary, questions, caveats = [], [], []

        ids = [facts[k]["id"] for k in ("parcel_id", "site_addr", "fy") if k in facts]
        if "parcel_id" in facts:
            summary.append({"text": f"Address matched to an assessor parcel. "
                                    f"{'; '.join(facts[k]['text'] for k in ('parcel_id', 'site_addr', 'fy') if k in facts)}.",
                            "cites": ids})
        if "zoning_district" in facts:
            summary.append({"text": f"Mapped {facts['zoning_district']['text'][0].lower()}"
                                    f"{facts['zoning_district']['text'][1:]}.", "cites": [facts["zoning_district"]["id"]]})
        for i in items:
            if i["kind"] == "issue" and i["severity"] in ("blocker", "high"):
                summary.append({"text": i["text"], "cites": [i["id"]]})
        for p in items:
            if p["kind"] != "pathway" or not p["covered"]:
                continue
            if p["size_result"] in ("within", "above"):
                text = (f"{p['label']}: the proposed {p['proposed']} is {p['size_result']} the {p['figure']} size figure "
                        f"computed for this pathway. This is a size comparison only; no determination has been made.")
            elif p["size_result"] == "not_compared":
                text = (f"{p['label']}: no size comparison is made because this pathway's qualifying conditions have "
                        "not been reconciled.")
            else:
                text = f"{p['label']}: the size comparison is unknown because required inputs are missing or unverified."
            summary.append({"text": text, "cites": [p["id"], inputs["id"]]})

        seen = set()
        for r in items:
            if r["kind"] == "rule" and r["status"] in ("unknown", "needs_review", "triggered", "not_evaluated",
                                                         "mapped_exposure"):
                key = r["label"].split(" ", 1)[1]
                if key in seen:
                    continue
                seen.add(key)
                q = f"Please confirm how this applies to the property: {r['text']}"
                if len(q) > MAX_TEXT:
                    q = q[:MAX_TEXT - 1].rsplit(" ", 1)[0] + "…"
                questions.append({"text": q,
                                  "cites": [r["id"]]})

        for m in items:
            if m["kind"] == "missing":
                caveats.append({"text": m["text"], "cites": [m["id"]]})
        for i in items:
            if i["kind"] == "issue" and i["code"].startswith("RULESET_UNRECONCILED"):
                caveats.append({"text": i["text"], "cites": [i["id"]]})

        return {"summary_points": summary[:10], "questions_for_municipality": questions[:8], "caveats": caveats[:6]}


class CallableProvider:
    """Adapter for any backend: fn(build_request(evidence)) -> JSON string or dict."""

    def __init__(self, fn: Callable[[dict], str | dict], name: str = "callable"):
        self.fn, self.name = fn, name

    def generate(self, evidence: dict) -> dict:
        raw = self.fn(build_request(evidence))
        return json.loads(raw) if isinstance(raw, str) else raw


# --------------------------------------------------------------------------- entry point

def interpret(report: dict, provider: Provider | None = None) -> dict:
    evidence = build_evidence(report)
    template = TemplateProvider().generate(evidence)
    t_errs = validate(template, evidence)
    if t_errs:  # a bug in the template, never shipped silently
        raise InterpretationError(f"template output failed validation: {t_errs}")
    result = {"provider": "template", "status": "ok", "errors": [], "evidence_version": EVIDENCE_VERSION,
              "evidence_sha256": evidence["sha256"], "output": template}
    if provider is not None and provider.name != "template":
        try:
            out = provider.generate(evidence)
            errs = validate(out, evidence)
        except Exception as e:  # provider failure falls back to the template
            out, errs = None, [f"provider error: {type(e).__name__}: {e}"]
        if errs:
            result.update(status="fallback", attempted_provider=provider.name, errors=errs[:25])
        else:
            result.update(provider=provider.name, output=out)
    by_id = {i["id"]: i for i in evidence["items"]}
    cited = {c for sec in result["output"].values() for it in sec for c in it["cites"]}
    result["cite_labels"] = {c: by_id[c]["label"] for c in sorted(cited)}
    return result
