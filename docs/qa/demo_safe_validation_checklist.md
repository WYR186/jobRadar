# Demo-safe Validation Checklist

Last updated: 2026-03-13

## Pre-demo Run

- Run: `pytest -q tests/contracts tests/regression tests/unit`
- Confirm freeze manifests:
  - `fixtures/qa/final_regression_freeze_pack.json`
  - `fixtures/qa/boundary_cases_pack.json`

## Best Scenarios to Demo

1. Explicit no-sponsorship job -> Low Chance with red-flag explanation.
2. Sponsor unclear + strong technical fit -> Stretch with caution notes.
3. Multi-resume routing close call -> stable best resume selection.
4. Re-score dedup case -> no duplicate realtime push.
5. Digest mix case -> ordered items with sponsor risk + top reasons.

## Scenarios to Avoid in Live Demo

1. Vague recruiter text with missing requirements.
2. Legal-heavy sponsor language with no explicit policy statement.
3. Extended feedback actions as if they were shared-core enums.
4. Any path requiring unfrozen digest/history shared contracts.

## Most Stable Outputs Right Now

- sponsor_status on explicit-denial and explicit-support JDs
- classification on non-boundary examples
- best_resume_id on clear route gaps
- notification safe-fail for missing critical fields
- dedup suppression for repeated same-job same-mode sends

## Potential Placeholder / Heuristics-heavy Fields

- digest item schema details (QA-layer)
- notification history / dedup metadata fields (QA-layer)
- extended feedback action lifecycle labels (QA-layer)
- route payload standalone contract ownership

## Live Demo Safety Gates

1. Do not proceed if contract tests fail.
2. Do not proceed if boundary pack references missing fixture IDs.
3. Do not present QA-layer-only fields as frozen shared contracts.
4. If boundary output is unexpected, label it as known limitation and switch to stable case.
