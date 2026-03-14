# JobRadar — Notification Pipeline (Phase 5)

## Overview

The notification pipeline converts scored jobs into actionable push notifications and daily digests.

```
Job scored
    |
    v
+-------------------------+
|  Notification Router    |  Decide: realtime / digest / dashboard-only
+-------------------------+
    |
    v
+-------------------------+
|  Dedup Check            |  Already notified in last 24h?
+-------------------------+
    |
    v
+-------------------------+
|  Channel Dispatch       |  Console (live) | Slack (placeholder) | Email (placeholder)
+-------------------------+
    |
    v
+-------------------------+
|  Persistence            |  Save notification record with state + payload snapshot
+-------------------------+
```

## Notification Routing Logic

| Classification | Score | Result |
|---|---|---|
| BLOCKED | any | DASHBOARD_ONLY (no push) |
| LOW CHANCE | any | DASHBOARD_ONLY |
| QUALIFIED | >= notify_above_score (default: 0.60) | REALTIME push |
| QUALIFIED | < notify_above_score | DIGEST |
| STRETCH | >= 0.50 | DIGEST |
| STRETCH | < 0.50 | DASHBOARD_ONLY |

Default `notify_above_score` = 0.60 (configurable in preferences).

## Channel Support

| Channel | Status | Notes |
|---|---|---|
| `console` | Live | Always available — logs to stdout/structlog |
| `slack` | Placeholder | Set `SLACK_WEBHOOK_URL` in .env to enable |
| `email` | Placeholder | Set `EMAIL_SMTP_HOST` in .env to enable |

## Digest Generation

Triggered by:
- `POST /notifications/digests/generate` — manual
- Celery Beat: daily at 8am UTC (configurable in `apps/worker/tasks/scheduler.py`)

Digest content:
- Up to 5 Qualified jobs (sorted by score)
- Up to 3 Stretch jobs (score >= 0.50)
- Counts by classification
- Per-job: title, company, score, sponsor verdict, best resume, top reasons

## Dedup Logic

A notification is considered a duplicate if:
- Same `dedup_key` (SHA256 of `job_id + mode`)
- State = `sent`
- Created within last 24 hours

This prevents: repeated realtime pushes on rescore, digest re-entries from rescore.

Override with `force=True` in `NotificationService.notify_job()`.

## Feedback Events

Full hiring funnel tracking:

```
applied -> oa_received -> phone_screen -> interview -> final_round -> offer/rejected
         -> bookmarked
         -> skipped
         -> withdrawn
```

Each event captures:
- `score_snapshot` — the overall score at time of feedback
- `classification_snapshot` — Qualified/Stretch/Low Chance at time of feedback
- `resume_used` — which variant was submitted

This data enables future calibration: "were Qualified jobs more likely to get interviews?"

## Scheduling

Defined in `apps/worker/tasks/scheduler.py`:

| Task | Schedule | Description |
|---|---|---|
| `scan_and_notify` | Every 30 min | Check recently scored jobs for notification candidates |
| `generate_digest` | Daily 8am UTC | Generate and dispatch daily digest |
| `cleanup_old_notifications` | Sunday 2am | Prune records older than 30 days (placeholder) |

Start Celery Beat: `celery -A apps.worker.main beat --loglevel=info`

## Known Limitations (v1)

| Limitation | Fix in Phase |
|---|---|
| Slack/Email are placeholder | Phase 6 — real provider integration |
| No per-job notification preference | Phase 6 |
| Digest triggered manually or by Beat — no real-time streaming | Acceptable for personal tool |
| No push notification (mobile) | Out of scope |

## Personalization Handoff

Future phases can extend feedback data for personalization:
- Use `score_snapshot + outcome (offer/rejected)` to recalibrate scoring weights
- Use `classification + applied rate` to tune QUALIFIED threshold
- Use `resume_used + interview_rate` to improve resume routing
