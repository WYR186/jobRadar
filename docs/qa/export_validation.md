# Export Validation

Last updated: 2026-03-13
Source of truth: `fixtures/export_cases/export_archive_contract_cases.json`

## Scope

This QA pack validates export/archive payload integrity for readiness-phase outputs.
It does not claim shared-schema ownership or full multi-user implementation.

## Covered Export Types

- job decision export
- digest export
- feedback history export
- summary export
- partial/sparse record export
- placeholder-heavy export

## Validation Focus

- required fields and optional fields declaration
- timestamp ordering and historical window semantics
- entity linkage integrity (owner/job/feedback IDs)
- placeholder honesty (`production_ready` vs readiness-only markers)
- format consistency (`export_format`, output assumptions)

## Current Outcome

- pass for baseline valid fixtures (`EXP-001` to `EXP-006`)
- fail as expected for invalid semantics/honesty cases (`EXP-007`, `EXP-008`)

## Demo-safe Guidance

- Safe to demo: `EXP-001`, `EXP-002`, `EXP-003`, `EXP-004`, `EXP-005`
- Show with explicit caveat: `EXP-006` (placeholder-heavy, readiness-only)
- Avoid as happy-path demo: invalid consistency/honesty cases (`EXP-007`, `EXP-008`)
