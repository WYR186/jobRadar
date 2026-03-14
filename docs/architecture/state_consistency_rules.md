# State Consistency Rules

## Pipeline State Machine

The `pipeline_status` column on the `jobs` table represents the furthest stage
the job has reached. It is a forward-only state machine.

### States

| State             | Meaning                                               |
|-------------------|-------------------------------------------------------|
| `imported`        | Job created in DB; no content fetched yet             |
| `content_fetched` | Raw HTML/text stored in `job_raw_contents`            |
| `extracted`       | `job_extractions` record exists with full analysis    |
| `scored`          | `job_scores` record exists with classification        |
| `notified`        | `notifications` record in state `sent` exists         |

### Transitions

```
imported → content_fetched → extracted → scored → notified
```

All transitions are forward-only. No rollback transitions are defined.

### Transition triggers

| Transition                        | Trigger                                               |
|-----------------------------------|-------------------------------------------------------|
| `imported → content_fetched`      | Celery `ingestion.fetch_job_url` completes            |
| `content_fetched → extracted`     | Celery `ingestion.extract_job` completes              |
| `extracted → scored`              | `ScoringService.score_job` completes                  |
| `scored → notified`               | `NotificationService.notify_job` sends notification   |

### Guard notes

- `PipelineService.run_full_pipeline` transitions through all stages in sequence
- `state_guards.require_extraction` enforces extraction exists before scoring
- `state_guards.require_score` enforces score exists before notification operations

---

## Score Staleness

A score is **stale** when the job's extraction was updated after the score
was computed.

### Staleness condition

```
score_stale = True  iff  job_extraction.extracted_at > job_score.scored_at
```

### How staleness is detected

`PipelineService._is_score_stale(db, job_id)` and
`state_guards.check_score_stale(db, job_id)` both implement this check.

`PipelineStatus.score_stale` exposes this flag in the API response.

### What staleness means

- The existing score is based on an outdated extraction
- Score dimensions (tech fit, eligibility) may not reflect the latest JD analysis
- Callers should trigger `POST /jobs/{job_id}/rescore` or
  `POST /jobs/{job_id}/pipeline` to refresh the score

### jobs.score_stale column

Added in migration `0006`. This column is a denormalized cache of the staleness
flag on the `jobs` row itself, for efficient filtering. It is not automatically
updated by the pipeline — future work should keep it in sync.

---

## Notification Dedup Rules

Notifications use a `dedup_key` to prevent duplicate sends.

### Dedup key construction

```python
dedup_key = sha256(f"{job_id}:{mode}").hexdigest()[:32]
```

where `mode` is one of `realtime | digest | dashboard_only`.

### Dedup window

A notification is considered a duplicate if a `SENT` notification with the
same `dedup_key` exists within the past **24 hours**.

### Dedup behavior

- If duplicate detected: returns `status=duplicate`, no new record created
- `force=True` parameter bypasses the dedup check (useful for testing)

### Notification states

| State     | Meaning                                           |
|-----------|---------------------------------------------------|
| `sent`    | Dispatched to at least one channel                |
| `skipped` | Score below threshold or classification not qualifying |
| `pending` | Created but not yet dispatched (rare)             |
| `failed`  | Dispatch attempted but all channels failed        |

---

## Feedback Transition Rules

The feedback event system tracks application funnel progression.
Transitions enforce a realistic hiring funnel DAG.

### Legal transitions

```
applied       → oa_received, phone_screen, rejected, withdrawn
oa_received   → phone_screen, rejected, withdrawn
phone_screen  → interview, rejected, withdrawn
interview     → final_round, rejected, withdrawn
final_round   → offer, rejected, withdrawn
```

### Terminal states

The following states have no outgoing transitions:
- `offer`
- `rejected`
- `withdrawn`

Any attempt to transition FROM a terminal state raises HTTP 422.

### Enforcement

`state_guards.validate_feedback_transition(current_stage, new_stage)` raises
`HTTPException(422)` for illegal transitions.

### Implementation location

`core/services/state_guards.py` — `_LEGAL_TRANSITIONS` dict.

### Event types not in the transition graph

Some event types exist outside the pipeline transition graph:
- `skipped` — user chose not to apply (does not set current_stage)
- `bookmarked` — saved for later (does not set current_stage)

These are recorded as feedback events but are not subject to transition
validation.

---

## Score Snapshot Consistency

Every `feedback_event` record captures a `score_snapshot` (float) and
`classification_snapshot` (string) at the time the event is recorded.

These snapshots are immutable after creation and provide a point-in-time
record of the score when the user took action, independent of any subsequent
rescoring. This is the primary data source for future calibration.

### Snapshot source

`FeedbackService.record` queries `job_scores` for the latest record at
event recording time, using:

```python
score_record = db.query(JobScore)
    .filter(JobScore.job_id == event.job_id)
    .order_by(JobScore.scored_at.desc())
    .first()
```

If no score exists, `score_snapshot = None`.
