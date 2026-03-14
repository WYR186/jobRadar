# Final Demo Rehearsal Guide

Updated: 2026-03-13
Audience: demo operator, reviewer-facing presenter
Goal: run a stable, honest, and high-signal JobRadar demo.

## 1) Demo 前准备

### Environment
- [ ] `db` and `redis` are healthy.
- [ ] API and worker are running.
- [ ] migrations are up to date.

### Fast verification
```bash
scripts/smoke/health_check.sh
scripts/smoke/e2e_demo_smoke.sh
```

### Demo assets check
- [ ] `examples/seed/jobs/import_text_swe_intern.json`
- [ ] `examples/seed/preferences/preferences_patch_default_focus.json`
- [ ] `examples/seed/files/resume_swe_sample.txt`
- [ ] `examples/snapshots/*.json` for placeholder backup

## 2) 建议打开的页面 / Endpoint

### Browser tabs
1. `http://localhost:8000/docs` (Swagger)
2. `docs/demo/demo_narrative.md`
3. `docs/demo/e2e_demo_flow.md`
4. `docs/demo/final_demo_rehearsal_guide.md`

### Terminal commands ready
- `scripts/demo/e2e_walkthrough.sh`
- `scripts/smoke/e2e_demo_smoke.sh`
- `curl` calls in `examples/api/e2e_demo_sequence.http`

## 3) 推荐展示顺序（10-12 分钟）

### Step 1: Problem framing (1 min)
Talk track:
- "这个项目主要解决国际生求职里最耗时和最高风险的决策环节。"
- "重点不是爬更多岗位，而是更快判断值得不值得投。"

### Step 2: Live import + detail (2 min)
Actions:
1. Call `POST /jobs/import/text`
2. Call `GET /jobs/{job_id}`

Talk track:
- "先把 JD 变成系统可计算的结构化输入。"
- "这里能看到 `has_extraction` 等状态，说明后续 enrichment 处于哪个阶段。"

### Step 3: Resume + preferences (2 min)
Actions:
1. `POST /resumes/upload`
2. `GET /resumes`
3. `PATCH /preferences`

Talk track:
- "决策不是只看岗位，还要结合候选人的策略配置和可用 resume variants。"

### Step 4: Extraction / score / best resume (2 min)
Actions:
- Show current status from `GET /jobs/{job_id}` (`has_extraction`)
- Show placeholder snapshots for score/class and best resume

Talk track:
- "架构上这一步已经定义清楚；当前分支公开 REST 合同仍在稳定。"
- "我们用 placeholder snapshot 明确展示目标输出，避免误导。"

### Step 5: Notification + feedback loop (2 min)
Actions:
- Show digest template and feedback payload template
- Optional: DB query if mainline write path is available

Talk track:
- "通知负责高信号机会触达，feedback 负责闭环优化。"

### Step 6: Close with readiness summary (1-2 min)
Actions:
- Open release checklists under `docs/release/`

Talk track:
- "当前可稳定演示的是 import/resume/preferences。"
- "其余能力已在架构和接口层定义，按 checklist 继续收敛即可。"

## 4) 每一步建议讲什么（简版脚本）

- Import: "把原始 JD 变成可追踪的数据对象。"
- Extraction: "把文本转成 sponsorship/skills 等决策信号。"
- Score: "把信号映射成可执行优先级。"
- Best resume: "把匹配度高的简历版本与岗位关联。"
- Notification: "高分岗位主动推送，减少漏投。"
- Feedback: "记录结果，形成下一轮优化数据。"

## 5) 别人可能会问的问题

### Q1: 现在到底哪些是 live？
A: import/jobs/resumes/preferences 是 live；extraction/score/notification/feedback 的公开 REST 合同在稳定中。

### Q2: 这是不是自动投递工具？
A: 不是。定位是 decision support，不是 auto-apply bot。

### Q3: 为什么要强调 sponsorship？
A: 对国际生来说 sponsorship 是最关键约束，直接影响申请成功率和时间分配。

### Q4: 结果为什么要 explainable？
A: 因为用户要做高成本决策，必须理解 "为什么推荐"，而不是只看一个分数。

### Q5: 如果评分 API 没开怎么 demo？
A: 使用 `examples/snapshots/` 目标输出 + 当前状态标识（`has_extraction`）做诚实演示。

## 6) 如何回答系统边界与限制

Recommended line:

"当前分支已稳定输入层与基础管理能力；enrichment 与闭环能力的对外 API 仍在主线收敛。我们不把未稳定部分伪装为完成，而是用可复用的占位资产和 readiness checklist 保证后续联调效率。"
