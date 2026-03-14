# Operational Config Boundaries

Last updated: 2026-03-13

## Positioning

Current runtime remains **personal-first + demo-friendly**.  
This document defines the minimum config boundaries needed for cleaner operations as the project evolves.

## Settings Consolidation

Primary config source: `infra/config.py`

Added boundary fields:

- `operational_mode`: `demo | local-dev | future-hosted`
- `default_user_id`
- `enable_user_scope_header`
- `enable_export_api`
- `export_archive_dir`
- `enabled_notification_channels`
- `enable_notification_console_fallback`

## Operational Modes (Intent)

| Mode | Intended behavior |
|---|---|
| `demo` | deterministic defaults, safe fallbacks, easy rehearsal |
| `local-dev` | flexible developer iteration with local infra |
| `future-hosted` | stricter boundary assumptions, clearer config control points |

Current implementation keeps behavior mostly aligned with `local-dev`/`demo` simplicity and exposes mode as a boundary marker.

## Feature Flag Boundary

Implemented lightweight flags:

- Export API can be disabled (`enable_export_api`)
- Header-based user scope can be disabled (`enable_user_scope_header`)
- Notification channels can be centrally allow-listed (`enabled_notification_channels`)

These are not entitlement controls; they are operational toggles.

## Secrets / Placeholder Alignment

`.env.example` now aligns placeholders and runtime expectations:

- Notification placeholders: `SLACK_WEBHOOK_URL`, `EMAIL_SMTP_HOST`
- Optional model providers: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`
- Mode/scope/export settings documented in env template

## Migration / Runtime Coupling Notes

- Ownership readiness requires DB migration `0007_phase9_readiness_foundation.py`.
- Services and routers now assume scoped columns are present after migration.

## Non-goals

- No production secrets platform integration
- No external config service integration
- No dynamic runtime policy engine
