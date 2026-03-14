# Final Acceptance Matrix

Last updated: 2026-03-13
Source of truth: `fixtures/qa/final_acceptance_matrix.json`

## Matrix

| Domain | Capability | Representative test/fixture | Current status | Demo-safe | Notes |
|---|---|---|---|---|---|
| import / normalization | Canonical normalization and dedup-ready fields | `test_import_normalization_regression_fixtures.py` / `import_normalization_regression_cases.json` | pass | yes | Core normalization paths are stable on covered patterns. |
| sponsor detection | Sponsor/work-auth signal detection | `test_sponsor_benchmark_fixtures.py` / `sponsor_benchmark_cases.json` | pass | yes | Explicit denial/support language is stable; legal ambiguity remains a known risk. |
| extraction output | ExtractionResult shape + evidence compatibility | `test_extraction_output_contracts.py` / `extraction_contract_cases.json` | partial | yes | Contract shape is stable; evidence provenance depth is not fully frozen. |
| scoring / classification | Classification consistency and score sanity | `test_score_classification_contracts.py`, `test_classification_boundary_cases.py` / `classification_boundary_cases.json` | partial | yes | Non-boundary behavior is stable; boundary labels are sensitive. |
| resume routing | Best-resume selection and route ordering | `test_resume_routing_validation_fixtures.py`, `test_resume_route_payload_contracts.py` / `resume_routing_validation_cases.json` | partial | yes | Route consistency covered; route payload ownership is QA-layer. |
| notifications / digest | Realtime/digest routing + dedup | `test_notification_regression_fixtures.py`, `test_dedup_boundary_cases.py` / `dedup_boundary_cases.json` | partial | yes | Routing is stable; digest/history schema remains QA-layer. |
| feedback events | Event payload validity and job association | `test_feedback_event_validation_fixtures.py` / `feedback_event_validation_cases.json` | partial | yes | Shared-safe actions stable; extended funnel actions are pending shared freeze. |
| export / archive readiness | Export contract integrity + ownership/config readiness sanity | `test_export_archive_contracts.py`, `test_export_archive_fixtures.py` / `export_archive_contract_cases.json` | partial | yes | QA-layer contracts are stable for readiness validation; shared schema ownership is pending. |
| aggregate/read APIs | Aggregate/detail read-model acceptance | none in current bounded suite | risky | no | Not covered by dedicated acceptance fixtures in current scope. |

## Acceptance Position

- Current recommendation: **conditional acceptance**.
- Rationale: critical contract tests pass; remaining items are non-critical but should be disclosed in demo.
