# Contract Validation Matrix

Last updated: 2026-03-13

## Scope

Matrix covers final QA validation for shared contracts plus QA-layer payload contracts.

## Shared Contracts

- CanonicalJob
  - Validator: `validate_canonical_job`
  - Tests: `tests/contracts/test_schema_contract_validators.py`
  - Checks: required fields, schema_version, url/content_hash/timestamp sanity.

- ExtractionResult
  - Validator: `validate_extraction_result`
  - Tests: `tests/contracts/test_extraction_output_contracts.py`, `tests/contracts/test_fixture_contract_cases.py`
  - Checks: required fields, enum sanity, version fields, sponsor_status, evidence span structure, explanation note shape.

- ScoreResult
  - Validator: `validate_score_result`
  - Tests: `tests/contracts/test_score_classification_contracts.py`, `tests/contracts/test_fixture_contract_cases.py`
  - Checks: required fields, enum validity, version fields, score ranges, explanation non-empty rules, best_resume linkage.

- NotificationPayload
  - Validator: `validate_notification_payload`
  - Tests: `tests/contracts/test_notification_feedback_contracts.py`, `tests/contracts/test_extraction_output_contracts.py`
  - Checks: required fields, mode/channel/classification/sponsor enums, score range, reasons/red-flags shape, timestamp ordering.

- FeedbackEvent
  - Validator: `validate_feedback_event`
  - Tests: `tests/contracts/test_schema_contract_validators.py`, `tests/contracts/test_notification_feedback_contracts.py`
  - Checks: required fields, action enum sanity, id/text non-empty fields.

## QA-layer Contracts (Pending Shared Freeze)

- Digest payload / item shape
  - Validator: `validate_digest_payload`
  - Tests: `tests/contracts/test_notification_feedback_contracts.py`
  - Checks: item shape, sorting, truncation guard, sponsor/reason fields.

- Notification history entry
  - Validator: `validate_notification_history_entry`
  - Tests: `tests/contracts/test_notification_feedback_contracts.py`
  - Checks: mode/channel/status enums, timestamp and sent-status consistency.

- Dedup metadata
  - Validator: `validate_dedup_metadata`
  - Tests: `tests/contracts/test_notification_feedback_contracts.py`
  - Checks: identity keys, cooldown sanity, previous notification shape.

- Resume route payload
  - Validator: `validate_resume_route_payload`
  - Tests: `tests/contracts/test_resume_route_payload_contracts.py`, `tests/unit/test_scoring_validation_helpers.py`
  - Checks: class/route linkage, route list consistency, active-route requirement, timestamp/version sanity.

- Export/archive payloads
  - Validator: `validate_export_archive_payload`
  - Tests: `tests/contracts/test_export_archive_contracts.py`
  - Checks: required fields, timestamps, owner/entity linkage, latest/historical semantics, placeholder honesty, format consistency.

- Ownership readiness payloads
  - Validator: `validate_ownership_readiness_payload`
  - Tests: `tests/contracts/test_export_archive_contracts.py`
  - Checks: owner-scope placeholder presence, cross-scope owner consistency, readiness-only honesty.

- Config boundary payloads
  - Validator: `validate_config_boundary_payload`
  - Tests: `tests/contracts/test_export_archive_contracts.py`
  - Checks: local-dev/demo assumptions, feature-flag honesty, env-driven value sanity, output-mode consistency.

## Waiting on Shared Contract Freeze

- Digest shared schema ownership.
- Extended feedback lifecycle actions in shared FeedbackEvent.
- Dedicated shared resume-route payload object ownership.
