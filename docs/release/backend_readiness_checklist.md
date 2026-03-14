# Backend Readiness Checklist

Updated: 2026-03-13

## Service Health
- [ ] `GET /health` returns `status`, `service`, `version`.
- [ ] API logs show successful startup without import-time exceptions.
- [ ] DB connection and Redis connection are valid for local environment.

## Core API Contracts (Current Live)
- [ ] `POST /jobs/import/url` accepts payload and returns `job_id` + `status`.
- [ ] `POST /jobs/import/text` accepts payload and returns normalized response shape.
- [ ] `GET /jobs` supports filters and returns `{total, limit, offset, items}`.
- [ ] `GET /jobs/{job_id}` includes `has_raw_text` and `has_extraction`.
- [ ] `POST /resumes/upload` supports file upload and dedup (`uploaded|duplicate`).
- [ ] `GET /resumes` returns active resumes list.
- [ ] `GET /resumes/{resume_id}` includes `has_raw_text`, `has_features`.
- [ ] `GET/PATCH /preferences` works with partial updates.

## Extraction/Scoring Integration (Pending or Stabilizing)
- [ ] Extraction trigger contract is documented (REST or queue) and callable.
- [ ] Extraction read contract is documented and versioned.
- [ ] Scoring trigger contract is documented and callable.
- [ ] Score read contract includes total score + breakdown + recommended resume.
- [ ] Class label semantics are defined (`worth_applying`, `priority`, or equivalent).

## Feedback/Notification Integration (Pending or Stabilizing)
- [ ] Feedback write contract is documented (action, resume_used, notes).
- [ ] Feedback read/query contract is documented.
- [ ] Notification/digest contract is documented and testable.
