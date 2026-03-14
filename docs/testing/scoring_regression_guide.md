# Scoring Regression Guide

## Scope

This guide defines fixture-driven QA assets for scoring outcomes and label stability.

Primary asset:

- `fixtures/scoring_cases/scoring_regression_cases.json`

## Required Coverage Categories

- `high_quality_qualified_job`
- `sponsor_unclear_stretch_job`
- `low_chance_no_sponsorship`
- `title_good_but_unrealistic_requirements`
- `high_tech_fit_high_sponsor_risk`
- `sponsor_ok_but_tech_mismatch`
- `systems_embedded_style_role`
- `ml_role_resume_swe_skew`
- `multiple_resumes_competing_best_route`
- `low_quality_recruiter_post`

## Required Fixture Fields

- `fixture_id`
- `category`
- `job_snapshot`
- `resume_setup_summary`
- `expected_label`
- `expected_best_resume_type_or_id`
- `expected_top_reasons`
- `expected_red_flags`
- `notes`

## Regression-Sensitive Behavior

- Sponsor hard-denial cases should remain `low_chance` even when technical fit is high.
- Sponsor-unclear but technically strong cases should stay near `stretch` unless explicit sponsor support appears.
- Low-quality recruiter posts should not become `qualified` due to noisy keywords.
- Resume routing tie-breaks should remain deterministic in close-call scenarios.

## False Positive / False Negative Anchors

False positives to prevent:

- Accidentally classifying no-sponsorship jobs as `stretch`/`qualified`.
- Overconfidently routing low-signal jobs to a "best" resume.

False negatives to prevent:

- Demoting clearly sponsor-supportive, high-fit jobs away from `qualified`.
- Missing route wins for role-specific resumes (e.g., systems vs generic SWE).
