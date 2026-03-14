# Sponsor Benchmark Guide

## Scope

This guide defines how sponsor/work-authorization benchmark fixtures are organized and used.

Primary fixture set:

- `fixtures/sponsor_cases/sponsor_benchmark_cases.json`

## Fixture Categories

- `explicit_no_sponsorship`
- `future_sponsorship_not_supported`
- `citizens_or_green_card_restriction`
- `security_clearance_export_control`
- `sponsor_unclear_with_authorization_language`
- `international_student_friendly_or_neutral`
- `no_sponsor_mention_high_quality_intern`
- `confusing_legal_language_false_positive_risk`
- `mixed_signal_ambiguous_outcome`

## Required Fields

Each case includes:

- `fixture_id`
- `category`
- `raw_text`
- `expected_sponsor_status`
- `expected_signal_types`
- `expected_confidence_band`
- `expected_red_flags`
- `notes`

## Regression-Sensitive Behavior

The following behavior is regression-sensitive and should not drift without explicit review:

- Hard deny language should map to `denied` with high confidence.
- Export-control/citizenship gates should not be diluted by softer language in the same JD.
- Generic authorization text should remain `unknown` unless explicit support/denial appears.
- No-mention cases should avoid false-denial decisions.

## False Positive / False Negative Guardrails

False-positive guard cases:

- `confusing_legal_language_false_positive_risk` cases intentionally include legal boilerplate (I-9/E-Verify/EEO) without explicit denial.
- Expected outcome remains `unknown` unless a deny gate is explicit.

False-negative guard cases:

- `explicit_no_sponsorship` and `future_sponsorship_not_supported` must remain high-confidence `denied`.
- `security_clearance_export_control` should preserve legal restriction signals even in mixed text.

## Integration Notes

- These fixtures are benchmark assets, not engine logic.
- Engine-side confidence calibration can evolve, but status/class mapping should remain stable against this fixture suite.
- Signal type names are normalized/validated through `core/utils/validators/sponsor_validators.py`.
