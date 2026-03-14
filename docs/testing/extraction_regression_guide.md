# Extraction Regression Guide

## Scope

This guide covers extraction-oriented regression fixture assets for QA checks against `ExtractionResult` behavior.

Primary fixture set:

- `fixtures/extraction_cases/extraction_regression_cases.json`

## Fixture Categories

- `swe_intern`
- `ml_intern`
- `data_role`
- `systems_embedded_role`
- `high_bar_experienced_role`
- `vague_low_quality_recruiter_post`
- `role_family_hard_to_infer`
- `preferred_vs_required_distinction`
- `strong_red_flag_case`

## Required Fields

Each case includes:

- `fixture_id`
- `category`
- `raw_text`
- `expected_job_family`
- `expected_level`
- `expected_required_skills_subset`
- `expected_preferred_skills_subset`
- `expected_red_flags`
- `notes`

## Regression-Sensitive Behavior

- Required skills and preferred skills should remain distinguishable when explicit language exists.
- Low-signal recruiter posts should not produce overconfident role-family extraction.
- Ambiguous role-family cases should remain bounded (`unknown` or documented boundary assumptions).
- High-bar experienced roles should retain red-flag annotations for intern/new-grad targeting.

## False Positive / False Negative Guardrails

False positives to avoid:

- Over-classifying vague job posts into SWE/ML/Data families.
- Promoting preferred skills into required skill buckets without explicit wording.

False negatives to avoid:

- Missing clear domain signals in strong SWE/ML/Data/Systems cases.
- Missing severe red flags (intern-title mismatch, unrealistic experience requirements, clearance-only constraints).

## Contract Freeze Notes

Current extraction regression fixtures intentionally avoid defining new shared schema fields.
Where richer explanation provenance is needed, placeholder tests are marked as:

- `waiting on shared contract freeze`

This allows QA to proceed without redefining shared contracts.
