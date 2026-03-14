# Backend Handoff — JobRadar API

## Architecture Summary

JobRadar is an AI job intelligence system for F1-OPT visa holders.

**Tech stack:**
- FastAPI (async-capable, sync endpoints used throughout)
- SQLAlchemy 2.0 with Mapped/mapped_column declarative syntax
- Pydantic v2 with `model_config = ConfigDict(from_attributes=True)`
- PostgreSQL (primary data store)
- Alembic for schema migrations
- Celery + Redis for background task processing

**Monorepo layout:**

```
apps/
  api/         FastAPI application (main.py + routers/)
  worker/      Celery worker (main.py + tasks/)
core/
  domain/      (reserved for future domain objects)
  schemas/     Pydantic contracts (extraction, scoring, notification, job, user)
  services/    Business logic layer
infra/
  db/
    models/    SQLAlchemy ORM models
    session.py SessionLocal factory
    base.py    DeclarativeBase
  config.py    Settings from environment variables
  logging_config.py  Structlog configuration
alembic/
  versions/    Migration files (0001 → 0006)
docs/
  architecture/  System architecture documentation
```

---

## All API Endpoints

### Jobs — prefix `/jobs`

| Method | Path                       | Description                               |
|--------|----------------------------|-------------------------------------------|
| POST   | `/jobs/import/url`         | Import a job by URL (queues fetch task)   |
| POST   | `/jobs/import/text`        | Import a job by pasting raw JD text       |
| GET    | `/jobs`                    | List jobs with filters                    |
| GET    | `/jobs/{job_id}`           | Get job detail                            |
| POST   | `/jobs/{job_id}/pipeline`  | Run full pipeline (extract+score+notify)  |

**List filters:** `sponsorship_status`, `job_type`, `source`, `remote`, `limit`, `offset`

### Extraction — prefix `/jobs`

| Method | Path                             | Description                        |
|--------|----------------------------------|------------------------------------|
| POST   | `/jobs/{job_id}/extract`         | Run JD extraction pipeline         |
| GET    | `/jobs/{job_id}/extraction`      | Get extraction result              |
| POST   | `/jobs/{job_id}/reextract`       | Force re-extraction                |
| GET    | `/jobs/{job_id}/intelligence`    | Rich intelligence view             |

### Scoring — prefix `/jobs`

| Method | Path                         | Description                              |
|--------|------------------------------|------------------------------------------|
| POST   | `/jobs/{job_id}/score`       | Score a job (auto-extracts if needed)    |
| GET    | `/jobs/{job_id}/score`       | Get latest score                         |
| POST   | `/jobs/{job_id}/rescore`     | Force re-score                           |
| GET    | `/jobs/{job_id}/decision`    | Decision support view (compact)          |

### Notifications — prefix `/notifications`

| Method | Path                             | Description                        |
|--------|----------------------------------|------------------------------------|
| GET    | `/notifications`                 | List notifications                 |
| GET    | `/notifications/latest`          | Latest notification (optionally by job) |
| POST   | `/notifications/test`            | Send test console notification     |
| GET    | `/notifications/digests/latest`  | Get latest digest record           |
| POST   | `/notifications/digests/generate`| Generate a digest now              |

### Feedback — prefix `/feedback`

| Method | Path                            | Description                         |
|--------|---------------------------------|-------------------------------------|
| POST   | `/feedback/{job_id}/feedback`   | Record feedback event               |
| GET    | `/feedback`                     | List feedback events                |
| GET    | `/feedback/stats`               | Application funnel statistics       |

### Aggregate — prefix `/aggregate` *(Phase 6)*

| Method | Path                                  | Description                                |
|--------|---------------------------------------|--------------------------------------------|
| GET    | `/aggregate/jobs/{job_id}`            | Full job detail aggregate                  |
| GET    | `/aggregate/jobs/{job_id}/decision`   | Decision support summary                   |
| GET    | `/aggregate/digest`                   | Digest view of top scored jobs             |
| GET    | `/aggregate/feedback/summary`         | Feedback funnel summary with conversion rates |
| POST   | `/aggregate/jobs/{job_id}/pipeline`   | Run full pipeline (alias for jobs router)  |

### Resumes — prefix `/resumes`

Resume CRUD and feature extraction. See `apps/api/routers/resumes.py`.

### Preferences — prefix `/preferences`

User preferences CRUD. See `apps/api/routers/preferences.py`.

### Health

| Method | Path      | Description    |
|--------|-----------|----------------|
| GET    | `/health` | Health check   |

---

## Key Schema Contracts

### CanonicalJob (core/schemas/job.py)

The normalized job representation after import. Key fields:
- `job_id`, `title`, `company_name`, `source`, `source_url`, `apply_url`
- `sponsorship_status` (confirmed | likely | unknown | unlikely | denied)
- `job_type` (intern | new_grad | full_time | unknown)
- `level` (intern | new_grad | mid | senior | staff | unknown)
- `tech_stack`, `domains`, `location`, `remote`

### ExtractionResult v2.0 (core/schemas/extraction.py)

Full JD intelligence output. Key fields:
- `schema_version = "2.0"`, `extractor_version`, `pipeline_version`
- `sponsor` (SponsorDetectionResult): decision (yes/no/unclear), confidence, evidence
- `sponsorship_status`, `sponsorship_confidence`, `sponsorship_notes`
- `work_auth_signals` (list[WorkAuthSignal]): structured visa signals
- `red_flags`, `realism_notes`
- `required_skills`, `preferred_skills`, `tech_stack`, `domains`
- `job_family`, `level`, `job_type`, `remote_type`
- `evidence_spans` (list[EvidenceSpan]): text evidence with section and confidence

### ScoringResult (core/schemas/scoring.py)

Full scoring output. Key fields:
- `schema_version = "2.0"`, `scoring_version`, `classifier_version`
- `classification` (ClassificationLabel): Qualified | Stretch | Low Chance | Blocked
- `overall_score` (0.0–1.0)
- `worth_applying` (bool), `priority` (high | normal | low)
- `eligibility` (EligibilityScore): sponsor_fit, level_fit, experience_fit, education_fit
- `tech_fit` (TechFitScore): required_skills_coverage, domain_alignment
- `project_relevance` (ProjectRelevanceScore): variant_alignment
- `risk` (RiskPenalty): penalty + reasons
- `explanation` (ExplanationPayload): top_reasons, missing_skills, red_flags, caution_notes

### ClassificationLabel (core/schemas/scoring.py)

| Value       | Meaning                                           |
|-------------|---------------------------------------------------|
| Qualified   | Strong fit; apply immediately                     |
| Stretch     | Possible fit; worth trying                        |
| Low Chance  | Poor fit or uncertain eligibility                 |
| Blocked     | Hard block: sponsor denied, clearance required    |

---

## Celery Tasks

### Task Registry

| Task name                    | Module                              | Description                             |
|------------------------------|-------------------------------------|-----------------------------------------|
| `ingestion.fetch_job_url`    | `apps.worker.tasks.ingestion`       | Fetch raw content from URL              |
| `ingestion.extract_job`      | `apps.worker.tasks.ingestion`       | Run extraction pipeline + chain score/notify |
| `digest.generate_digest`     | `apps.worker.tasks.digest` (if exists) | Generate daily digest                |

### Beat Schedule (if configured)

Digest generation should be scheduled via Celery Beat. See `apps/worker/main.py`
for the beat schedule configuration.

### Task chaining

After `ingestion.extract_job` completes successfully, it calls
`PipelineService.run_extract_score_notify` inline to chain score + notify
in the same worker process. This avoids additional queue hops for the
common path.

---

## Database Migration Instructions

### Run all migrations

```bash
cd /path/to/jobradar
alembic upgrade head
```

### Run a specific migration

```bash
alembic upgrade 0006
```

### Rollback one step

```bash
alembic downgrade -1
```

### Check current revision

```bash
alembic current
```

### Migration history

| Revision | File                             | Changes                                |
|----------|----------------------------------|----------------------------------------|
| 0001     | 0001_initial_schema.py           | Core tables: jobs, companies, resumes  |
| 0002     | 0002_phase2_input_layer.py       | job_raw_contents, user_preferences     |
| 0003     | 0003_phase3_extraction.py        | job_extractions with Phase 3 fields    |
| 0004     | 0004_phase4_scoring.py           | job_scores with classification fields  |
| 0005     | 0005_phase5_notifications.py     | notifications, digests, feedback_events |
| 0006     | 0006_phase6_hardening.py         | jobs.pipeline_status, jobs.score_stale |

---

## How to Run Locally (Docker Compose)

### Prerequisites

- Docker Desktop
- `.env` file (copy from `.env.example`)

### Start services

```bash
docker-compose up -d
```

Services started:
- `api` — FastAPI on port 8000
- `worker` — Celery worker
- `beat` — Celery beat scheduler
- `postgres` — PostgreSQL on port 5432
- `redis` — Redis on port 6379

### Run migrations (first time)

```bash
docker-compose exec api alembic upgrade head
```

### Access the API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

### View worker logs

```bash
docker-compose logs -f worker
```

---

## Configuration Environment Variables

| Variable                  | Default      | Description                                    |
|---------------------------|--------------|------------------------------------------------|
| `DATABASE_URL`            | required     | PostgreSQL DSN                                 |
| `REDIS_URL`               | required     | Redis DSN for Celery broker/backend            |
| `APP_VERSION`             | `0.1.0`      | Reported in /health and API title              |
| `SLACK_WEBHOOK_URL`       | unset        | Slack webhook (notifications placeholder)      |
| `EMAIL_SMTP_HOST`         | unset        | SMTP host (email notifications placeholder)    |
| `LOG_LEVEL`               | `INFO`       | Structlog level                                |
| `CELERY_CONCURRENCY`      | `2`          | Worker concurrency                             |

---

## Known Limitations and TODOs

### High Priority

1. **Slack / Email channels are placeholders.** `NotificationService._dispatch_slack`
   and `_dispatch_email` log but do not send. Requires webhook URL / SMTP config.

2. **No LLM integration yet.** `summary` and `prompt_version` in `ExtractionResult`
   are `None` until a Phase 4 LLM extractor is wired in. `extraction_method`
   will be `rule_based` for all jobs until then.

3. **score_stale column not auto-updated.** The `jobs.score_stale` column
   (migration 0006) is not automatically set by the pipeline. The in-memory
   `PipelineStatus.score_stale` is computed correctly, but the DB column
   is not kept in sync. Future: add a trigger or service-layer hook.

4. **pipeline_status not advanced beyond `extracted`** by current services.
   The `ScoringService` and `NotificationService` do not update `pipeline_status`
   to `scored` / `notified`. This is a minor inconsistency — the field exists
   in the DB but is only advanced during Celery task execution.

### Medium Priority

5. **No authentication / multi-user support.** All operations are for
   `user_id = "default"`. JWT auth + per-user data scoping needed for
   multi-user production deployment.

6. **Personalization hooks are no-ops.** `PersonalizationHooks.get_score_calibration`
   always returns 0.0 boosts. The scaffolding is in place but ML models
   have not been trained.

7. **Digest generation is best-effort.** `DigestService` queries all scored
   jobs within a time window. No idempotency key — running twice generates
   two digest records.

8. **Resume routing is simplified.** `ResumeRouter` scores each resume variant
   independently. No cross-variant comparison optimization.

### Low Priority

9. **`/aggregate/feedback/summary` conversion rates** assume sequential funnel.
   Parallel paths (e.g., applying to same company twice) are not deduplicated.

10. **`ExtractionService` always re-runs pipeline** on `extract_job(force=True)`.
    No partial-extraction resumption (e.g., re-run only the LLM step).

11. **No rate limiting on API endpoints.** All endpoints are open. Add
    `slowapi` or similar before production exposure.

---

## Running Tests

```bash
# Unit tests
pytest tests/unit/

# Integration tests (requires running DB)
pytest tests/integration/

# All tests
pytest
```
