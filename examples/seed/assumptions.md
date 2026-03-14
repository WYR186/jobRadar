# Demo/Seed Assumptions (Codex-3)

Updated: 2026-03-13 (America/Chicago)

## Scope Basis
- Payload fields are mapped from current FastAPI request models in:
  - `apps/api/routers/jobs.py`
  - `apps/api/routers/resumes.py`
  - `apps/api/routers/preferences.py`
- No shared-core schema files were edited.

## Stability Notes
- `POST /jobs/import/url`, `POST /jobs/import/text`, `GET /jobs`, `GET /jobs/{job_id}` are live.
- `POST /resumes/upload`, `GET /resumes`, `GET /resumes/{resume_id}`, `PATCH /resumes/{resume_id}/deactivate` are live.
- `GET/PATCH /preferences` and `POST /preferences/reset` are live.

## Placeholder Areas
- Extraction and scoring are currently worker-task placeholders (`ingestion.extract_job`, `scoring.score_job`) and do not have stable REST endpoints yet.
- `examples/seed/workflows/*.yaml` include explicit placeholder notes for "get extraction" and "get score" retrieval APIs.

## Resume Metadata Samples
- Resume metadata JSON samples are shaped as API response examples for list/detail outputs.
- `resume_id`, timestamps, and hashes are runtime-generated and shown with demo values.
