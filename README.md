# JobRadar

AI-powered job intelligence and decision support for international students targeting US tech roles.

JobRadar is built for the part of job search that is hardest to do manually at scale: reading large numbers of JDs, checking sponsorship fit, deciding whether a role is worth applying to, and picking the best resume variant quickly.

## Why This Project Exists

International students often face three compounding problems:
- Sponsorship uncertainty: many postings are ambiguous or inconsistent.
- High evaluation load: reviewing dozens of roles daily is time-consuming.
- Decision fatigue: even after filtering, it is unclear which jobs deserve effort.

JobRadar addresses this with a decision-support loop: ingest job input, structure signals, score against preferences/resumes, and close the loop with notification and feedback.

## Core Capabilities

| Capability | What it does | Status in this branch (2026-03-13) |
|---|---|---|
| Job import (URL/text) | Ingests and normalizes job input | Live |
| Job list/detail APIs | Returns searchable job records and status flags | Live |
| Resume management | Upload, deduplicate, and list resume variants | Live |
| Preferences management | User-level targeting and threshold config | Live |
| Extraction pipeline | Derives structured JD intelligence | Worker task scaffold, REST pending |
| Scoring + decision output | Produces score, priority, resume recommendation | Worker task scaffold, REST pending |
| Notification/digest | Delivers high-signal job summaries | Contract pending in current API |
| Feedback events | Captures user actions for loop closure | Contract pending in current API |

## End-to-End System Flow

1. Import job from URL or pasted JD text.
2. Normalize and store canonical job record.
3. Run extraction to produce structured signals.
4. Run scoring against user preferences and resume variants.
5. Return decision outputs (score/class label + best resume).
6. Trigger notification/digest for high-signal jobs.
7. Record feedback actions (applied/saved/skipped) to improve future ranking.

Detailed demo walkthrough: [docs/demo/e2e_demo_flow.md](docs/demo/e2e_demo_flow.md)

## Tech Stack

- API: FastAPI + Uvicorn
- Worker: Celery + Redis
- Data layer: PostgreSQL + SQLAlchemy 2.0 + Alembic
- Contracts: Pydantic v2
- Logging: structlog
- Local orchestration: Docker Compose
- Frontend skeleton: Next.js/TypeScript (under `apps/web`)

## Quick Start

### 1) Start dependencies

```bash
docker compose up db redis -d
```

### 2) Run migrations

```bash
docker compose --profile migrate run migrate
# or
alembic upgrade head
```

### 3) Run API and worker

```bash
docker compose up api worker
# or run locally:
# uvicorn apps.api.main:app --reload
# celery -A apps.worker.main.celery_app worker --loglevel=info
```

### 4) Verify health

```bash
curl -sS http://localhost:8000/health
```

### 5) Run smoke checks

```bash
scripts/smoke/full_smoke.sh
scripts/smoke/e2e_demo_smoke.sh
```

## Demo Flow (10-15 min)

Use:
- Scripted entry: `scripts/demo/e2e_walkthrough.sh`
- Final rehearsal entry: `scripts/demo/final_rehearsal.sh`
- Narrative guide: [docs/demo/demo_narrative.md](docs/demo/demo_narrative.md)
- E2E technical flow: [docs/demo/e2e_demo_flow.md](docs/demo/e2e_demo_flow.md)
- Final rehearsal guide: [docs/demo/final_demo_rehearsal_guide.md](docs/demo/final_demo_rehearsal_guide.md)

## Repository Guide

- Product/architecture context: [docs/architecture/architecture_overview.md](docs/architecture/architecture_overview.md)
- Human-friendly architecture summary: [docs/architecture_summaries/human_friendly_overview.md](docs/architecture_summaries/human_friendly_overview.md)
- Integration and examples: [docs/integration/api_example_guide.md](docs/integration/api_example_guide.md)
- Runbooks and triage: [docs/runbooks/local_setup.md](docs/runbooks/local_setup.md), [docs/runbooks/integration_triage_playbook.md](docs/runbooks/integration_triage_playbook.md)
- Release readiness checklists: [docs/release/README.md](docs/release/README.md)
- Final handoff summary: [docs/release/final_handoff_summary.md](docs/release/final_handoff_summary.md)
- Archive snapshot and reading order: [docs/archive/README.md](docs/archive/README.md)
- Maintainer transition pack: [docs/maintainers/README.md](docs/maintainers/README.md)
- Commercialization strategy notes: [docs/roadmap/README.md](docs/roadmap/README.md)
- Portfolio-facing summaries: [docs/portfolio/project_summary.md](docs/portfolio/project_summary.md)
- New reader onboarding: [docs/onboarding/repo_navigation.md](docs/onboarding/repo_navigation.md)

## Current State and Roadmap

### Current branch snapshot
- Reliable for: import, job browsing, resume upload/listing, preferences configuration.
- In stabilization: extraction/scoring/notification/feedback API contracts.
- Demo support assets are complete and placeholder-aware (no false completion claims).

### Roadmap themes
- Extraction quality and stable extraction read APIs
- Score/class output APIs and decision UI integration
- Notification channels and digest workflows
- Feedback-driven ranking loop

## Archive and Continuity

For long-term storage, pause/resume, or maintainer transition:
- Final archive snapshot: [docs/archive/final_state_snapshot.md](docs/archive/final_state_snapshot.md)
- Stable vs experimental map: [docs/archive/what_is_stable_vs_experimental.md](docs/archive/what_is_stable_vs_experimental.md)
- Resume-this-later guide: [docs/maintainers/if_i_resume_this_in_3_months.md](docs/maintainers/if_i_resume_this_in_3_months.md)
- Evolution narrative: [docs/project_state/project_evolution_narrative.md](docs/project_state/project_evolution_narrative.md)

## Project Highlights (Recruiter / Reviewer Lens)

- Domain-specific problem solving: sponsorship-aware filtering for international student workflows.
- Clear separation of concerns: API, async worker, shared contracts, and infra layers.
- Explainable decision path: score breakdown + recommended resume are first-class outputs in design.
- Practical engineering discipline: smoke scripts, triage runbooks, demo checklists, and integration assets.
- Honest delivery model: explicit placeholders where contracts are still stabilizing.
