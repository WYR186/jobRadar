# JobRadar Frontend Notification + Feedback Integration Notes

## Scope of this phase
Frontend is now decision-centric and action-centric:
- decision visibility: class label, score, sponsor status, best resume, reasons, red flags
- action loop: feedback actions on Job Detail
- notification surfaces: dashboard overview + notification center + digest preview/history

No backend contracts were modified in this phase.

## Adapter-first structure

### API fetch layer
- `apps/web/lib/api/client.ts`
  - real-first loading
  - endpoint probing for score/decision, notifications/digests, feedback read/write
  - graceful fallback to mocks when endpoints are unavailable

### Adapter layer
- `apps/web/lib/adapters/jobs.ts`
  - merges job + intelligence + extraction + score/decision + notification context + feedback context
- `apps/web/lib/adapters/notifications.ts`
  - maps notification + digest payloads into `NotificationCenterVM`
- `apps/web/lib/adapters/feedback.ts`
  - normalizes feedback events from different payload shapes into `FeedbackHistoryItemVM`

### View model layer
- `apps/web/lib/types/view-models.ts`
  - UI only consumes view models
  - backend payload fields are not used directly inside page components

## Page integration status

### `/` Dashboard Overview
Status: integrated (real + fallback)
- loads jobs decision list + notification center
- highlights:
  - new qualified jobs
  - stretch candidates
  - latest digest section
  - recent alerts section
  - quick feedback links to detail anchors

### `/jobs`
Status: integrated (real + fallback)
- renders decision list with:
  - class label
  - overall score
  - best resume
  - sponsor status
  - top reasons
  - red flags
- includes digest/alerts context panel
- includes filter + sorting behavior

### `/jobs/[id]`
Status: integrated (real + fallback)
- decision detail includes:
  - class hero
  - sponsor status + evidence
  - score breakdown
  - best resume rationale + alternatives
  - top reasons / weak areas / missing areas
  - red flags
  - extraction + decision metadata
  - notification readiness context
  - feedback actions panel

### `/notifications`
Status: integrated (real + fallback)
- shows:
  - current mode
  - latest digest preview
  - recent alerts
  - digest history
- each digest/alert item shows decision context when fields are available:
  - class label
  - sponsor status
  - best resume
  - reason summary / top reasons

### `/preferences`
Status: integrated (real + fallback)
- reads preferences via `GET /preferences`
- updates via `PATCH /preferences`
- keeps form extensible for notification/scoring thresholds

### `/resumes`
Status: integrated (real + fallback)
- reads resume list via `GET /resumes`
- upload remains placeholder UI in this phase

## Endpoints currently used

### Core decision pages
- `GET /jobs`
- `GET /jobs/{id}`
- `GET /jobs/{id}/intelligence`
- `GET /jobs/{id}/extraction`
- optional score/decision probing:
  - `GET /jobs/{id}/score`
  - `GET /scores/{id}` (forward compatibility)
  - `GET /jobs/{id}/decision`

### Notifications / digest
- `GET /notifications`
- optional digest probing:
  - `GET /notifications/digests/latest`
  - `GET /notifications/digest/latest` (forward compatibility)
  - `GET /notifications/digests`
  - `GET /notifications/digest` (forward compatibility)

### Feedback
- read:
  - `GET /feedback?job_id={jobId}`
- write probing:
  - `POST /feedback/{jobId}/feedback`
  - `POST /feedback`
  - `POST /feedback/events`
  - `POST /jobs/{jobId}/feedback` (forward compatibility)

### Preferences / resumes
- `GET /preferences`
- `PATCH /preferences`
- `GET /resumes`

## Fallback and placeholder behavior

### Real endpoint unavailable
- frontend falls back to mock data when `NEXT_PUBLIC_ALLOW_MOCK_FALLBACK !== "false"`
- source state is shown through `DataStatusBanner`

### Partial fields unavailable
- UI displays explicit placeholders for:
  - class label / score / best resume
  - sponsor evidence
  - score breakdown
  - notification readiness history

### Empty-but-real states
- notification center supports empty digest/alert rendering without forcing mock data

## Placeholder fields that still depend on backend maturity

- `notification alert payload -> sponsorship status / key reasons / recommended resume`
  - list route may return only partial fields; UI degrades to unknown/derived values
- `decision route scores` in consistent shape
  - resume alternative scoring UI may show partial route summary
- `feedback event metadata`
  - currently minimal display (action, time, note, source)

## Suggested fields (if you want richer UI with less fallback)

- Suggested field: `notifications.items.location`
- Why needed for UI: show location in alert list without extra enrichment.
- Impacted page: `/notifications`, `/`
- Can proceed without it? yes

- Suggested field: `notifications.items.sponsorship_status`
- Why needed for UI: avoid unknown sponsor fallback in recent alerts.
- Impacted page: `/notifications`, `/`, `/jobs`
- Can proceed without it? yes

- Suggested field: `notifications.items.recommended_resume`
- Why needed for UI: direct best-resume display in alert stream.
- Impacted page: `/notifications`, `/`
- Can proceed without it? yes

- Suggested field: `notifications.items.key_reasons[]`
- Why needed for UI: decision rationale in alert preview without inference.
- Impacted page: `/notifications`, `/`
- Can proceed without it? yes

## Recommended next step for final polish

1. Add lightweight optimistic state for feedback buttons (keep current API flow).
2. Add notification funnel mini-metrics (`sent/skipped/failed`) if backend exposes them.
3. Add compact dashboard cards for apply funnel by feedback status (applied/interview/offer).
4. Stabilize one canonical score+decision response shape to remove endpoint probing.
