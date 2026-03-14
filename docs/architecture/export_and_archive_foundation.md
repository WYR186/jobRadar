# Export and Archive Foundation (Phase 9)

Last updated: 2026-03-13

## Positioning

System remains **personal-first**.  
This layer is for practical exportability: review, archive, demo snapshot, and future migration handoff.

## Implemented Foundation

### Core service

- Added `core/services/export_service.py`
- Export targets (minimal high-value set):
  - `decisions`
  - `digest`
  - `feedback`
  - `portfolio_snapshot`
- Export formats:
  - `json`
  - `csv`
  - `markdown`

### API surface

- Added `apps/api/routers/exports.py`
- Routes:
  - `GET /exports/targets`
  - `GET /exports/{target}?format=json|csv|markdown`
- Optional persistence:
  - `persist=true` writes artifact to configured archive directory

### CLI helper

- Added `scripts/export_archive.py`
- Purpose: produce archive-ready artifact files without adding file-management infrastructure.

## Target Intent

| Target | Primary use |
|---|---|
| decisions | job-level apply/skip decision review and migration |
| digest | digest history handoff / reporting snapshot |
| feedback | feedback timeline export for loop analysis |
| portfolio_snapshot | concise showcase/report summary export |

## Archive-readiness Principles Used

- Deterministic fields over UI-only formatting
- Plain text formats (JSON/CSV/Markdown) for portability
- User-scoped exports by default
- Optional direct write-to-disk for handoff packaging

## Non-goals

- No object storage integration (S3/GCS/etc.)
- No versioned export catalog service
- No async large-batch export orchestration
- No retention/compliance policy engine

## Future Upgrade Path

- Add signed export metadata manifest
- Add diff-friendly snapshot mode
- Add encrypted at-rest export bundle mode
