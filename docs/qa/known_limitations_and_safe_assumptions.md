# Known Limitations and Safe Assumptions

Last updated: 2026-03-13

## Known Limitations

1. Digest payload is still QA-layer validated
- Shared schema ownership for digest output is not fully frozen.

2. Extended feedback lifecycle actions are QA-layer only
- `bookmarked`, `oa_received`, `interview`, `rejected`, `offer` are validated in QA helper, not shared enum.

3. Resume-route payload contract is QA-layer
- Route-only payload validation exists, but shared object ownership is still pending.

4. Sponsor unclear legal phrasing remains hard
- Some legal/compliance wording can still produce model/version-sensitive ambiguity.

5. Low-quality recruiter posts remain noisy
- Weak JD structure can destabilize extraction confidence and classification.

6. Export/archive and ownership fields are readiness-oriented
- Ownership scope, archive linkage, and config-boundary fields are validated in QA layer and should not be interpreted as completed auth/multi-user capability.

## Safe Assumptions for Demo

1. Use explicit sponsor signal cases for deterministic sponsor narrative.
2. Use boundary fixtures to explain why Stretch exists (not only pass/fail).
3. Prefer scenarios with clear required/preferred skill separation.
4. Keep feedback demos focused on shared-safe actions (`applied`, `skipped`) unless explicitly showing QA-layer validation.
5. For notifications, emphasize dedup and safe-fail behavior over exact channel delivery semantics.

## Suggested Change

- Suggested change: Add shared schema for digest payload and notification history entry.
- Why: Removes QA-layer placeholder ambiguity and strengthens cross-service compatibility.
- Impacted module: `core/schemas/notification.py`, contract test suite.
- Can proceed without it? yes.

- Suggested change: Extend shared FeedbackEvent action contract to include full hiring funnel events.
- Why: Current lifecycle coverage exists in QA assets but not shared core enum.
- Impacted module: `core/schemas/user.py` (or dedicated feedback schema), feedback ingestion.
- Can proceed without it? yes.

- Suggested change: Decide whether resume-route payload remains standalone or merged into ScoreResult only.
- Why: Prevents duplicate contract surfaces and drift.
- Impacted module: scoring contract ownership and consumers.
- Can proceed without it? yes.
