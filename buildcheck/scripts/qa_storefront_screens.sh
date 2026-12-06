#!/usr/bin/env bash
# Start two throwaway local storefront servers (gate enforced; test mode) on 127.0.0.1 with temporary
# SQLite files and replayed address lookups (no network), capture desktop and mobile screenshots plus
# visible copy, then stop the servers. Run from buildcheck/. Output: $1 or qa_package/generated/storefront/
set -euo pipefail
OUT=${1:-qa_package/generated/storefront}
TMP=$(mktemp -d)
mkdir -p "$OUT"
SERVE='import sys
from pathlib import Path
from wsgiref.simple_server import make_server
from buildcheck import storefront as sf
srv = make_server("127.0.0.1", int(sys.argv[1]), sf.App(sf.Store(Path(sys.argv[2]))), handler_class=sf.QuietHandler)
srv.serve_forever()'
export BUILDCHECK_STOREFRONT_REPLAY=tests/fixtures/http
python3 -c 'import sys,pathlib; [f.unlink() for f in pathlib.Path(sys.argv[1]).glob("*.png")]' "$OUT"  # stale screens
python3 -c "$SERVE" 8091 "$TMP/gate.sqlite3" 2>"$TMP/gate.log" & P1=$!
BUILDCHECK_STOREFRONT_TEST_MODE=1 python3 -c "$SERVE" 8092 "$TMP/test.sqlite3" 2>"$TMP/test.log" & P2=$!
trap 'kill $P1 $P2 2>/dev/null || true' EXIT
for i in $(seq 1 50); do
  curl -sf -o /dev/null http://127.0.0.1:8091/ && curl -sf -o /dev/null http://127.0.0.1:8092/ && break
  python3 -c 'import time; time.sleep(0.2)'
done
node scripts/qa_storefront_capture.cjs http://127.0.0.1:8091 http://127.0.0.1:8092 "$OUT"
echo "--- server request logs (method, route, status only) ---"
cat "$TMP/gate.log" "$TMP/test.log" > "$OUT/server_request_log.txt"
cat "$OUT/server_request_log.txt" | head -20
