# Multi-user Readiness (Phase 9, Lightweight)

Last updated: 2026-03-13

## Positioning

JobRadar is still **personal-first**.  
This phase adds **readiness layers** only, so future multi-user/commercial work has stable boundaries without forcing a SaaS rewrite now.

## Explicit Non-goals (v8/v9 continuity)

- No login/auth provider integration
- No org/team/billing/seat management
- No tenant-level RBAC
- No cross-tenant data warehouse model
- No frontend multi-tenant UI workflow

## What Was Added Now

### 1) Lightweight user scope boundary

- Added `core/services/user_scope.py`:
  - optional `X-JobRadar-User-Id` resolution
  - safe normalization/fallback to configured default user
  - no auth claims, scope only
- Added API dependency `get_user_scope()` in `apps/api/dependencies.py`.

### 2) Ownership columns for core read/write paths

Migration: `alembic/versions/0007_phase9_readiness_foundation.py` (**migration required: yes**)

- `jobs.owner_user_id` (new)
- `job_scores.user_id` (new)
- `notifications.user_id` (new)
- `digests.user_id` (new)

Already present before this phase:

- `resumes.user_id`
- `user_preferences.user_id`
- `feedback_events.user_id`

### 3) Scoped service/read-model behavior

- Jobs import/list/detail/pipeline: scoped by owner
- Scores/extractions/aggregate reads: scoped by owner/user
- Preferences/resumes/feedback/notifications/digest: scoped by `user_id`
- Dedup checks are now owner-aware to avoid cross-user collision leakage

## Ownership Matrix (Current)

| Area | Current scope field | Status |
|---|---|---|
| jobs | `owner_user_id` | added in Phase 9 |
| job_extractions | inherits from `jobs` by `job_id` | readiness-by-join |
| job_scores | `user_id` | added in Phase 9 |
| notifications | `user_id` | added in Phase 9 |
| digests | `user_id` | added in Phase 9 |
| resumes | `user_id` | existed |
| user_preferences | `user_id` | existed |
| feedback_events | `user_id` | existed |

## Shared Contract Impact

- Shared schema drift: **no new mandatory shared-core object changes**
- DB model changes: **yes** (ownership columns above)
- Migration needed: **yes** (`0007`)
- Impacted modules:
  - `apps/api/routers/*` scoped query paths
  - `core/services/*` scoring/notification/digest/aggregate/feedback/dedup paths
  - `infra/db/models/*` ownership columns

## Future Hooks (Not Implemented Yet)

- AuthN/AuthZ integration (map identity -> `user_id`)
- Tenant/org model above user scope
- Shared-job catalog + per-user job views
- Multi-user admin/reporting surfaces
