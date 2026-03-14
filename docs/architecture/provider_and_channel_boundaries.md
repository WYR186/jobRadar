# Provider and Channel Boundaries (Lightweight)

Last updated: 2026-03-13

## Why This Exists

We need clean seams for future providers/channels, without introducing a heavy provider marketplace framework now.

## Notification Channel Boundary

### Added abstraction

- `core/services/notification_channels.py`
  - `ConsoleDispatcher`
  - `SlackDispatcher` (placeholder send)
  - `EmailDispatcher` (placeholder send)
  - `build_notification_dispatchers(settings)` registry

### Routing and gating

- Routing logic remains in `core/services/notification_router.py`
- Channel eligibility now combines:
  - user preference channels
  - environment-enabled channel list (`enabled_notification_channels`)
  - console fallback safety

### Service orchestration

- `core/services/notification_service.py` now dispatches via registry, not hardcoded `if/else` per provider method.
- Result: future channel additions become local changes (new dispatcher + config allow-list).

## Export Target Boundary

### Added abstraction

- `core/services/export_service.py`
  - target loader registry (`decisions/digest/feedback/portfolio_snapshot`)
  - renderer abstraction (`json/csv/markdown`)

This separates:
- data assembly (target loaders)
- output format rendering (renderers)

## Ingestion Source Boundary (Existing + readiness note)

- Existing source adapter interface remains in `core/adapters/base.py` (`SourceAdapter`, registry pattern).
- Current implementation stays lightweight (`ManualUrlAdapter`) and remains compatible with future source-specific adapters.

## Non-goals

- No generic plugin marketplace
- No dynamic provider installation/runtime loading
- No per-provider credential vault orchestration

## Future Candidate Extensions

- Channel capability health checks
- Retry policy abstraction per channel
- Export destination adapters (local/fs/cloud) behind same service contract
