# Notification Regression Guide

## Scope

This guide covers fixture-driven QA for notification routing behavior.

Primary fixture set:

- `fixtures/notification_cases/notification_regression_cases.json`

## Required Categories

- `qualified_realtime`
- `stretch_digest`
- `low_chance_suppressed`
- `sponsor_unclear_boundary`
- `high_score_high_risk_boundary`
- `rescore_duplicate_suppression`
- `job_status_change_route_shift`
- `missing_required_fields_safe_fail`

## Required Fields

- `fixture_id`
- `category`
- `decision_snapshot`
- `preferences_snapshot`
- `expected_notification_mode`
- `expected_should_send`
- `expected_reason`
- `notes`

## Regression-Sensitive Behavior

- Qualified high-signal jobs should route to realtime when user preferences allow.
- Stretch jobs should default to digest buckets.
- Low-chance or hard-eligibility-blocked jobs should be suppressed.
- Missing critical fields must trigger safe-fail (`skip`) rather than invalid push.

## Boundary Focus

- Sponsor-unclear jobs should not accidentally jump into realtime.
- High score must not override severe eligibility red flags.
- Re-score should honor dedup policy to avoid noisy repeats.
