# JobRadar Insights Overview (v7)

## 目标
在不改 backend contract 的前提下，前端新增一层可复盘的 insights/activity 体验，突出“系统最近做了什么、推荐如何变化、哪里需要回看”。

## 已落地 UI
- `Dashboard` 新增 `Insights & Activity Overview` 区块：
  - recent imports / extractions / scorings
  - class distribution snapshot
  - material changes（label / best resume / sponsor status）
  - funnel summary（tracked / decision-ready / applied / interview / offer）
  - feedback outcomes summary（近期反馈结果聚合）
  - recent activity timeline（import / scoring / decision_change / notification / feedback）

## 数据接入方式
- 新增资源：`getInsightsOverviewResource()`
- adapter：`apps/web/lib/adapters/insights.ts`
- 优先探测的 read-model endpoints：
  - `/insights/overview`
  - `/insights/summary`
  - `/analytics/summary`
  - `/events/summary`
- 反馈摘要补充探测：
  - `/feedback/summary`
  - `/feedback/outcomes/summary`
  - `/insights/feedback-summary`

## fallback 语义
- 若 insights 端点不可用：
  - 保留 dashboard 其他决策区块正常工作
  - insights 区块显示 placeholder 状态说明
  - 部分计数由通知/反馈端点推导（若可用）
- 若 read model 仅返回部分字段：
  - 允许局部 `Pending` / placeholder，不伪装成完整真实数据

## 当前依赖后端稳定的字段
- `recent_imports` / `recent_extractions` / `recent_scorings`
- `class_distribution.*`
- `material_changes.*`
- `funnel.*`
- `activity[]`
- `feedback_summary.{totals,recent,window}`

## 可继续扩展方向
- 增加按天/周窗口切换
- 增加 class 迁移趋势小图（不引入重 BI）
- 增加 sponsor-risk drift 的轻量趋势标识
