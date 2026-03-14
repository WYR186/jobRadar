#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
PAYLOAD_FILE="${PAYLOAD_FILE:-examples/seed/jobs/import_text_swe_intern.json}"

if [[ ! -f "${PAYLOAD_FILE}" ]]; then
  echo "[FAIL] payload not found: ${PAYLOAD_FILE}" >&2
  exit 1
fi

resp_health="$(curl -sS --fail "${BASE_URL}/health")"
python3 - "${resp_health}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
if payload.get("status") != "ok":
    raise SystemExit("[FAIL] API is not healthy")
print("[PASS] health pre-check")
PY

resp_import="$(curl -sS --fail -X POST "${BASE_URL}/jobs/import/text" \
  -H "Content-Type: application/json" \
  --data-binary "@${PAYLOAD_FILE}")"

parse_out="$(python3 - "${resp_import}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
job_id = payload.get("job_id")
status = payload.get("status")
if not job_id:
    raise SystemExit("[FAIL] import response missing job_id")
if status not in {"created", "duplicate", "queued"}:
    raise SystemExit(f"[FAIL] unexpected import status: {status}")
print(job_id)
print(status)
PY
)"

JOB_ID="$(printf '%s\n' "${parse_out}" | sed -n '1p')"
IMPORT_STATUS="$(printf '%s\n' "${parse_out}" | sed -n '2p')"

echo "[PASS] import/text: job_id=${JOB_ID}, status=${IMPORT_STATUS}"

resp_list="$(curl -sS --fail "${BASE_URL}/jobs?limit=10&offset=0")"
python3 - "${resp_list}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
if not isinstance(payload.get("total"), int):
    raise SystemExit("[FAIL] /jobs total is not int")
if not isinstance(payload.get("items"), list):
    raise SystemExit("[FAIL] /jobs items is not list")
print(f"[PASS] list jobs: total={payload['total']}, returned={len(payload['items'])}")
PY

resp_detail="$(curl -sS --fail "${BASE_URL}/jobs/${JOB_ID}")"
python3 - "${resp_detail}" "${JOB_ID}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
job_id = sys.argv[2]
required = {"id", "title", "company", "has_raw_text", "has_extraction"}
missing = required - payload.keys()
if missing:
    raise SystemExit(f"[FAIL] /jobs/{{id}} missing fields: {sorted(missing)}")
if payload["id"] != job_id:
    raise SystemExit(f"[FAIL] detail id mismatch: expected {job_id}, got {payload['id']}")
print("[PASS] job detail shape validated")
PY

echo "[DONE] import flow smoke passed"
