"""BuildCheck command line.

    python -m buildcheck.cli "33 School St" Newton --project-type detached --proposed 650 \
        --principal-gfa 1800 --gfa-provenance owner_measured --out out/ [--pdf]

Exit codes: 0 draft produced, 2 input rejected / unsupported town, 3 source unavailable,
4 parcel ambiguous or not found, 5 report incomplete (a blocker remained).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .engine import research
from .http import Fetcher
from .report import write_outputs

EXIT = {"draft_pending_review": 0, "rejected": 2, "source_unavailable": 3, "ambiguous": 4,
        "not_found": 4, "incomplete": 5}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="buildcheck", description="ADU public-record research (draft reports)")
    p.add_argument("address", help="street address, e.g. '33 School St'")
    p.add_argument("municipality", help="Newton or Cambridge")
    p.add_argument("--project-type", required=True, choices=["detached", "attached", "internal"])
    p.add_argument("--proposed", type=float, help="proposed ADU gross floor area, sq ft")
    p.add_argument("--principal-gfa", type=float, help="principal dwelling gross floor area, sq ft")
    p.add_argument("--gfa-provenance", choices=["owner_measured", "architect_plans", "permit_record",
                                                "assessor_record", "other"])
    p.add_argument("--out", type=Path, default=Path("out"))
    p.add_argument("--pdf", action="store_true", help="also write a PDF (needs Node Playwright)")
    p.add_argument("--record", type=Path, help="save raw source responses here")
    p.add_argument("--replay", type=Path, help="serve source responses from a recording (offline)")
    a = p.parse_args(argv)

    num = lambda v: int(v) if v is not None and float(v).is_integer() else v
    f = Fetcher(record_dir=a.record, replay_dir=a.replay)
    rep = research(a.address, a.municipality, a.project_type, num(a.proposed), num(a.principal_gfa),
                   a.gfa_provenance, fetcher=f)
    stem = re.sub(r"[^a-z0-9]+", "-", f"{a.address} {a.municipality}".lower()).strip("-")
    paths = write_outputs(rep, a.out, stem, pdf=a.pdf)
    status = rep["meta"]["status"]
    print(f"status: {status}")
    for i in rep["issues"]:
        print(f"  [{i['severity']}] {i['text']}")
    for k, v in paths.items():
        print(f"{k}: {v}")
    return EXIT.get(status, 1)


if __name__ == "__main__":
    sys.exit(main())
