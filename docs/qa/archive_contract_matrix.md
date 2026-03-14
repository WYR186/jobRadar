# Archive Contract Matrix

Last updated: 2026-03-13
Source of truth: `fixtures/export_cases/export_archive_contract_cases.json`

## Matrix

| Export type | Representative fixture | Validator | Required structure highlights | Status |
|---|---|---|---|---|
| job_decision_export | `EXP-001` | `validate_export_archive_payload` | `records[].job_id/classification/total_score/sponsorship_status/decided_at` | pass |
| digest_export | `EXP-002` | `validate_export_archive_payload` | `records[].digest_date`, `records[].items[]` sorted-format-compatible entries | pass |
| feedback_history_export | `EXP-003` | `validate_export_archive_payload` | `records[].event_id/job_id/action/created_at` + linkage to `entity_links.feedback_event_ids` | pass |
| summary_export | `EXP-004` | `validate_export_archive_payload` | `summary` aggregate count fields, non-negative integers | pass |
| partial_sparse_export | `EXP-005` | `validate_export_archive_payload` | `sparse_fields` declared for intentionally omitted optional fields | pass |
| placeholder_heavy_export | `EXP-006` | `validate_export_archive_payload` | `readiness_only_fields`, `placeholder_honesty_note`, `production_ready=false` | pass with caveat |
| invalid historical semantics | `EXP-007` | `validate_export_archive_payload` | rejects broken latest/historical timestamp ordering | expected_fail |
| invalid ownership honesty | `EXP-008` | `validate_export_archive_payload` | rejects owner mismatch and false production-ready claim | expected_fail |

## Notes

- This matrix validates export/archive contracts as QA-layer assets.
- Shared schema ownership remains pending and should be tracked separately.
