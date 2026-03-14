#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
SEED_DIR="${SEED_DIR:-examples/seed}"
JOB_ID="${JOB_ID:-}"
RESUME_ID="${RESUME_ID:-}"

print_section() {
  echo
  echo "== $1 =="
}

print_section "Health"
curl -sS "${BASE_URL}/health"
echo

print_section "Import job by URL"
curl -sS -X POST "${BASE_URL}/jobs/import/url" \
  -H "Content-Type: application/json" \
  --data-binary "@${SEED_DIR}/jobs/import_url_greenhouse.json"
echo

print_section "Import job by text"
IMPORT_RESP="$(curl -sS -X POST "${BASE_URL}/jobs/import/text" \
  -H "Content-Type: application/json" \
  --data-binary "@${SEED_DIR}/jobs/import_text_swe_intern.json")"
echo "${IMPORT_RESP}"
echo

if [[ -z "${JOB_ID}" ]]; then
  JOB_ID="$(printf '%s' "${IMPORT_RESP}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("job_id", ""))')"
fi

print_section "List jobs"
curl -sS "${BASE_URL}/jobs?limit=20&offset=0"
echo

if [[ -n "${JOB_ID}" ]]; then
  print_section "Get job detail (${JOB_ID})"
  curl -sS "${BASE_URL}/jobs/${JOB_ID}"
  echo
fi

print_section "Get preferences"
curl -sS "${BASE_URL}/preferences"
echo

print_section "Patch preferences"
curl -sS -X PATCH "${BASE_URL}/preferences" \
  -H "Content-Type: application/json" \
  --data-binary "@${SEED_DIR}/preferences/preferences_patch_default_focus.json"
echo

print_section "Upload resume"
UPLOAD_RESP="$(curl -sS -X POST "${BASE_URL}/resumes/upload" \
  -F "variant=swe" \
  -F "file=@${SEED_DIR}/files/resume_swe_sample.txt;type=text/plain")"
echo "${UPLOAD_RESP}"
echo

if [[ -z "${RESUME_ID}" ]]; then
  RESUME_ID="$(printf '%s' "${UPLOAD_RESP}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("resume_id", ""))')"
fi

print_section "List resumes"
curl -sS "${BASE_URL}/resumes"
echo

if [[ -n "${RESUME_ID}" ]]; then
  print_section "Get resume detail (${RESUME_ID})"
  curl -sS "${BASE_URL}/resumes/${RESUME_ID}"
  echo
fi

print_section "Extraction/Scoring placeholders"
echo "No REST endpoints yet (as of 2026-03-13)."
echo "Trigger extraction worker: celery -A apps.worker.main.celery_app call ingestion.extract_job --args='[\"<job_id>\"]'"
echo "Trigger scoring worker:   celery -A apps.worker.main.celery_app call scoring.score_job --args='[\"<job_id>\", \"default\"]'"
echo "Notification/digest REST endpoint: not exposed"
echo "Feedback REST endpoint: not exposed"
