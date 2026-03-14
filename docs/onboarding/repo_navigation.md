# Repo Navigation and Onboarding Guide

Updated: 2026-03-13

## Quick Answer Map

### README 看什么
- 项目定位与真实问题：`Why This Project Exists`
- 功能与状态边界：`Core Capabilities`
- 运行与演示入口：`Quick Start` + `Demo Flow`
- 对外展示亮点：`Project Highlights`

### Demo docs 看什么
- 最终 rehearsal：`docs/demo/final_demo_rehearsal_guide.md`
- 口播叙事：`docs/demo/demo_narrative.md`
- 技术步骤：`docs/demo/e2e_demo_flow.md`
- 当天执行：`docs/runbooks/final_demo_day_runbook.md`

### Architecture docs 看什么
- 详细版：`docs/architecture/architecture_overview.md`
- 人类友好版：`docs/architecture_summaries/human_friendly_overview.md`
- API 合同概览：`docs/architecture/api_contract_overview.md`

### QA docs 看什么
- 集成验证：`docs/integration/verification_support.md`
- Smoke 流程：`docs/runbooks/backend_smoke_test.md`
- 测试策略：`docs/testing/testing_strategy.md`
- 发布闸门：`docs/release/final_acceptance_checklist.md`

### Archive / 恢复维护看什么
- 最终状态快照：`docs/archive/final_state_snapshot.md`
- 稳定 vs 实验边界：`docs/archive/what_is_stable_vs_experimental.md`
- 3个月后恢复指南：`docs/maintainers/if_i_resume_this_in_3_months.md`
- 高杠杆下一步：`docs/maintainers/highest_leverage_next_steps.md`

### Commercialization 思考看什么
- 总览：`docs/roadmap/commercialization_notes.md`
- 路径图：`docs/roadmap/personal_tool_to_product_path.md`
- 多用户差距：`docs/roadmap/what_would_need_to_change_for_multi_user.md`

## Who This Is For
- New contributors
- Recruiters/reviewers browsing GitHub
- Teammates preparing demos or integration checks

## If You Only Have 10 Minutes
1. Read `README.md` for product + technical context.
2. Read `docs/demo/demo_narrative.md` for the story.
3. Run `scripts/smoke/e2e_demo_smoke.sh` to see current readiness.
4. Open `docs/architecture_summaries/human_friendly_overview.md` for system structure.

## Suggested Reading Paths

### A) Recruiter / Non-Technical Reviewer
1. `README.md`
2. `docs/portfolio/project_summary.md`
3. `docs/portfolio/product_highlights.md`
4. `docs/demo/demo_narrative.md`

### B) Engineer / Interviewer
1. `README.md`
2. `docs/architecture/architecture_overview.md`
3. `docs/architecture_summaries/human_friendly_overview.md`
4. `docs/integration/api_example_guide.md`
5. `docs/runbooks/integration_triage_playbook.md`

### C) Demo Operator / Integrator
1. `docs/runbooks/local_setup.md`
2. `docs/demo/final_demo_rehearsal_guide.md`
3. `scripts/demo/final_rehearsal.sh`
4. `docs/release/demo_launch_checklist.md`

## Directory Map (What Matters Most)

### Core runtime code
- `apps/api/`: REST API routers and app entry
- `apps/worker/`: async task entry and task stubs
- `core/schemas/`: shared contracts
- `infra/db/models/`: persistence models

### Packaging and demo support
- `docs/demo/`: demo flow and narrative
- `docs/portfolio/`: recruiter/interview facing summaries
- `docs/release/`: go/no-go readiness checklists
- `docs/runbooks/`: setup, smoke, and triage operations
- `examples/`: seed payloads, request collections, snapshots
- `scripts/smoke/`: quick verification scripts
- `scripts/demo/`: demo walkthrough entry script

## Product vs Architecture vs QA Docs
- Product framing: `docs/portfolio/product_highlights.md`
- Architecture intent: `docs/architecture/` and `docs/architecture_summaries/`
- QA/testing strategy: `docs/testing/`
- Integration/demo execution: `docs/integration/`, `docs/demo/`, `docs/runbooks/`
- Archive/continuity planning: `docs/archive/`, `docs/maintainers/`, `docs/roadmap/`, `docs/project_state/`

## Fastest Way to Find High-Value Areas
- API contract surface: `apps/api/routers/*.py`
- E2E demo support assets: `docs/demo/`, `examples/seed/workflows/`
- Release confidence tools: `docs/release/`, `scripts/smoke/`

## Frontend / Backend 最值得看的位置

### Backend
- `apps/api/main.py`: app bootstrap and router wiring
- `apps/api/routers/jobs.py`: import/list/detail flow
- `apps/api/routers/resumes.py`: resume upload + dedup behavior
- `apps/api/routers/preferences.py`: preference contract and partial update

### Frontend
- `apps/web/lib/adapters/`: API-to-UI data mapping boundary
- `apps/web/lib/types/contracts.ts`: frontend-side contract typing
- `apps/web/containers/`: page-level orchestration containers
- `apps/web/lib/mocks/`: fallback/mock data for UI integration阶段

## Current Scope Reminder
In this branch, import/resume/preferences are demoable via live APIs. Extraction/scoring/notification/feedback are documented as part of system design and are in contract-stabilization stage for public endpoint exposure.
