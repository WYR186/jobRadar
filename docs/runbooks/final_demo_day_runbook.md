# Final Demo Day Runbook

Updated: 2026-03-13

## T-30 min
1. Start services:
```bash
docker compose up db redis -d
docker compose up api worker -d
```
2. Verify:
```bash
scripts/smoke/health_check.sh
scripts/smoke/e2e_demo_smoke.sh
```
3. Open docs:
- `docs/demo/final_demo_rehearsal_guide.md`
- `docs/demo/demo_narrative.md`

## T-10 min
1. Preload one import request in HTTP client.
2. Keep one terminal ready for fallback commands.
3. Keep `examples/snapshots/` open for placeholder steps.

## Live demo sequence
1. Problem framing (30-60 sec)
2. Import job + show detail
3. Upload/list resume
4. Get/patch preferences
5. Explain extraction/score placeholders honestly
6. Show digest/feedback expected outputs
7. Close with release readiness checklist

## If something fails
- API unreachable -> `docs/runbooks/integration_triage_playbook.md` section "API 起不来"
- Shape mismatch -> run `scripts/smoke/response_shape_probe.sh`
- Placeholder confusion -> show `docs/demo/e2e_demo_flow.md` honest boundary section

## Post-demo wrap-up
- Capture follow-up questions
- Tag each as: `contract`, `pipeline`, `ui`, `docs`
- Add them to next handoff cycle using `docs/runbooks/triage_issue_template.md`
