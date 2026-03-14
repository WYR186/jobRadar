# Demo Flow Playbook

Updated: 2026-03-13

Primary detailed guide: `docs/demo/e2e_demo_flow.md`
Presentation narrative: `docs/demo/demo_narrative.md`
Final rehearsal guide: `docs/demo/final_demo_rehearsal_guide.md`

## Demo Objective
Show end-to-end local integration readiness without touching mainline business logic.

## Recommended Demo Story (10-15 min)
1. **Health check**
   - Call `GET /health` and confirm service version.
2. **Import by URL**
   - Use `examples/seed/jobs/import_url_greenhouse.json`.
   - Explain status may be `queued` because URL flow defers content handling to worker path.
3. **Import by text**
   - Use `examples/seed/jobs/import_text_swe_intern.json`.
   - Show immediate normalized import and returned `job_id`.
4. **List + detail**
   - `GET /jobs` then `GET /jobs/{job_id}`.
   - Highlight `has_raw_text` and `has_extraction` flags.
5. **Resume upload**
   - Upload `examples/seed/files/resume_swe_sample.txt` via `POST /resumes/upload`.
   - Show `uploaded` vs `duplicate` behavior.
6. **Preferences patch**
   - Apply `examples/seed/preferences/preferences_patch_default_focus.json`.
   - Explain this config is later consumed by scoring/notification flows.
7. **Extraction + score status clarity**
   - Show workflow files in `examples/seed/workflows/`.
   - State explicitly: REST endpoints for extraction/score retrieval are pending.

## Demo Commands (scripted)
```bash
BASE_URL=http://localhost:8000 SEED_DIR=examples/seed scripts/smoke/e2e_demo_smoke.sh
```

## Live Talking Points
- Current release is integration-ready for ingestion, resume storage, and preferences configuration.
- Extraction/scoring are represented as explicit placeholders, avoiding false completion claims.
- Demo assets are reusable across future backend iterations by updating seed payload files only.

## Dependencies on Mainline Delivery
- Stable extraction trigger/read API contract
- Stable scoring trigger/read API contract
- Notification channel delivery endpoints and status APIs
- Feedback write/read APIs
