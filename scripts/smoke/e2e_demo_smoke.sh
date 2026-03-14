#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
SEED_DIR="${SEED_DIR:-examples/seed}"
ALLOW_PLACEHOLDER="${ALLOW_PLACEHOLDER:-1}"

EXTRACTION_GET_PATH="${EXTRACTION_GET_PATH:-}"
SCORE_GET_PATH="${SCORE_GET_PATH:-}"
NOTIFICATION_LIST_PATH="${NOTIFICATION_LIST_PATH:-}"
FEEDBACK_POST_PATH="${FEEDBACK_POST_PATH:-}"

IMPORT_PAYLOAD_FILE="${IMPORT_PAYLOAD_FILE:-${SEED_DIR}/jobs/import_text_swe_intern.json}"
PREFERENCES_PAYLOAD_FILE="${PREFERENCES_PAYLOAD_FILE:-${SEED_DIR}/preferences/preferences_patch_default_focus.json}"
RESUME_FILE="${RESUME_FILE:-${SEED_DIR}/files/resume_swe_sample.txt}"
FEEDBACK_PAYLOAD_FILE="${FEEDBACK_PAYLOAD_FILE:-${SEED_DIR}/feedback/feedback_action_applied.json}"

FAILURES=0
WARNINGS=0

pass() { echo "[PASS] $*"; }
warn() {
  WARNINGS=$((WARNINGS + 1))
  echo "[WARN] $*"
}
fail() {
  FAILURES=$((FAILURES + 1))
  echo "[FAIL] $*"
}

assert_file() {
  local f="$1"
  if [[ ! -f "$f" ]]; then
    fail "Missing required file: $f"
  fi
}

resolve_path_template() {
  local tmpl="$1"
  local job_id="$2"
  printf '%s' "${tmpl//\{job_id\}/$job_id}"
}

assert_file "$IMPORT_PAYLOAD_FILE"
assert_file "$PREFERENCES_PAYLOAD_FILE"
assert_file "$RESUME_FILE"

if [[ ! -f "$FEEDBACK_PAYLOAD_FILE" ]]; then
  warn "Feedback payload file not found: $FEEDBACK_PAYLOAD_FILE"
fi

# 1) Health
if resp_health="$(curl -sS --fail "${BASE_URL}/health")"; then
  if python3 - "$resp_health" <<'PY'
import json, sys
p = json.loads(sys.argv[1])
required = {"status", "service", "version"}
missing = required - p.keys()
if missing:
    raise SystemExit(1)
if p["status"] != "ok":
    raise SystemExit(1)
PY
  then
    pass "health endpoint reachable and shape valid"
  else
    fail "health response shape invalid"
  fi
else
  fail "health endpoint unreachable: ${BASE_URL}/health"
fi

# 2) Import job
JOB_ID=""
if resp_import="$(curl -sS --fail -X POST "${BASE_URL}/jobs/import/text" -H "Content-Type: application/json" --data-binary "@${IMPORT_PAYLOAD_FILE}")"; then
  parsed="$(python3 - "$resp_import" <<'PY'
import json, sys
p = json.loads(sys.argv[1])
job_id = p.get("job_id", "")
status = p.get("status", "")
if not job_id:
    raise SystemExit(1)
if status not in {"created", "duplicate", "queued"}:
    raise SystemExit(1)
print(job_id)
print(status)
PY
)" || true
  JOB_ID="$(printf '%s\n' "$parsed" | sed -n '1p')"
  STATUS="$(printf '%s\n' "$parsed" | sed -n '2p')"
  if [[ -n "$JOB_ID" ]]; then
    pass "import/text succeeded: job_id=${JOB_ID}, status=${STATUS}"
  else
    fail "import/text response invalid"
  fi
else
  fail "import/text request failed"
fi

# 3) Job detail
if [[ -n "$JOB_ID" ]]; then
  if resp_detail="$(curl -sS --fail "${BASE_URL}/jobs/${JOB_ID}")"; then
    has_extraction="$(python3 - "$resp_detail" <<'PY'
import json, sys
p = json.loads(sys.argv[1])
required = {"id", "title", "company", "has_raw_text", "has_extraction"}
missing = required - p.keys()
if missing:
    raise SystemExit(1)
print("true" if p.get("has_extraction") else "false")
PY
)" || true
    if [[ "$has_extraction" == "true" || "$has_extraction" == "false" ]]; then
      pass "job detail shape valid (has_extraction=${has_extraction})"
    else
      fail "job detail response missing required fields"
    fi
  else
    fail "job detail request failed for job_id=${JOB_ID}"
  fi
else
  fail "skipping job detail because job_id unavailable"
fi

# 4) Preferences
if resp_prefs="$(curl -sS --fail "${BASE_URL}/preferences")"; then
  if python3 - "$resp_prefs" <<'PY'
import json, sys
p = json.loads(sys.argv[1])
required = {"user_id", "require_sponsorship", "target_job_types", "target_domains", "notification_channels"}
missing = required - p.keys()
if missing:
    raise SystemExit(1)
PY
  then
    pass "get preferences shape valid"
  else
    fail "get preferences response invalid"
  fi
else
  fail "get preferences request failed"
fi

if curl -sS --fail -X PATCH "${BASE_URL}/preferences" -H "Content-Type: application/json" --data-binary "@${PREFERENCES_PAYLOAD_FILE}" > /dev/null; then
  pass "patch preferences request succeeded"
else
  fail "patch preferences request failed"
fi

# 5) Resume upload
RESUME_ID=""
if resp_upload="$(curl -sS --fail -X POST "${BASE_URL}/resumes/upload" -F "variant=swe" -F "file=@${RESUME_FILE};type=text/plain")"; then
  parsed_resume="$(python3 - "$resp_upload" <<'PY'
import json, sys
p = json.loads(sys.argv[1])
rid = p.get("resume_id", "")
status = p.get("status", "")
if not rid:
    raise SystemExit(1)
if status not in {"uploaded", "duplicate"}:
    raise SystemExit(1)
print(rid)
print(status)
PY
)" || true
  RESUME_ID="$(printf '%s\n' "$parsed_resume" | sed -n '1p')"
  RSTATUS="$(printf '%s\n' "$parsed_resume" | sed -n '2p')"
  if [[ -n "$RESUME_ID" ]]; then
    pass "resume upload succeeded: resume_id=${RESUME_ID}, status=${RSTATUS}"
  else
    fail "resume upload response invalid"
  fi
else
  fail "resume upload request failed"
fi

# 6) Extraction probe (optional)
if [[ -n "$EXTRACTION_GET_PATH" && -n "$JOB_ID" ]]; then
  extraction_path="$(resolve_path_template "$EXTRACTION_GET_PATH" "$JOB_ID")"
  if curl -sS --fail "${BASE_URL}${extraction_path}" > /dev/null; then
    pass "extraction probe reachable at ${extraction_path}"
  else
    fail "extraction probe failed at ${extraction_path}"
  fi
else
  if [[ "$ALLOW_PLACEHOLDER" == "1" ]]; then
    warn "extraction endpoint probe skipped (placeholder mode)"
  else
    fail "extraction endpoint probe missing and placeholder mode disabled"
  fi
fi

# 7) Score probe (optional)
if [[ -n "$SCORE_GET_PATH" && -n "$JOB_ID" ]]; then
  score_path="$(resolve_path_template "$SCORE_GET_PATH" "$JOB_ID")"
  if curl -sS --fail "${BASE_URL}${score_path}" > /dev/null; then
    pass "score probe reachable at ${score_path}"
  else
    fail "score probe failed at ${score_path}"
  fi
else
  if [[ "$ALLOW_PLACEHOLDER" == "1" ]]; then
    warn "score endpoint probe skipped (placeholder mode)"
  else
    fail "score endpoint probe missing and placeholder mode disabled"
  fi
fi

# 8) Notification probe (optional)
if [[ -n "$NOTIFICATION_LIST_PATH" ]]; then
  if curl -sS --fail "${BASE_URL}${NOTIFICATION_LIST_PATH}" > /dev/null; then
    pass "notification probe reachable at ${NOTIFICATION_LIST_PATH}"
  else
    fail "notification probe failed at ${NOTIFICATION_LIST_PATH}"
  fi
else
  if [[ "$ALLOW_PLACEHOLDER" == "1" ]]; then
    warn "notification endpoint probe skipped (placeholder mode)"
  else
    fail "notification endpoint probe missing and placeholder mode disabled"
  fi
fi

# 9) Feedback probe (optional)
if [[ -n "$FEEDBACK_POST_PATH" ]]; then
  if [[ -f "$FEEDBACK_PAYLOAD_FILE" ]]; then
    tmp_feedback="$(mktemp)"
    sed "s/REPLACE_WITH_JOB_ID/${JOB_ID}/g" "$FEEDBACK_PAYLOAD_FILE" > "$tmp_feedback"
    if curl -sS --fail -X POST "${BASE_URL}${FEEDBACK_POST_PATH}" -H "Content-Type: application/json" --data-binary "@${tmp_feedback}" > /dev/null; then
      pass "feedback probe succeeded at ${FEEDBACK_POST_PATH}"
    else
      fail "feedback probe failed at ${FEEDBACK_POST_PATH}"
    fi
    rm -f "$tmp_feedback"
  else
    fail "feedback probe requested but payload file missing: ${FEEDBACK_PAYLOAD_FILE}"
  fi
else
  if [[ "$ALLOW_PLACEHOLDER" == "1" ]]; then
    warn "feedback endpoint probe skipped (placeholder mode)"
  else
    fail "feedback endpoint probe missing and placeholder mode disabled"
  fi
fi

echo
echo "[SUMMARY] failures=${FAILURES}, warnings=${WARNINGS}"
if [[ "$FAILURES" -gt 0 ]]; then
  exit 1
fi
