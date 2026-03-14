# If I Resume This In 3 Months

Updated: 2026-03-13

## Quick Restart Checklist
- [ ] Re-run `scripts/demo/final_rehearsal.sh`.
- [ ] Re-check live endpoints in `docs/archive/what_is_stable_vs_experimental.md`.
- [ ] Re-validate assumptions in `examples/seed/assumptions.md`.
- [ ] Re-read `docs/release/final_handoff_summary.md`.

## Things Most Likely to Drift
- API contract names/paths for extraction and scoring
- Placeholder status in demo scripts/docs
- Frontend adapter expectations vs backend response shape
- Narrative claims in README vs actual runtime behavior

## Restart Strategy
1. Freeze current claims: mark what is still true vs stale.
2. Run smoke scripts and record failures.
3. Update release/archive docs before adding new features.
4. Only then continue implementation work.

## Fast Confidence Rebuild
- Verify health/import/resume/preferences first.
- Verify one pending loop contract path next.
- Update snapshots and rehearsal docs immediately after any change.
