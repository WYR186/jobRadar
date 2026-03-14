# Final Frontend Acceptance Checklist

## Acceptance Scope
Frontend-only acceptance for demo and portfolio readiness.

Out of scope:
- backend route logic
- scoring/extraction/notification backend internals
- auth / multi-user

## A. Showcase Flow Acceptance
- [x] Dashboard includes a clear starting point for demo.
- [x] Jobs list can naturally lead to one representative detail page.
- [x] Job detail includes decision rationale + recommendation + risk + action.
- [x] Notifications page shows digest and alerts with decision context.
- [x] Feedback action is reachable and usable from showcase path.

## B. Dashboard Acceptance
- [x] Highlights `new qualified`, `stretch`, `sponsor-sensitive`, `action needed`.
- [x] Includes digest preview and recent alerts.
- [x] Presents concise sponsor-aware value language.
- [x] Supports screenshot-friendly composition.

## C. Job Detail Acceptance (Flagship Page)
- [x] class label hero
- [x] sponsor status + evidence
- [x] score breakdown
- [x] best resume recommendation
- [x] top reasons / weak areas / missing areas
- [x] red flags
- [x] feedback actions
- [x] notification context
- [x] extraction/decision metadata

## D. State Consistency Acceptance
- [x] loading states use consistent style and wording
- [x] error states are explicit and non-blank
- [x] empty states are explicit and actionable
- [x] placeholder/partial states are clearly marked as non-final
- [x] fallback source visibility via data source banner

## E. Wording/Hierarchy Acceptance
- [x] terminology is consistent around decision-first language
- [x] section headings are demo-readable
- [x] CTA labels avoid backend jargon
- [x] no silent fallback masquerading as real data

## Known Dependencies On Backend Stability
- notification item completeness (`sponsorship_status`, `recommended_resume`, `key_reasons`)
- digest history consistency across cycles
- route score payload consistency for recommendation alternatives

## Final QA Note
Typecheck command could not be executed in current environment because `tsc` is not installed locally (`node_modules` missing). UI review performed through code-level acceptance checks.
