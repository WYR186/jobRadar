# What Is Stable vs Experimental

Updated: 2026-03-13

## Stable (High Confidence)

### Runtime/API
- `GET /health`
- `POST /jobs/import/url`
- `POST /jobs/import/text`
- `GET /jobs`
- `GET /jobs/{job_id}`
- `POST /resumes/upload`
- `GET /resumes`
- `GET /resumes/{resume_id}`
- `GET/PATCH /preferences`

### Developer Experience Layer
- Local setup runbook
- Backend smoke runbook
- Final demo day runbook
- E2E smoke and rehearsal helper scripts
- API example collections and seed payloads

### Narrative/Showcase Layer
- README and onboarding map
- Demo narrative and rehearsal guide
- Portfolio summaries and resume bullet drafts

## Experimental / Heuristic-Heavy / Placeholder-Heavy

### Contract-Stabilization Areas
- Extraction read API surface
- Score/class label read API surface
- Notification/digest API surface
- Feedback write/read API surface

### Heuristic-Heavy Areas
- Sponsorship and decision enrichment logic design intent exists, but exposed contract behavior can vary while mainline stabilizes.
- Placeholder snapshots are targets for communication, not guaranteed live outputs.

## Demo Safety Rule
- Demo live what is stable.
- For pending stages, use explicit placeholder language + snapshot evidence.
- Never present pending contracts as production-ready APIs.
