# Job History / Change Views (v7)

## 目标
在 Job Detail 中补齐“历史对比视角”，让用户能直接看到 recommendation 是否发生变化，以及变化发生在什么时候。

## 已落地 UI
- `Job Detail` 新增 `History & Change View` 面板，展示：
  - latest vs previous class label
  - latest vs previous best resume
  - latest vs previous overall score
  - recent processing timestamps（extraction/scoring/decision）
  - important status changes
  - history timeline（轻量事件流）

## 数据接入方式
- Job Detail 资源在加载时额外探测 history endpoints：
  - `/jobs/{id}/history`
  - `/jobs/{id}/changes`
  - `/jobs/{id}/activity`
- adapter：`adaptJobHistoryFromApi(...)`（`apps/web/lib/adapters/insights.ts`）
- 组件不直接消费后端 payload，统一走 `JobHistoryVM`

## latest vs previous 语义
- `latest`：当前页面展示的最新决策状态
- `previous`：上一个可追踪版本
- `changed`：后端显式字段优先；缺失时前端根据 latest/previous 比较推断
- `changed_at`：后端给出时使用；缺失时显示 `N/A`

## fallback 策略
- 若 history endpoint 不可用：
  - 使用当前 detail 数据作为 latest
  - previous/changed 进入 placeholder 语义
  - timeline 可回退到 feedback history 事件（若存在）
- 明确显示 `placeholder` 提示，不伪装为真实历史数据

## 当前依赖后端稳定的字段
- `label.{latest,previous,changed,changed_at}`
- `best_resume.{latest,previous,changed,changed_at}`
- `overall_score.{latest,previous,changed,changed_at}`
- `latest_extraction_at` / `latest_scoring_at` / `latest_decision_at`
- `important_status_changes[]`
- `timeline[]`

## 后续可扩展
- 增加按阶段筛选 timeline（processing / notification / feedback）
- 增加 sponsor evidence 变化摘要（新增/移除信号数）
