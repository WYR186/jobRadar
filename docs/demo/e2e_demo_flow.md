# JobRadar E2E Demo Flow (Integration Support)

Updated: 2026-03-13
Owner: Codex-3 (Integration & DevEx Support)

## Purpose
Provide one reusable end-to-end demo path for integration and release-readiness checks.

## Scope Boundary
This flow only uses support assets and current API surface. It does not modify backend/frontend business logic.

## Preconditions
- API is running (`http://localhost:8000` by default)
- DB migrations applied
- Seed assets available under `examples/seed/`

## E2E Flow Overview
1. Import one job
2. View extraction status/result
3. View score/class label
4. View best resume
5. View notification/digest
6. Record one feedback action

## Step-by-Step Walkthrough

### 1) Import One Job (Live)
Use live route:
```bash
curl -sS -X POST http://localhost:8000/jobs/import/text \
  -H "Content-Type: application/json" \
  --data-binary @examples/seed/jobs/import_text_swe_intern.json
```
Expected:
- `job_id` returned
- `status` in `created | duplicate | queued`

Reference snapshot:
- `examples/snapshots/import_text_response.snapshot.json`

### 2) View Extraction (Alternate + Placeholder)
Current branch status:
- No extraction REST read endpoint is exposed.

Available alternate path:
```bash
curl -sS http://localhost:8000/jobs/<job_id>
```
Look at:
- `has_extraction`

Optional trigger path (task exists, implementation placeholder):
```bash
celery -A apps.worker.main.celery_app call ingestion.extract_job --args='["<job_id>"]'
```

Reference placeholder snapshot:
- `examples/snapshots/extraction_result.placeholder.snapshot.json`

### 3) View Score / Class Label (Placeholder)
Current branch status:
- No score REST endpoint is exposed.

Optional trigger path (task exists, implementation placeholder):
```bash
celery -A apps.worker.main.celery_app call scoring.score_job --args='["<job_id>", "default"]'
```

If mainline score persistence is active, verify via DB query:
```bash
docker compose exec db psql -U jobradar -d jobradar \
  -c "SELECT job_id,total_score,worth_applying,recommended_resume_variant,priority FROM job_scores ORDER BY scored_at DESC LIMIT 5;"
```

Reference placeholder snapshot:
- `examples/snapshots/score_result.placeholder.snapshot.json`

### 4) View Best Resume (Live + Placeholder)
Live preparation path:
```bash
curl -sS -X POST http://localhost:8000/resumes/upload \
  -F "variant=swe" \
  -F "file=@examples/seed/files/resume_swe_sample.txt;type=text/plain"

curl -sS http://localhost:8000/resumes
```

Interpretation:
- Current branch can show available resume variants.
- Best resume recommendation depends on score output and is placeholder until score API/table write stabilizes.

### 5) View Notification / Digest (Placeholder)
Current branch status:
- No notification/digest REST endpoint is exposed.

If notification pipeline is active, verify via DB query:
```bash
docker compose exec db psql -U jobradar -d jobradar \
  -c "SELECT job_id,channel,title,company,total_score,recommended_resume,sent_at FROM notifications ORDER BY created_at DESC LIMIT 10;"
```

Reference expected-output template:
- `examples/seed/notifications/digest_expected_example.json`
- `examples/snapshots/notification_digest.placeholder.snapshot.json`

### 6) Record Feedback Action (Placeholder)
Current branch status:
- No feedback write/read REST endpoint is exposed.

Demo payload template:
- `examples/seed/feedback/feedback_action_applied.json`

If feedback write path (UI or backend) is enabled in mainline, verify rows:
```bash
docker compose exec db psql -U jobradar -d jobradar \
  -c "SELECT job_id,user_id,action,resume_used,created_at FROM feedback_events ORDER BY created_at DESC LIMIT 10;"
```

Reference placeholder snapshot:
- `examples/snapshots/feedback_event.placeholder.snapshot.json`

## One-Command Demo Baseline
```bash
BASE_URL=http://localhost:8000 scripts/smoke/e2e_demo_smoke.sh
```

This baseline validates all live endpoints and reports placeholder stages explicitly.

## Honest Placeholder Declaration (As of 2026-03-13)
- Extraction result REST endpoint: not exposed
- Score/class label REST endpoint: not exposed
- Notification/digest REST endpoint: not exposed
- Feedback write/read REST endpoints: not exposed
