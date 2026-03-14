# Handoff Quickstart

Updated: 2026-03-13

## Goal
Allow a new reader to understand demo status and continue work safely in < 1 hour.

## 15-Minute Boot
```bash
scripts/smoke/health_check.sh
scripts/smoke/e2e_demo_smoke.sh
```

## Reading order
1. `README.md`
2. `docs/demo/final_demo_rehearsal_guide.md`
3. `docs/release/final_handoff_summary.md`
4. `docs/onboarding/repo_navigation.md`

## Where to inspect evidence quickly
- API examples: `examples/api/`
- Seed and expected outputs: `examples/seed/`, `examples/snapshots/`
- Release gates: `docs/release/*.md`

## Top 3 common handoff mistakes
1. Treating placeholder snapshots as live API contracts.
2. Demoing pending stages without boundary disclosure.
3. Skipping smoke checks before presenting.
