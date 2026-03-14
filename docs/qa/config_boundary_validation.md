# Config Boundary Validation

Last updated: 2026-03-13
Source of truth: `fixtures/export_cases/config_boundary_validation_cases.json`

## QA Boundary Themes

- local-dev vs demo mode assumptions
- feature-flag honesty
- environment-driven value sanity
- export output mode/path assumptions

## Validated Assumptions

1. local-dev mode
- can use filesystem output with workspace-local path
- placeholder flags remain explicit and non-production

2. demo mode
- should prefer deterministic provider/channel settings
- dry-run export mode is acceptable for showcase stability

3. production-readiness honesty
- cannot claim production-ready while placeholder flags remain unresolved

4. output mode consistency
- `export_enabled=true` cannot pair with `export_output_mode=disabled`

## Case Mapping

- `CFG-001`: valid local-dev baseline
- `CFG-002`: valid demo baseline
- `CFG-003`: invalid readiness honesty
- `CFG-004`: invalid output-mode and boundary-note quality

## Operational Caveat

These checks validate boundary clarity for QA and demo safety.
They do not replace backend operational hardening or deployment policy controls.
