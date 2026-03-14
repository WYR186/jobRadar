# Maintainer Transition Guide

Updated: 2026-03-13
Audience: next maintainer (including future self)

## 1) First Objective
Re-establish truthful project status before adding features.

## 2) First 30 Minutes
1. Read `README.md`.
2. Read `docs/archive/final_state_snapshot.md`.
3. Run:
```bash
scripts/demo/final_rehearsal.sh
```
4. Confirm which steps are live vs placeholder.

## 3) First 2 Hours
1. Read `docs/release/final_handoff_summary.md`.
2. Read `docs/maintainers/highest_leverage_next_steps.md`.
3. Pick one contract-stabilization target (recommended: extraction read).
4. Update docs and examples only after behavior is verified.

## 4) Guardrails
- Do not remove boundary disclaimers until API behavior is confirmed live.
- Keep demo/release docs synced with runtime behavior.
- Treat placeholder snapshots as communication tools, not acceptance evidence.

## 5) When Unsure
Use these in order:
1. `docs/onboarding/repo_navigation.md`
2. `docs/runbooks/integration_triage_playbook.md`
3. `docs/release/final_acceptance_checklist.md`
