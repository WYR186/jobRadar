# Final Merge Checklist

Updated: 2026-03-13

## Scope and Ownership
- [ ] Change scope stays within intended module boundaries.
- [ ] No accidental edits in restricted core/runtime directories.
- [ ] Placeholder statements are preserved where contracts are pending.

## Functional Sanity
- [ ] `scripts/smoke/health_check.sh` passes.
- [ ] `scripts/smoke/full_smoke.sh` passes.
- [ ] `scripts/smoke/e2e_demo_smoke.sh` passes with expected warning profile.

## Docs Integrity
- [ ] README matches current branch reality.
- [ ] Demo docs match latest API behavior.
- [ ] Release checklists and runbooks are up to date.
- [ ] Handoff docs include stable vs pending boundaries.

## Reviewer Readiness
- [ ] API example collection is runnable.
- [ ] Seed payloads and snapshots are available.
- [ ] Reproduction commands are included in docs.

## Merge Decision
- [ ] Merge only if live capabilities are verifiable and pending parts are explicitly marked.
