# API Example Guide

Updated: 2026-03-13

## Example Collection Location
- REST client file: `examples/api/jobradar.http`
- Curl examples script: `examples/api/curl_examples.sh`
- Seed payloads: `examples/seed/`
- E2E workflow sequence: `examples/seed/workflows/e2e_demo_sequence.yaml`
- Response snapshots: `examples/snapshots/`

## Covered Endpoints
### Live now
- `GET /health`
- `POST /jobs/import/url`
- `POST /jobs/import/text`
- `GET /jobs`
- `GET /jobs/{job_id}`
- `POST /resumes/upload`
- `GET /resumes`
- `GET /resumes/{resume_id}`
- `GET /preferences`
- `PATCH /preferences`

### Placeholder (explicit)
- Trigger extraction (REST): not exposed yet
- Get extraction (REST): not exposed yet
- Trigger score (REST): not exposed yet
- Get score (REST): not exposed yet
- Get notification/digest (REST): not exposed yet
- Write feedback action (REST): not exposed yet

## How to Use
### Option A: REST Client (`.http`)
1. Open `examples/api/jobradar.http` in VS Code REST Client or JetBrains HTTP Client.
2. Set `@baseUrl` if not using `http://localhost:8000`.
3. Run requests top-down.
4. Replace `@jobId` / `@resumeId` with actual IDs from previous responses.

### Option B: Curl script
```bash
BASE_URL=http://localhost:8000 \
SEED_DIR=examples/seed \
examples/api/curl_examples.sh
```

## Worker Trigger Examples (non-REST)
Current code exposes these task names:
```bash
celery -A apps.worker.main.celery_app call ingestion.extract_job --args='["<job_id>"]'
celery -A apps.worker.main.celery_app call scoring.score_job --args='["<job_id>", "default"]'
```
Note: both tasks are placeholder implementations as of 2026-03-13.

## Field Safety Notes
- All request JSON fields in examples are derived from current router request models.
- If backend mainline updates contracts, update files in `examples/seed/` first, then rerun smoke scripts.
