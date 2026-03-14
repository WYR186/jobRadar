# Local Setup Runbook

Updated: 2026-03-13

## 1) Prerequisites
- Python 3.11+
- Docker + Docker Compose (recommended)
- `curl`
- Optional: `celery` CLI if running worker tasks from host

## 2) Environment Variables
1. Copy template:
```bash
cp .env.example .env
```
2. Minimum local values:
```env
DATABASE_URL=postgresql://jobradar:jobradar@localhost:5432/jobradar
REDIS_URL=redis://localhost:6379/0
DEBUG=true
```
3. Optional placeholders (not required for current smoke/demo):
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `SLACK_WEBHOOK_URL`

## 3) Start Infrastructure
```bash
docker compose up db redis -d
```

## 4) Run Migrations
```bash
docker compose --profile migrate run migrate
```
Alternative local command:
```bash
alembic upgrade head
```

## 5) Start API and Worker
### Option A: Docker
```bash
docker compose up api worker
```

### Option B: Local process mode
Terminal A:
```bash
uvicorn apps.api.main:app --reload
```
Terminal B:
```bash
celery -A apps.worker.main.celery_app worker --loglevel=info
```

## 6) Verify Startup
```bash
curl -sS http://localhost:8000/health
```
Expected shape:
```json
{"status":"ok","service":"jobradar-api","version":"0.1.0"}
```

## 7) Seed/Demo Assets Included
- Job payloads: `examples/seed/jobs/`
- Preferences payloads: `examples/seed/preferences/`
- Resume sample file: `examples/seed/files/resume_swe_sample.txt`
- Workflow examples (extraction/scoring/e2e): `examples/seed/workflows/`
- Feedback payload templates: `examples/seed/feedback/`
- Notification digest templates: `examples/seed/notifications/`
- Expected snapshots: `examples/snapshots/`

## 8) Known Mainline Dependencies
- Extraction REST endpoints: not exposed yet.
- Score REST endpoints: not exposed yet.
- Notification/digest REST endpoints: not exposed yet.
- Feedback REST endpoints: not exposed yet.
- Worker tasks `ingestion.extract_job` and `scoring.score_job` exist but currently return placeholder payloads.
