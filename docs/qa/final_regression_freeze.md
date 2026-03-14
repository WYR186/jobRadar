# Final Regression Freeze (Demo/Acceptance)

Last updated: 2026-03-13

## Goal

This freeze pack is the acceptance-oriented QA baseline for JobRadar demo and portfolio use.
It focuses on high-risk behavior regression, not feature expansion.

## Included Domains

1. import / normalization
- Fixtures: `fixtures/import_cases/import_normalization_regression_cases.json`
- Tests: `tests/regression/test_import_normalization_regression_fixtures.py`

2. sponsor detection
- Fixtures: `fixtures/sponsor_cases/sponsor_benchmark_cases.json`, `fixtures/sponsor_cases/jd_regression_cases.json`
- Tests: `tests/regression/test_sponsor_benchmark_fixtures.py`, `tests/regression/test_sponsor_regression_fixtures.py`

3. extraction output
- Fixtures: `fixtures/extraction_cases/extraction_contract_cases.json`, `fixtures/extraction_cases/extraction_regression_cases.json`
- Tests: `tests/contracts/test_extraction_output_contracts.py`, `tests/regression/test_extraction_regression_fixtures.py`

4. score / classification
- Fixtures: `fixtures/scoring_cases/scoring_contract_cases.json`, `fixtures/scoring_cases/scoring_regression_cases.json`, `fixtures/scoring_cases/classification_boundary_cases.json`
- Tests: `tests/contracts/test_score_classification_contracts.py`, `tests/regression/test_scoring_regression_fixtures.py`, `tests/regression/test_classification_boundary_cases.py`

5. resume routing
- Fixtures: `fixtures/scoring_cases/resume_routing_validation_cases.json`, `fixtures/scoring_cases/resume_route_payload_contract_cases.json`
- Tests: `tests/regression/test_resume_routing_validation_fixtures.py`, `tests/contracts/test_resume_route_payload_contracts.py`

6. notifications / digest
- Fixtures: `fixtures/notification_cases/notification_regression_cases.json`, `fixtures/notification_cases/digest_regression_cases.json`, `fixtures/notification_cases/dedup_boundary_cases.json`
- Tests: `tests/regression/test_notification_regression_fixtures.py`, `tests/regression/test_digest_regression_fixtures.py`, `tests/regression/test_dedup_boundary_cases.py`

7. feedback events
- Fixtures: `fixtures/notification_cases/feedback_event_validation_cases.json`
- Tests: `tests/regression/test_feedback_event_validation_fixtures.py`, `tests/contracts/test_notification_feedback_contracts.py`

## Freeze Entry Command

```bash
pytest -q tests/contracts tests/regression tests/unit
```

## Freeze Gate (Must Pass)

- Contract tests pass for shared objects and QA-layer payloads.
- Regression fixtures remain parseable and category-complete.
- Boundary packs remain linked to real fixture IDs.
- No silent relaxation of sponsor/eligibility red-flag validation.

## Acceptance Sign-off Artifacts

- `fixtures/qa/final_acceptance_matrix.json`
- `fixtures/qa/qa_signoff_summary.json`
- `fixtures/qa/known_risks_catalog.json`
- `fixtures/qa/demo_safe_scenario_pack.json`
- `fixtures/qa/final_contract_validation_pass.json`
- `fixtures/export_cases/export_archive_contract_cases.json`
- `fixtures/export_cases/ownership_readiness_sanity_cases.json`
- `fixtures/export_cases/config_boundary_validation_cases.json`

## Demo-safe Scenarios (Recommended)

- Explicit no-sponsorship JD -> Low Chance with clear reason.
- Sponsor unclear but technical fit strong -> Stretch.
- Close-call resume routing between SWE and ML variants.
- Digest suppression of duplicates within the same cycle.

## High-risk Scenarios (Handle Carefully)

- Legal language with no explicit sponsor denial.
- Recruiter-style vague posts with weak required skills.
- Extended feedback lifecycle events not yet in shared enum.
- Digest/history payload details that are QA-layer only.
