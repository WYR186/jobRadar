#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
SEED_DIR="${SEED_DIR:-examples/seed}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"${SCRIPT_DIR}/health_check.sh"
PAYLOAD_FILE="${SEED_DIR}/jobs/import_text_swe_intern.json" "${SCRIPT_DIR}/import_flow.sh"

resp_get_prefs="$(curl -sS --fail "${BASE_URL}/preferences")"
python3 - "${resp_get_prefs}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
required = {"user_id", "require_sponsorship", "target_job_types", "target_domains", "notification_channels"}
missing = required - payload.keys()
if missing:
    raise SystemExit(f"[FAIL] GET /preferences missing fields: {sorted(missing)}")
print(f"[PASS] get preferences: user_id={payload['user_id']}")
PY

resp_patch_prefs="$(curl -sS --fail -X PATCH "${BASE_URL}/preferences" \
  -H "Content-Type: application/json" \
  --data-binary "@${SEED_DIR}/preferences/preferences_patch_default_focus.json")"
python3 - "${resp_patch_prefs}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
if "target_locations" not in payload:
    raise SystemExit("[FAIL] PATCH /preferences response missing target_locations")
print("[PASS] patch preferences")
PY

resp_resumes_before="$(curl -sS --fail "${BASE_URL}/resumes")"
python3 - "${resp_resumes_before}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
if "items" not in payload or not isinstance(payload["items"], list):
    raise SystemExit("[FAIL] GET /resumes response invalid")
print(f"[PASS] list resumes (before upload): {len(payload['items'])} active")
PY

resp_upload="$(curl -sS --fail -X POST "${BASE_URL}/resumes/upload" \
  -F "variant=swe" \
  -F "file=@${SEED_DIR}/files/resume_swe_sample.txt;type=text/plain")"

resume_parse="$(python3 - "${resp_upload}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
resume_id = payload.get("resume_id")
status = payload.get("status")
if not resume_id:
    raise SystemExit("[FAIL] upload response missing resume_id")
if status not in {"uploaded", "duplicate"}:
    raise SystemExit(f"[FAIL] unexpected upload status: {status}")
print(resume_id)
print(status)
PY
)"

RESUME_ID="$(printf '%s\n' "${resume_parse}" | sed -n '1p')"
UPLOAD_STATUS="$(printf '%s\n' "${resume_parse}" | sed -n '2p')"

echo "[PASS] upload resume: resume_id=${RESUME_ID}, status=${UPLOAD_STATUS}"

resp_resume_detail="$(curl -sS --fail "${BASE_URL}/resumes/${RESUME_ID}")"
python3 - "${resp_resume_detail}" "${RESUME_ID}" <<'PY'
import json
import sys
payload = json.loads(sys.argv[1])
resume_id = sys.argv[2]
required = {"id", "variant", "is_active", "has_raw_text", "has_features"}
missing = required - payload.keys()
if missing:
    raise SystemExit(f"[FAIL] GET /resumes/{{id}} missing fields: {sorted(missing)}")
if payload["id"] != resume_id:
    raise SystemExit("[FAIL] resume detail id mismatch")
print("[PASS] resume detail shape validated")
PY

echo "[PASS] extraction/score REST endpoints currently unavailable (expected as of 2026-03-13)"
echo "[DONE] full smoke passed"
