# Known Risks Catalog (QA View)

Last updated: 2026-03-13
Source of truth: `fixtures/qa/known_risks_catalog.json`

## High-priority Risks

1. sponsor false positive / false negative on legal-heavy wording
- Severity: high
- Why: wording may imply legal authorization requirements without explicit sponsorship denial.
- Guard: sponsor benchmark fixtures + regression tests.

2. classification edge instability
- Severity: high
- Why: slight score-weight changes may flip boundary labels.
- Guard: classification boundary fixtures.

## Medium-priority Risks

1. heuristic-heavy extraction on vague recruiter posts
- Guard: extraction regression fixtures.

2. notification dedup edge handling during re-score/re-extract
- Guard: dedup boundary fixtures.

3. placeholder-heavy QA-layer payload paths
- Guard: notification/feedback + resume-route QA contract tests.

4. contract-field sensitivity to shared schema updates
- Guard: central contract validator suite.

## Risk Handling Rule

- Treat high-priority risks as **must-explain in demo**.
- Treat medium-priority risks as **must-retest before release/demo day**.
