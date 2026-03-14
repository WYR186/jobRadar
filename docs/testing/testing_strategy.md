# JobRadar Testing Strategy (Focused Specialist Scope)

## Purpose

This document defines the bounded test strategy owned by the Focused Specialist role:

- Sponsor/work-authorization rule assets
- JD regression fixtures
- Schema contract validators/tests
- Isolated helper-level checks

Out of scope:

- Main ingestion pipeline implementation
- Main scoring engine behavior
- API route behavior beyond schema contracts
- DB migrations and infra tests

## Directory Structure

```text
tests/
  contracts/
  regression/
  unit/
fixtures/
  sponsor_cases/
  extraction_cases/
  scoring_cases/
  notification_cases/
  export_cases/
docs/testing/
  testing_strategy.md
  fixture_catalog.md
  sponsor_benchmark_guide.md
  extraction_regression_guide.md
  scoring_regression_guide.md
  classification_boundary_guide.md
  resume_routing_validation_guide.md
  notification_regression_guide.md
  digest_validation_guide.md
  feedback_event_validation_guide.md
  dedup_boundary_guide.md
docs/qa/
  final_regression_freeze.md
  boundary_cases_catalog.md
  contract_validation_matrix.md
  known_limitations_and_safe_assumptions.md
  demo_safe_validation_checklist.md
  final_acceptance_matrix.md
  qa_signoff_summary.md
  known_risks_catalog.md
  demo_safe_scenario_pack.md
  final_contract_validation_pass.md
  export_validation.md
  archive_contract_matrix.md
  ownership_readiness_sanity.md
  config_boundary_validation.md
```

## Test Layers

### contracts/

Contract-focused tests against shared schema models through `core/utils/validators/contract_validators.py`.

Coverage goals:

- Required field checks
- Version field checks (`schema_version`, `extractor_version`, `feature_version`, `scoring_version`)
- Enum sanity checks for string fields that are not strongly typed in schema
- Basic compatibility behavior (default schema version injection)

### regression/

Fixture-driven checks for sponsor, extraction, scoring, notification, digest, feedback, classification, and routing assets.

Coverage goals:

- Fixture schema completeness
- Required category coverage for sponsor benchmark scenarios
- Signal type alignment between fixtures and rules registry
- Regex-match sanity for high-signal categories (bounded, non-engine test)
- False-positive guard checks for legal/compliance-only wording

Fixture sets:

- `fixtures/sponsor_cases/jd_regression_cases.json` (legacy regression baseline)
- `fixtures/sponsor_cases/sponsor_benchmark_cases.json` (benchmark-quality suite)
- `fixtures/extraction_cases/extraction_regression_cases.json` (extraction QA suite)
- `fixtures/scoring_cases/scoring_regression_cases.json` (scoring label/routing suite)
- `fixtures/scoring_cases/classification_boundary_cases.json` (label drift boundaries)
- `fixtures/scoring_cases/resume_routing_validation_cases.json` (routing behavior suite)
- `fixtures/notification_cases/notification_regression_cases.json` (notification routing suite)
- `fixtures/notification_cases/digest_regression_cases.json` (digest behavior suite)
- `fixtures/notification_cases/feedback_event_validation_cases.json` (feedback event QA suite)
- `fixtures/notification_cases/dedup_boundary_cases.json` (dedup boundary suite)

### unit/

Integrity checks for isolated helper assets.

Coverage goals:

- Rule registry tier completeness
- Regex pattern compilation
- Per-rule field completeness
- Sponsor validation helper integrity (status/confidence/signal/evidence checks)
- Scoring validation helper integrity (label/score/route/red-flag checks)
- Notification/feedback validation helper integrity (mode/digest/history/feedback/dedup checks)

## Naming Strategy

- Test files: `test_<asset_or_module>.py`
- Fixture IDs:
  - Sponsor fixtures: `SPON-<number>`
  - Extraction fixtures: `EXT-<number>`
  - Scoring fixtures: `SCR-<number>`
  - Notification fixtures: `NOTIF-<number>`
  - Digest fixtures: `DIG-<number>`
  - Feedback fixtures: `FDBK-<number>`
  - Dedup fixtures: `DEDUP-<number>`
- Placeholder fixtures must include `PLACEHOLDER` in `fixture_id`.

## Fixture Naming Convention

- One JSON file per fixture family:
  - `fixtures/sponsor_cases/jd_regression_cases.json`
  - `fixtures/sponsor_cases/sponsor_benchmark_cases.json`
  - `fixtures/extraction_cases/extraction_contract_cases.json`
  - `fixtures/extraction_cases/extraction_regression_cases.json`
  - `fixtures/scoring_cases/scoring_contract_cases.json`
  - `fixtures/scoring_cases/scoring_decision_contract_cases.json`
  - `fixtures/scoring_cases/scoring_regression_cases.json`
  - `fixtures/scoring_cases/classification_boundary_cases.json`
  - `fixtures/scoring_cases/resume_routing_validation_cases.json`
  - `fixtures/scoring_cases/resume_route_payload_contract_cases.json`
  - `fixtures/notification_cases/notification_payload_contract_cases.json`
  - `fixtures/notification_cases/digest_payload_contract_cases.json`
  - `fixtures/notification_cases/notification_history_contract_cases.json`
  - `fixtures/notification_cases/dedup_metadata_contract_cases.json`
  - `fixtures/notification_cases/notification_regression_cases.json`
  - `fixtures/notification_cases/digest_regression_cases.json`
  - `fixtures/notification_cases/feedback_event_validation_cases.json`
  - `fixtures/notification_cases/dedup_boundary_cases.json`
  - `fixtures/export_cases/export_archive_contract_cases.json`
  - `fixtures/export_cases/ownership_readiness_sanity_cases.json`
  - `fixtures/export_cases/config_boundary_validation_cases.json`
  - `fixtures/qa/final_acceptance_matrix.json`
  - `fixtures/qa/qa_signoff_summary.json`
  - `fixtures/qa/known_risks_catalog.json`
  - `fixtures/qa/demo_safe_scenario_pack.json`
  - `fixtures/qa/final_contract_validation_pass.json`
- Required per-case keys (sponsor regression):
  - `fixture_id`
  - `category`
  - `raw_text`
  - `expected_sponsor_status`
  - `expected_signal_types`
  - `expected_confidence_band`
  - `expected_red_flags`
  - `notes`

## Contract Freeze Dependencies

Current placeholder dependency notes:

- Extraction explainability depth is partially open (`raw_signals` detail granularity and evidence provenance anchors).
- Scoring priority taxonomy may expand beyond `high|normal|low`.
- Structured explanation object shape is not frozen yet (currently treated as list of free-text strings).
- Shared `ScoreResult` currently does not own `class_label`, `best_resume_id`, `route_scores`, or structured red-flags.
- Dedicated `resume route payload` validation remains QA-layer (`validate_resume_route_payload`) until shared routing contract is frozen.
- Digest payload and notification history entry are QA-layer contracts; shared schema freeze is pending.
- Extended feedback lifecycle actions (`bookmarked`, `oa_received`, `interview`, `rejected`, `offer`) are QA-layer until shared action contract expands.

Until those contracts are frozen by the primary agent, placeholders stay limited to schema-safe assumptions.
