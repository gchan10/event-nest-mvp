#!/usr/bin/env bash
# Re-record live source responses used by the offline tests. Run from buildcheck/.
# Inputs only affect the screen, not the requests, so one run per address suffices.
set -euo pipefail
R=tests/fixtures/http
OUT=$(mktemp -d)
cases=(
  "96 Olde Field Rd|Newton"
  "22 Lake Ave|Newton"
  "246 Walnut St|Newton"
  "33 Schol St|Newton"
  "1 Main St|Newton"
  "90 Gore St|Cambridge"
  "102 Gore St|Cambridge"
  "7 Springfield St|Cambridge"
)
for c in "${cases[@]}"; do
  IFS='|' read -r addr town <<< "$c"
  python3 -m buildcheck.cli "$addr" "$town" --project-type detached --proposed 700 --out "$OUT" --record "$R" >/dev/null || true
  echo "recorded: $addr, $town"
done
