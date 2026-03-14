# JobRadar — Architecture Overview

## What is JobRadar?

JobRadar is an **AI-powered job intelligence platform for international students**, designed as a personal tool for a UIUC ECE/CS F1-OPT student targeting US Intern/New Grad tech roles.

It is **not** a job board aggregator, resume optimizer, or auto-apply bot. It is a decision-support system.

## Core Value Propositions

| Problem | JobRadar Solution |
|---|---|
| Reading 50 JDs per day | AI extraction + TL;DR |
| Sponsorship uncertainty | Visa-aware filtering + sponsor scoring |
| Which resume to send? | Resume routing based on JD signals |
| Worth applying? | Composite score with explainability |
| Missing high-signal jobs | Smart notification with score threshold |

## Architecture Style

**Modular Monolith** (Phase 1). No microservices split until there is a demonstrated need.

```
┌─────────────────────────────────────────────────────┐
│                  JobRadar Monorepo                   │
│                                                     │
│  ┌─────────┐  ┌──────────┐  ┌────────────────────┐ │
│  │   API   │  │  Worker  │  │  Shared Core       │ │
│  │FastAPI  │  │  Celery  │  │  domain/           │ │
│  │         │  │          │  │  schemas/          │ │
│  └────┬────┘  └────┬─────┘  │  services/         │ │
│       │             │        └────────────────────┘ │
│       └──────┬──────┘                               │
│              ▼                                      │
│  ┌───────────────────────┐                          │
│  │    PostgreSQL DB       │                          │
│  └───────────────────────┘                          │
│  ┌───────────────────────┐                          │
│  │    Redis (queue)       │                          │
│  └───────────────────────┘                          │
└─────────────────────────────────────────────────────┘
```

## Component Roles

### `apps/api/` — FastAPI REST API
- Accepts job imports (URL or text paste)
- Exposes job listing/detail with filtering
- Manages resume uploads
- Manages user preferences

### `apps/worker/` — Celery background worker
- Fetches raw job content from URLs
- Runs extraction pipeline (rule-based → LLM)
- Runs scoring pipeline
- Sends notifications

### `core/` — Shared business logic
- `core/schemas/` — Frozen Pydantic contracts (CanonicalJob, ScoreResult, etc.)
- `core/domain/` — Domain model re-exports
- `core/services/` — Business logic services

### `infra/` — Infrastructure layer
- `infra/db/` — SQLAlchemy models + session
- `infra/config.py` — Settings (env-based)
- `infra/logging_config.py` — Structured logging

### `alembic/` — Database migrations

## Data Flow

```
User pastes URL / text
        │
        ▼
  POST /jobs/import
        │
        ▼
  Job record created (status: queued)
        │
        ▼
  Worker: fetch_job_url → extract_job → score_job
        │
        ▼
  Job updated with extraction + score
        │
        ▼
  Notification (if score ≥ threshold)
```

## Technology Stack

| Layer | Technology |
|---|---|
| API | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 |
| Schema validation | Pydantic v2 |
| Database | PostgreSQL 16 |
| Migrations | Alembic |
| Task queue | Celery + Redis |
| Logging | structlog |
| Containers | Docker Compose |

## Phase Roadmap

| Phase | Focus | Status |
|---|---|---|
| 0 | Architecture freeze, shared contracts | Done |
| 1 | Foundation setup, minimal runnable system | Done |
| 2 | Ingestion pipeline (rule-based extraction) | Next |
| 3 | Scoring engine v1 | Planned |
| 4 | LLM-enhanced extraction | Planned |
| 5 | Notification channels | Planned |
| 6 | Dashboard UI | Planned |

## Phase 9 Readiness Addenda

- `docs/architecture/multi_user_readiness.md`
- `docs/architecture/export_and_archive_foundation.md`
- `docs/architecture/provider_and_channel_boundaries.md`
- `docs/architecture/operational_config_boundaries.md`
