"""Lightweight, zero-cost benchmark of report generation for the three sample properties.

    python3 scripts/qa_benchmark.py [--live-runs N] [--replay-runs N]

Measures (wall clock, this machine):
- offline replay of recorded responses (engine compute + rendering only), --replay-runs times each;
- HTML -> PDF rendering (headless Chromium via Node Playwright), once each;
- live runs against the public sources (free, unauthenticated), --live-runs times each, with per-request latency.
Writes qa_package/generated/benchmark.json. Nothing here costs money; live runs make ~10 public GET/POST
requests per report.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from buildcheck import engine  # noqa: E402
from buildcheck.http import Fetcher  # noqa: E402
from buildcheck.report import write_outputs  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures" / "http"
SAMPLES = [
    ("96-olde-field-rd-newton", dict(address="96 Olde Field Rd", municipality="Newton", project_type="detached",
                                     proposed_gfa=750)),
    ("22-lake-ave-newton", dict(address="22 Lake Ave", municipality="Newton", project_type="internal",
                                proposed_gfa=600, principal_gfa=2364, principal_gfa_provenance="assessor_record")),
    ("90-gore-st-cambridge", dict(address="90 Gore St", municipality="Cambridge", project_type="attached",
                                  proposed_gfa=900, principal_gfa=2954, principal_gfa_provenance="assessor_record")),
]


class TimedFetcher(Fetcher):
    def get_json(self, url, params=None, method="GET"):
        t = time.perf_counter()
        try:
            return super().get_json(url, params, method)
        finally:
            self.timings = getattr(self, "timings", [])
            self.timings.append({"host": urlparse(url).netloc, "path": urlparse(url).path[-60:], "method": method,
                                 "seconds": round(time.perf_counter() - t, 3)})


def stats(xs):
    return {"n": len(xs), "min": round(min(xs), 3), "median": round(statistics.median(xs), 3),
            "max": round(max(xs), 3)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-runs", type=int, default=2)
    ap.add_argument("--replay-runs", type=int, default=5)
    a = ap.parse_args(argv)
    out = {"measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "machine": f"{platform.system()} {platform.machine()}, Python {platform.python_version()} "
                      "(cloud development container; not a production host)",
           "samples": {}}
    tmp = Path(tempfile.mkdtemp())
    for stem, kw in SAMPLES:
        rec = {}
        times = []
        for _ in range(a.replay_runs):
            t = time.perf_counter()
            r = engine.research(**kw, fetcher=Fetcher(replay_dir=FIXTURES))
            write_outputs(r, tmp, stem, pdf=False)
            times.append(time.perf_counter() - t)
        rec["replay_engine_plus_html_seconds"] = stats(times)
        rec["requests_per_report"] = len(r["ledger"])
        rec["requests_by_host"] = {}
        for e in r["ledger"]:
            h = urlparse(e["url"]).netloc
            rec["requests_by_host"][h] = rec["requests_by_host"].get(h, 0) + 1
        t = time.perf_counter()
        write_outputs(r, tmp, stem + "-pdf", pdf=True)
        rec["pdf_render_seconds"] = round(time.perf_counter() - t, 3)
        live = []
        for i in range(a.live_runs):
            f = TimedFetcher()
            t = time.perf_counter()
            r = engine.research(**kw, fetcher=f)
            dt = time.perf_counter() - t
            live.append({"run": i + 1, "status": r["meta"]["status"], "total_seconds": round(dt, 3),
                         "requests": len(f.ledger), "per_request": getattr(f, "timings", [])})
        rec["live_runs"] = live
        if live:
            rec["live_total_seconds"] = stats([x["total_seconds"] for x in live])
        out["samples"][stem] = rec
        print(stem, json.dumps({k: v for k, v in rec.items() if k != "live_runs"}))
    dest = ROOT / "qa_package" / "generated" / "benchmark.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
