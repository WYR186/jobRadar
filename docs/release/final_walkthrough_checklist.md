# Final Walkthrough Checklist

Updated: 2026-03-13

## T-30 Minutes
- [ ] Start infra and API/worker.
- [ ] Run `scripts/smoke/health_check.sh`.
- [ ] Run `scripts/smoke/e2e_demo_smoke.sh`.
- [ ] Confirm seed files are unchanged from validated demo set.

## Demo Sequence Confirmation
- [ ] Step 1: import job succeeds and returns `job_id`.
- [ ] Step 2: extraction step is demonstrated (real endpoint or explicit placeholder).
- [ ] Step 3: score/class step is demonstrated (real endpoint or explicit placeholder).
- [ ] Step 4: best resume step is demonstrated (real recommendation or pending-state logic).
- [ ] Step 5: notification/digest step is demonstrated (real endpoint/DB evidence or template).
- [ ] Step 6: feedback action step is demonstrated (real write path or explicit pending status).

## Evidence Capture
- [ ] Keep one terminal with command outputs.
- [ ] Keep one API request collection open (`examples/api/jobradar.http`).
- [ ] Keep snapshot folder ready (`examples/snapshots/`) for fallback explanation.

## Go / No-Go
- [ ] Go: all live endpoints pass, placeholders explicitly declared, no false claims.
- [ ] No-Go: health/import unstable, or demo relies on unstated assumptions.
