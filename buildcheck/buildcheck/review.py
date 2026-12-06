"""Human review workflow: record reviewer, time, checklist, corrections and unresolved issues.

    python -m buildcheck.review record samples/22-lake-ave-newton.json --reviewer "A. Reviewer" \
        --minutes 14 --checked all --correction "..." --unresolved "..." --decision changes_requested
    python -m buildcheck.review summary

Reviews are appended to reviews/reviews.jsonl (one JSON object per line). Recording a review also
writes the latest review block into the report JSON and re-renders its HTML.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REVIEWS_PATH = Path(__file__).resolve().parent.parent / "reviews" / "reviews.jsonl"
DECISIONS = ("approved", "changes_requested", "rejected")

CHECKLIST = [
    {"id": "parcel_match", "text": "Parcel and address match confirmed on the MassGIS property viewer or assessor database."},
    {"id": "zoning", "text": "Zoning district(s) and overlays confirmed against the municipality's adopted zoning map."},
    {"id": "rules", "text": "Each rule pathway, requirement and citation checked against current official text; "
                            "unreconciled items labelled as such or removed."},
    {"id": "no_eligibility", "text": "No statement implies approval, eligibility or a permit outcome."},
    {"id": "summary", "text": "Each summary point, question and caveat is supported by the evidence it cites; "
                              "nothing in the summary goes beyond the report body."},
    {"id": "facts_sourced", "text": "Every property fact has a source or is marked unknown; at least three facts "
                                    "spot-checked against the source."},
    {"id": "inputs", "text": "Customer inputs (project type, sizes, GFA provenance) reflected correctly; "
                             "missing-data items accurate."},
    {"id": "privacy", "text": "No unnecessary personal information (owner names, contact details) in the report."},
    {"id": "time", "text": "Review time recorded."},
]
CHECK_IDS = [c["id"] for c in CHECKLIST]
TARGET_MINUTES = 15


class ReviewError(ValueError):
    pass


def make_review(report: dict, report_bytes: bytes, reviewer: str, minutes: float, checked: list[str],
                decision: str, corrections: list[str] | None = None, unresolved: list[str] | None = None,
                notes: str | None = None, now: datetime | None = None) -> dict:
    if not reviewer or not reviewer.strip():
        raise ReviewError("reviewer is required")
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or not 0 < minutes < 600:
        raise ReviewError("minutes must be a positive number (under 600)")
    if decision not in DECISIONS:
        raise ReviewError(f"decision must be one of {DECISIONS}")
    unknown = set(checked) - set(CHECK_IDS)
    if unknown:
        raise ReviewError(f"unknown checklist ids: {sorted(unknown)}")
    corrections, unresolved = list(corrections or []), list(unresolved or [])
    checklist = {cid: cid in checked for cid in CHECK_IDS}
    if decision == "approved":
        missing = [k for k, v in checklist.items() if not v]
        if missing:
            raise ReviewError(f"cannot approve: checklist items not confirmed: {missing}")
        if unresolved:
            raise ReviewError("cannot approve with unresolved issues")
        if report.get("meta", {}).get("status") != "draft_pending_review":
            raise ReviewError(f"cannot approve a report with status {report.get('meta', {}).get('status')}")
    return {
        "report_id": report.get("meta", {}).get("report_id"),
        "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
        "engine_version": report.get("meta", {}).get("engine_version"),
        "municipality": report.get("request", {}).get("municipality"),
        "reviewer": reviewer.strip(),
        "minutes": minutes,
        "within_target": minutes <= TARGET_MINUTES,
        "checklist": checklist,
        "corrections": corrections,
        "unresolved": unresolved,
        "decision": decision,
        "notes": notes,
        "recorded_at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
    }


def load_reviews(path: Path = REVIEWS_PATH) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def approved_report_ids(path: Path = REVIEWS_PATH) -> set[str]:
    """Report ids whose latest review is an approval."""
    latest: dict[str, dict] = {}
    for r in load_reviews(path):
        latest[r["report_id"]] = r
    return {rid for rid, r in latest.items() if r["decision"] == "approved"}


def record(report_path: Path, review_path: Path = REVIEWS_PATH, rerender: bool = True, **kw) -> dict:
    raw = report_path.read_bytes()
    report = json.loads(raw)
    rev = make_review(report, raw, **kw)
    rev["report_file"] = report_path.name
    review_path.parent.mkdir(parents=True, exist_ok=True)
    with review_path.open("a") as fh:
        fh.write(json.dumps(rev) + "\n")
    report["review"] = {"status": rev["decision"], "reviewer": rev["reviewer"], "reviewed_at": rev["recorded_at"],
                        "minutes": rev["minutes"], "corrections": rev["corrections"], "unresolved": rev["unresolved"],
                        "checklist": CHECKLIST, "checked": rev["checklist"]}
    report_path.write_text(json.dumps(report, indent=1, default=str))
    if rerender:
        from .report import render_html
        report_path.with_suffix(".html").write_text(render_html(report))
    return rev


def summary(path: Path = REVIEWS_PATH) -> dict:
    revs = load_reviews(path)
    mins = [r["minutes"] for r in revs]
    return {
        "reviews": len(revs),
        "approved_reports": len(approved_report_ids(path)),
        "mean_minutes": round(sum(mins) / len(mins), 1) if mins else None,
        "max_minutes": max(mins) if mins else None,
        "over_target": sum(1 for m in mins if m > TARGET_MINUTES),
        "corrections": sum(len(r["corrections"]) for r in revs),
        "open_unresolved": [u for r in revs for u in r["unresolved"]],
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="buildcheck.review")
    sub = p.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("record")
    rp.add_argument("report", type=Path)
    rp.add_argument("--reviewer", required=True)
    rp.add_argument("--minutes", type=float, required=True)
    rp.add_argument("--checked", default="", help=f"comma list of {','.join(CHECK_IDS)} or 'all'")
    rp.add_argument("--decision", choices=DECISIONS, required=True)
    rp.add_argument("--correction", action="append", default=[])
    rp.add_argument("--unresolved", action="append", default=[])
    rp.add_argument("--notes")
    sub.add_parser("summary")
    sub.add_parser("checklist")
    a = p.parse_args(argv)
    if a.cmd == "checklist":
        for c in CHECKLIST:
            print(f"{c['id']:16} {c['text']}")
        return 0
    if a.cmd == "summary":
        print(json.dumps(summary(), indent=1))
        return 0
    checked = CHECK_IDS if a.checked == "all" else [c for c in a.checked.split(",") if c]
    try:
        rev = record(a.report, reviewer=a.reviewer, minutes=a.minutes, checked=checked, decision=a.decision,
                     corrections=a.correction, unresolved=a.unresolved, notes=a.notes)
    except ReviewError as e:
        print(f"review not recorded: {e}", file=sys.stderr)
        return 2
    print(json.dumps(rev, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
