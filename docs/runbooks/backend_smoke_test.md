# Backend Smoke Test Runbook

Updated: 2026-03-13

## Goal
Quickly validate that local backend is reachable and core API flows are working.

## Preconditions
- API is running at `http://localhost:8000` (or override via `BASE_URL`).
- DB migrations are applied.
- For upload checks, `examples/seed/files/resume_swe_sample.txt` exists.

## Scripts
- `scripts/smoke/health_check.sh`
- `scripts/smoke/import_flow.sh`
- `scripts/smoke/full_smoke.sh`
- `scripts/smoke/e2e_demo_smoke.sh`
- `scripts/smoke/response_shape_probe.sh`

## Quick Commands
### 1) Health only
```bash
BASE_URL=http://localhost:8000 scripts/smoke/health_check.sh
```

### 2) Import flow only
```bash
BASE_URL=http://localhost:8000 \
PAYLOAD_FILE=examples/seed/jobs/import_text_swe_intern.json \
scripts/smoke/import_flow.sh
```

### 3) Full smoke
```bash
BASE_URL=http://localhost:8000 \
SEED_DIR=examples/seed \
scripts/smoke/full_smoke.sh
```

### 4) E2E smoke (placeholder-aware)
```bash
BASE_URL=http://localhost:8000 \
SEED_DIR=examples/seed \
scripts/smoke/e2e_demo_smoke.sh
```

### 5) Quick shape probe
```bash
scripts/smoke/response_shape_probe.sh \
  http://localhost:8000/health status service version
```

## What Full Smoke Validates
- Service startup and `/health` response shape
- `POST /jobs/import/text` and import status (`created|duplicate|queued`)
- `GET /jobs` response structure
- `GET /jobs/{job_id}` detail structure
- `GET/PATCH /preferences`
- `GET /resumes`
- `POST /resumes/upload` and `GET /resumes/{resume_id}`

## Current Expected Placeholder Behavior
- Extraction and scoring REST endpoints are not available yet.
- Notification/digest and feedback REST endpoints are not available yet.
- `e2e_demo_smoke.sh` reports these stages as warnings in placeholder mode.

## Common Failures
- `curl: (7) Failed to connect`: API not started or wrong `BASE_URL`.
- `500` on import/upload: DB not migrated or DB connection misconfigured.
- `422` on import: payload file edited with invalid fields.
