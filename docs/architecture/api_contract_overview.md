# JobRadar — API Contract Overview

**Base URL:** `http://localhost:8000`
**API Docs (Swagger):** `http://localhost:8000/docs`
**Current Phase:** Phase 2 — Input & Data Layer

---

## Health

| Method | Path | Status |
|---|---|---|
| GET | `/health` | Live |

**Response:**
```json
{"status": "ok", "service": "jobradar-api", "version": "0.1.0"}
```

---

## Jobs

| Method | Path | Status | Notes |
|---|---|---|---|
| POST | `/jobs/import/url` | Live | Dedup by URL. Worker fetches content async. |
| POST | `/jobs/import/text` | Live | Immediate normalization + dedup. |
| GET | `/jobs` | Live | Filterable. |
| GET | `/jobs/{id}` | Live | Full detail + has_raw_text flag. |

### POST /jobs/import/url
```json
{
  "url": "https://boards.greenhouse.io/acme/jobs/12345",
  "source": "greenhouse"
}
```
**Response:**
```json
{
  "job_id": "uuid",
  "status": "created | duplicate | queued",
  "message": "Job queued for content fetch and extraction",
  "duplicate_of": null
}
```
**Notes:** Worker will fetch URL content async (Phase 3). Dedup checks URL before creating.

### POST /jobs/import/text
```json
{
  "title": "Software Engineer Intern",
  "company": "Acme Corp",
  "raw_text": "Full JD text here...",
  "source": "manual",
  "source_url": "https://...",
  "apply_url": "https://...",
  "location": "San Francisco, CA",
  "posted_at": "2026-01-15T00:00:00Z"
}
```
**Response:**
```json
{
  "job_id": "uuid",
  "status": "created | duplicate",
  "message": "Job imported and normalized",
  "duplicate_of": null,
  "canonical": { ... }
}
```
**Notes:** Immediately normalizes title/company/location/sponsorship via rule-based engine. `canonical` field shows normalized output.

### GET /jobs
**Query params:**
- `sponsorship_status`: `confirmed | likely | unknown | unlikely | denied`
- `job_type`: `intern | new_grad | full_time | unknown`
- `source`: string
- `remote`: boolean
- `limit`: int (max 200, default 50)
- `offset`: int

**Populated by extraction (Phase 3):** `tech_stack`, `domains`, `level`, sponsorship confidence

### GET /jobs/{id}
Returns full job detail including:
- `has_raw_text` — whether raw content was captured (bool)
- `has_extraction` — whether extraction pipeline has run (bool)
- `ingestion_method` — how the job was imported
- `content_hash` — for content dedup tracking

---

## Resumes

| Method | Path | Status | Notes |
|---|---|---|---|
| POST | `/resumes/upload` | Live | File dedup by content hash. |
| GET | `/resumes` | Live | Active resumes only. |
| GET | `/resumes/{id}` | Live | Detail + has_features flag. |
| PATCH | `/resumes/{id}/deactivate` | Live | Soft delete. |

### POST /resumes/upload
**Form data:**
- `variant`: `swe | ml | data | systems`
- `file`: file upload (txt, pdf, docx — max 5MB)

**Response:**
```json
{
  "resume_id": "uuid",
  "variant": "swe",
  "filename": "resume_swe.pdf",
  "file_size": 102400,
  "mime_type": "application/pdf",
  "status": "uploaded | duplicate"
}
```
**Notes:** `has_features: false` until resume parsing pipeline runs (Phase 3+).

---

## Preferences

| Method | Path | Status | Notes |
|---|---|---|---|
| GET | `/preferences` | Live | Auto-creates default on first call. |
| PATCH | `/preferences` | Live | Partial update — send only changed fields. |
| POST | `/preferences/reset` | Live | Reset to defaults. |

### PATCH /preferences body (all fields optional):
```json
{
  "require_sponsorship": true,
  "visa_status": "F1-OPT",
  "target_job_types": ["intern", "new_grad"],
  "target_domains": ["swe", "ml"],
  "target_locations": ["San Francisco, CA", "Seattle, WA"],
  "remote_ok": true,
  "min_score_threshold": 0.4,
  "notify_above_score": 0.65,
  "blocked_companies": ["Company X"],
  "blocked_keywords": ["clearance required"],
  "notification_channels": ["console", "slack"]
}
```

**Placeholder fields (not yet implemented):**
- `risk_tolerance` — Phase 3
- `role_buckets` — Phase 3

---

## Field Lifecycle (what's populated when)

| Field | Populated at | Phase |
|---|---|---|
| title, company, location | Import time | Phase 2 |
| sponsorship_status (rule-based) | Import time (text) | Phase 2 |
| content_hash | Import time | Phase 2 |
| ingestion_method | Import time | Phase 2 |
| raw_text | Import (text) / Worker (url) | Phase 2/3 |
| tech_stack, domains | Extraction pipeline | Phase 3 |
| level (confirmed) | Extraction pipeline | Phase 3 |
| sponsorship_status (LLM) | Extraction pipeline | Phase 4 |
| score, worth_applying | Scoring pipeline | Phase 3 |
| recommended_resume | Scoring pipeline | Phase 3 |
