# Demo Walkthrough Notes

Updated: 2026-03-13

## Target Audience
- Internal integration demo
- Release readiness checkpoint
- Cross-agent handoff review

## Suggested Narrative
1. "我们已经有可跑的 input layer：import + resumes + preferences。"
2. "extraction/score/notification/feedback 在当前分支采用诚实占位，不会伪装成完成。"
3. "所有占位都给了可观测替代路径：job flags、worker tasks、DB check。"

## Live Demo Command
```bash
scripts/demo/e2e_walkthrough.sh
```

## Backup Plan (If API unstable)
1. Run `scripts/smoke/health_check.sh` first.
2. Run `scripts/smoke/import_flow.sh` to show minimal closed loop.
3. Show snapshots under `examples/snapshots/` for downstream phases.

## Red Flags During Demo
- `/health` not `ok`
- `import/text` response missing `job_id`
- `resumes/upload` returns non-JSON or 500
- extraction/score stages presented as complete without real endpoint proof
