# Demo Readiness Checklist

Updated: 2026-03-13

## Environment
- [ ] `docker compose up db redis -d` is healthy.
- [ ] Migrations run successfully (`alembic upgrade head` or compose migrate service).
- [ ] API responds at `/health` with `status=ok`.

## Seed & Assets
- [ ] Demo payloads exist under `examples/seed/jobs/`.
- [ ] Preferences payload exists: `examples/seed/preferences/preferences_patch_default_focus.json`.
- [ ] Resume sample exists: `examples/seed/files/resume_swe_sample.txt`.
- [ ] E2E workflow file exists: `examples/seed/workflows/e2e_demo_sequence.yaml`.
- [ ] Snapshot references are ready under `examples/snapshots/`.

## Live Flow
- [ ] Can import one job via `POST /jobs/import/text`.
- [ ] Can list and view detail via `GET /jobs` and `GET /jobs/{job_id}`.
- [ ] Can upload/list resume via `POST /resumes/upload` + `GET /resumes`.
- [ ] Can get/patch preferences via `GET/PATCH /preferences`.

## Placeholder Clarity
- [ ] Demo script explicitly states extraction REST status.
- [ ] Demo script explicitly states score REST status.
- [ ] Demo script explicitly states notification/digest REST status.
- [ ] Demo script explicitly states feedback REST status.

## Execution
- [ ] `scripts/smoke/e2e_demo_smoke.sh` exits successfully (allowing placeholder warnings).
- [ ] `scripts/demo/e2e_walkthrough.sh` is runnable end-to-end.
