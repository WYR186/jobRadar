# JobRadar — Ownership Rules

This document defines which directories are owned by which agent/developer,
and what the rules are for modifying shared contracts.

## Directory Ownership

### Primary Builder (Agent A — Claude Code) — FULL OWNERSHIP

```
apps/api/
apps/worker/
core/domain/
core/schemas/        <- FROZEN. Changes require explicit announcement.
core/services/
infra/
alembic/
scripts/
docs/architecture/
```

### Future Delegatable Directories

These directories can be handed to a secondary agent (Codex-1/2/3)
without touching shared core:

```
apps/api/routers/jobs.py         -> business logic expansion
apps/api/routers/resumes.py      -> resume processing expansion
apps/worker/tasks/ingestion.py   -> scraper / fetcher implementations
apps/worker/tasks/scoring.py     -> scoring algorithm details
```

### Off-Limits for Secondary Agents (without Primary Builder approval)

```
core/schemas/        <- Shared contracts. Never modify without Primary Builder.
infra/db/models/     <- DB schema. Requires Alembic migration if changed.
alembic/             <- Migrations. Only Primary Builder.
```

## Shared Contract Change Protocol

If you believe a shared schema needs to change:

1. **Announce the change** in a PR description or comment
2. **Describe the impact**: which modules depend on this field
3. **Bump schema_version** in the affected schema
4. **Write a migration** if it's a DB schema change
5. **Update both the Pydantic model AND the DB model** simultaneously

Do NOT:
- Silently add/remove fields to `core/schemas/`
- Change field names without bumping version
- Modify `alembic/versions/` directly (use `alembic revision` command)

## Adding New Features

1. New API routes -> add to `apps/api/routers/`
2. New DB table -> add SQLAlchemy model in `infra/db/models/`, add Pydantic schema in `core/schemas/`, write Alembic migration
3. New worker task -> add to `apps/worker/tasks/`
4. New business logic -> add service in `core/services/`
