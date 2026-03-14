# Integration Checklist

Updated: 2026-03-13

## Backend Ready Checks
- [ ] `GET /health` returns `status=ok` and expected service/version fields.
- [ ] Migrations applied successfully (`alembic upgrade head`).
- [ ] `POST /jobs/import/url` accepts request and returns `job_id` + status.
- [ ] `POST /jobs/import/text` works with seed payloads under `examples/seed/jobs/`.
- [ ] `GET /jobs` and `GET /jobs/{job_id}` response shape matches current docs.
- [ ] `POST /resumes/upload` supports `text/plain`, `pdf`, `docx` and dedup behavior.
- [ ] `GET/PATCH /preferences` operate correctly with partial updates.

## Frontend Integration Checks
- [ ] Frontend can read jobs list and job detail without response-shape mismatch.
- [ ] Frontend handles `has_extraction=false` gracefully.
- [ ] Frontend resume list supports `uploaded` and `duplicate` upload outcomes.
- [ ] Frontend preferences form maps all current fields in `PATCH /preferences`.
- [ ] Frontend does not assume extraction/score REST endpoints exist yet.

## Extraction Readiness Checks
- [ ] Worker task `ingestion.extract_job` is callable.
- [ ] Extraction trigger contract (REST or queue API) is documented by mainline.
- [ ] Extraction read endpoint contract exists and includes status + payload shape.
- [ ] `has_extraction` semantics are defined for in-progress vs completed states.

## Scoring Readiness Checks
- [ ] Worker task `scoring.score_job` is callable.
- [ ] Score trigger contract is documented by mainline.
- [ ] Score retrieval contract is documented (`job-level` and/or `resume-level`).
- [ ] `worth_applying` and score breakdown fields are stabilized.

## Notification Readiness Placeholder
- [ ] Notification trigger condition agreed (threshold + cadence).
- [ ] Notification delivery channels contract stabilized (`console/slack/email`).
- [ ] Notification event/status endpoint exists or is explicitly deferred.

## Demo Readiness Checks
- [ ] `scripts/smoke/full_smoke.sh` passes locally.
- [ ] Seed payload files are up-to-date with current API contracts.
- [ ] Demo script shows one URL import and one text import path.
- [ ] Demo includes resume upload and preferences patch.
- [ ] Demo notes include explicit placeholder statement for extraction/scoring APIs.
