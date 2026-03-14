# Final Mainline Pipeline Flow

## Overview

JobRadar processes job postings through a 5-stage linear pipeline. Each stage
enriches the job record in the database. Stages can be triggered individually
via API or run end-to-end via `PipelineService.run_full_pipeline`.

```
import → content_fetch → extraction → scoring → notification
```

The `pipeline_status` column on the `jobs` table reflects the furthest stage
reached. `score_stale` is set to `true` when extraction has been re-run after
a score already exists.

---

## Stage 1 — Import

**Trigger:** `POST /jobs/import/url` or `POST /jobs/import/text`

**Service:** `IngestionService`

**Data models touched:**
- `jobs` — created with `pipeline_status = 'imported'`
- `job_raw_contents` — created with raw text (text import only)
- `companies` — upserted by company name

**State after:** `jobs.pipeline_status = 'imported'`

**Error handling:** Duplicate jobs are detected by `dedup_key` (content hash).
A duplicate returns `status=duplicate` and `duplicate_of=<job_id>`.

---

## Stage 2 — Content Fetch

**Trigger:** Celery task `ingestion.fetch_job_url` (enqueued by `IngestionService` for URL imports)

**Service:** `ManualUrlAdapter` → `JobRawContent`

**Data models touched:**
- `job_raw_contents` — `raw_text` populated from fetched HTML
- `jobs` — `title` updated if placeholder; `pipeline_status = 'content_fetched'`

**State after:** `jobs.pipeline_status = 'content_fetched'`

**Error handling:** Fetch failures return `status=error` and leave
`pipeline_status` at `'imported'`. The task does not retry automatically;
re-trigger manually.

---

## Stage 3 — Extraction

**Trigger:**
- `POST /jobs/{job_id}/extract` (API)
- Celery task `ingestion.extract_job` (auto-chained after fetch)
- `PipelineService.run_full_pipeline`

**Service:** `ExtractionService` → `ExtractionPipeline`

**Data models touched:**
- `job_extractions` — created/replaced with full `ExtractionResult` (schema v2.0)
- `jobs` — `sponsorship_status`, `tech_stack`, `domains`, `level`, `job_type` updated
- `jobs.pipeline_status = 'extracted'`

**Key extracted fields:**
- `sponsorship_status` (confirmed | denied | unknown | unlikely | likely)
- `sponsorship_confidence` (0.0–1.0)
- `tech_stack`, `required_skills`, `preferred_skills`
- `red_flags`, `realism_notes`, `work_auth_signals`, `evidence_spans`
- `job_family`, `level`, `job_type`

**State after:** `jobs.pipeline_status = 'extracted'`

**Error handling:** If no `raw_text` exists, the pipeline still runs and
produces a minimal result. The extraction is always persisted.

**Score staleness:** If a score already exists when re-extraction runs,
`jobs.score_stale` is set to `true` and `score_stale` appears in
`PipelineStatus`.

---

## Stage 4 — Scoring

**Trigger:**
- `POST /jobs/{job_id}/score` (API)
- `PipelineService.run_full_pipeline`

**Service:** `ScoringService`

**Data models touched:**
- `job_scores` — created/replaced with full scoring result
- Previous score for same job is deleted before inserting new one

**Key output fields:**
- `classification_label` (Qualified | Stretch | Low Chance | Blocked)
- `total_score` (0.0–1.0, weighted composite)
- `eligibility_score`, `tech_fit_score`, `project_relevance_score`, `risk_penalty`
- `explanation_json` — human-readable reasons, missing skills, red flags
- `recommended_resume_variant`
- `worth_applying` (bool)

**Score dimensions:**

| Dimension          | Weight | Description                           |
|--------------------|--------|---------------------------------------|
| Eligibility        | High   | Sponsor fit + level fit + experience  |
| Tech Fit           | Medium | Skill coverage + domain alignment     |
| Project Relevance  | Medium | Resume variant vs job family          |
| Risk Penalty       | -      | Reduces overall score for red flags   |

**Scoring formula:**
```
overall = (eligibility * 0.45 + tech_fit * 0.35 + project_rel * 0.20) * (1 - risk_penalty)
```

**State after:** Score record created. `jobs.pipeline_status` remains
`'extracted'`; pipeline service advances it to `'scored'` (future migration).

---

## Stage 5 — Notification

**Trigger:**
- `POST /notifications/{job_id}/notify` (API)
- `PipelineService.run_full_pipeline`

**Service:** `NotificationService` → `NotificationRouter`

**Data models touched:**
- `notifications` — created with `state = 'sent'` or `state = 'skipped'`

**Routing logic:**
- `Qualified` → realtime notification on all configured channels
- `Stretch` → realtime notification if score >= `stretch_notify_min` threshold
- `Low Chance` / `Blocked` → skipped (no notification)

**Dedup:** A notification is skipped if a `SENT` notification with the same
`dedup_key` (`job_id:mode`) already exists within the last 24 hours.

**Channels:**
- `console` — always available, logs to stdout/structured log
- `slack` — placeholder until `SLACK_WEBHOOK_URL` is configured
- `email` — placeholder until `EMAIL_SMTP_HOST` is configured

**State after:** `notifications` record created.

---

## Feedback Loop

**Trigger:** `POST /feedback/{job_id}/feedback`

**Service:** `FeedbackService`

**Data models touched:**
- `feedback_events` — records application funnel stage

**Funnel stages (ordered):**
```
applied → oa_received → phone_screen → interview → final_round → offer
                                     ↘ rejected (terminal)
                                     ↘ withdrawn (terminal)
```

**Stage transition rules:** See `state_consistency_rules.md`.

**Score snapshot:** Each feedback event snapshots the current `total_score`
and `classification_label` for future calibration.

---

## Pipeline Orchestrator

`PipelineService` in `core/services/pipeline_service.py` wraps all stages
into a single call:

```python
result = PipelineService().run_full_pipeline(db, job_id)
# result.stages_run: ["extract", "score", "notify"]
# result.errors: {}  # or {"score": "..."} if a stage failed
# result.final_classification: "Qualified"
# result.score_stale: False
```

Each stage catches all exceptions internally. A failure in one stage does
NOT prevent subsequent stages from running (subject to pre-condition checks).

### PipelineStatus

`get_pipeline_status(db, job_id)` returns a snapshot without running anything:

```json
{
  "job_id": "...",
  "has_content": true,
  "has_extraction": true,
  "has_score": true,
  "has_notification": false,
  "pipeline_complete": false,
  "score_stale": false,
  "extraction_version": "0.3",
  "score_version": "0.4"
}
```

---

## Error Handling Summary

| Stage           | On Error                                    |
|-----------------|---------------------------------------------|
| Import          | 409 duplicate or 422 validation error       |
| Content Fetch   | Task returns `status=error`; job stays at `imported` |
| Extraction      | Stage error collected; pipeline continues   |
| Scoring         | Stage error collected; notify skipped       |
| Notification    | Stage error collected; pipeline result returned |
| Feedback        | 422 if invalid event_type or illegal transition |
