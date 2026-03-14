#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"

resp="$(curl -sS --fail "${BASE_URL}/health")"

python3 - "${resp}" <<'PY'
import json
import sys

payload = json.loads(sys.argv[1])
required = {"status", "service", "version"}
missing = required - payload.keys()
if missing:
    raise SystemExit(f"[FAIL] /health missing fields: {sorted(missing)}")
if payload["status"] != "ok":
    raise SystemExit(f"[FAIL] /health status != ok: {payload['status']}")
print(f"[PASS] /health OK: service={payload['service']}, version={payload['version']}")
PY
