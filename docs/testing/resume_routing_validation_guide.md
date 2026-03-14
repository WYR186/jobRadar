# Resume Routing Validation Guide

## Scope

This guide describes fixture assets used to validate resume routing behavior.

Primary asset:

- `fixtures/scoring_cases/resume_routing_validation_cases.json`

## Required Categories

- `swe_vs_ml_resume`
- `ml_vs_data_resume`
- `systems_vs_swe_resume`
- `active_inactive_resume_behavior`
- `no_clearly_good_resume_case`
- `two_resumes_close_call`

## Required Fields

- `fixture_id`
- `category`
- `job_snapshot`
- `route_candidates`
- `expected_best_resume_id`
- `expected_rank_order`
- `notes`

## Routing Consistency Rules

- `expected_best_resume_id` must exist in candidate list unless explicitly `null`.
- Inactive resumes should not be selected as best route.
- Rank ordering should remain deterministic for close-call pairs.
- Cases with no clearly good resume must allow `expected_best_resume_id = null`.

## Regression-Sensitive Behavior

- Domain-specific resumes should win when role demands are explicit.
- Activity state should gate selection (inactive resume cannot be routed as best).
- Hybrid roles should preserve stable tie-break behavior across versions.

## Integration Notes

Routing fixtures are QA artifacts only; they validate output consistency and do not define routing algorithm internals.
