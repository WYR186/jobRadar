# Feedback Summary UI (v7)

## 目标
把 feedback 从“只记录动作”推进到“可快速复盘结果”，支持 demo narrative：
- 最近投了哪些
- 哪些被跳过
- 是否拿到 OA / interview / offer

## 已落地 UI
- Dashboard Insights 区块内新增 `Feedback Outcomes` 摘要卡：
  - applied / skipped / OA / interview / rejected / offer totals
  - recent outcomes list
- Job Detail 新增 `Feedback Outcome Summary` 面板：
  - 同一 job 相关反馈历史的聚合视图
  - 与 `Feedback Actions`（提交动作）形成闭环

## 数据接入方式
- summary 端点优先：
  - `/feedback/summary`
  - `/feedback/outcomes/summary`
  - `/insights/feedback-summary`
- events 端点补充：
  - `/feedback`
  - `/feedback/events`
- adapter：
  - `adaptFeedbackOutcomeSummaryFromApi(...)`
  - `adaptFeedbackOutcomeSummaryFromHistory(...)`

## 状态与占位规则
- summary 有 totals：按后端 totals 渲染，recent 用返回事件
- 只有 events 无 totals：前端按 action 聚合计数并标注 partial
- 两者都无：显示 empty/placeholder，不显示伪造统计

## 依赖后端稳定字段
- `feedback_summary.window`
- `feedback_summary.totals.*`
- `feedback_summary.recent[]`
- `feedback event` 基本字段：
  - `job_id`
  - `action/event_type`
  - `created_at`
  - `notes`

## 后续扩展建议
- 增加“结果转化率”轻量指标（applied->interview->offer）
- 增加时间窗口切换（7d / 14d / 30d）
- 增加 per-role-bucket feedback 分布
