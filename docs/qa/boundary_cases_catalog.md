# Boundary Cases Catalog

Last updated: 2026-03-13

## Purpose

This catalog tracks high-risk decision boundaries that are regression-sensitive.
Cases are indexed from `fixtures/qa/boundary_cases_pack.json`.

## Boundary Groups

1. sponsor unclear boundary
- References: `SPON-B006`, `CLS-B005`
- Risk: false negative (over-block) when language is legal but non-denial.

2. Qualified vs Stretch boundary
- References: `CLS-B001`, `CLS-B002`
- Risk: label drift due to minor score-weight shifts.

3. Stretch vs Low Chance boundary
- References: `CLS-B003`, `CLS-B004`
- Risk: over-optimistic labeling when eligibility is weak.

4. high fit but low eligibility
- References: `SCR-R005`, `CLS-B007`
- Risk: technical fit dominates hard sponsor/eligibility constraints.

5. low fit but acceptable eligibility
- References: `SCR-R006`, `CLS-B009`
- Risk: sponsor-safe but technical mismatch gets over-promoted.

6. best resume close-call
- References: `SCR-R009`, `ROUTE-006`
- Risk: route instability across nearly tied resume variants.

7. duplicate notification edge
- References: `DEDUP-001`, `DEDUP-005`
- Risk: repeated pushes from re-score or content refresh.

8. invalid / partial payload
- References: `NOTIF-R008`, `NPAY-002`
- Risk: unsafe send path when critical fields are missing.

9. feedback illegal event
- References: `FDBK-003`, `FDBK-008`
- Risk: event pollution and noisy learning signals.

## Regression-sensitive Behavior Definition

A behavior is considered regression-sensitive if a small implementation change can cause:
- class label flip across boundary,
- sponsor verdict flip without new evidence,
- best-resume route instability,
- duplicate notification leakage,
- acceptance of invalid payloads.
