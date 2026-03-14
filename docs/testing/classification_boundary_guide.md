# Classification Boundary Guide

## Scope

This guide documents boundary-focused regression assets that protect against label drift.

Primary asset:

- `fixtures/scoring_cases/classification_boundary_cases.json`

## Boundary Categories

- `qualified_vs_stretch_boundary`
- `stretch_vs_low_chance_boundary`
- `sponsor_unclear_boundary`
- `high_tech_fit_low_eligibility_boundary`
- `high_eligibility_weak_fit_boundary`

## Required Fields

- `fixture_id`
- `boundary_category`
- `scenario_summary`
- `raw_text`
- `expected_label`
- `adjacent_label_risk`
- `score_hint_band`
- `primary_boundary_signals`
- `notes`

## How To Use

- Run boundary regression tests before/after scoring changes.
- Investigate any flip in `expected_label`, especially when crossing adjacent risk labels.
- Use `score_hint_band` as guardrails for calibration checks; do not treat them as model logic.

## Boundary Drift Risks

- Sponsor-unclear language being treated as hard denial.
- High-tech-fit jobs ignoring legal eligibility restrictions.
- Eligibility-friendly jobs being overpromoted despite weak technical fit.
- Near-threshold cases silently crossing from `stretch` to `qualified` without review.

## Contract Freeze Notes

Current assumptions:

- Shared `ScoreResult` does not yet contain `class_label`.
- Boundary labels are validated in QA-layer scoring decision payload checks.

Marked placeholders in tests indicate `waiting on shared contract freeze` where shared fields are not finalized.
