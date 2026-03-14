# JobRadar Final UI Overview

## 目标
本阶段目标是把前端从“功能可用”提升为“可演示、可截图、可放作品集”的状态，同时保持 contract-driven 与 fallback honesty。

核心价值主线：
1. sponsor risk
2. class label（Qualified / Stretch / Low Chance）
3. best resume
4. explanations / top reasons
5. red flags
6. digest / alerts
7. feedback actions

## 本阶段完成的 UI 抛光

### 1) Dashboard 信息层级重构
- 首页改为 `Decision Command Center` 结构：
  - KPI 区：Qualified / Stretch / Sponsor-sensitive / Action Needed
  - Action Needed Queue（可直接跳转详情 + 反馈）
  - Sponsor-Sensitive Highlights（高风险聚焦）
  - Latest Digest Preview + Recent Alerts（通知闭环）
- 首页不再是简单卡片堆叠，改为“决策优先 + 行动优先”分栏。

### 2) Job Detail 旗舰页化
- 顶部 Hero：决策等级、赞助风险、最佳简历、分数和快速动作（Open Posting / Add Feedback）
- 中部双栏：
  - 左栏：Sponsor Evidence、Score Breakdown、Reasons/Weak/Missing、Skills
  - 右栏：Resume Recommendation、Red Flags、Notification Context、Feedback Actions
- 底部：Realism Notes、Extraction/Decision Metadata、Raw Notes
- placeholder 统一改为专业提示，不再像“缺字段 bug”。

### 3) 全站状态体验统一
- 新增 `StateNotice` 组件，统一处理：
  - loading 提示
  - empty
  - error
  - placeholder / partial
  - success
- 主要页面统一采用相同语气和视觉：
  - `/`
  - `/jobs`
  - `/jobs/[id]`
  - `/notifications`
  - `/resumes`
  - `/preferences`

### 4) Adapter 层一致性清理
- 新增 `apps/web/lib/adapters/copy.ts`，集中管理 adapter fallback/placeholder 文案。
- `jobs.ts` / `resumes.ts` 统一引用该文案，减少散落字符串和语义漂移。
- 组件仍只消费 view model，不直接耦合 backend payload 细节。

### 5) Demo / 截图友好增强
- 顶栏按路由显示页面标题，截图时可直接表达页面语义。
- 关键区块标题更明确（Decision Narrative / Notification Context / Sponsor-Sensitive Highlights）。
- 全局 spacing、状态提示、CTA 区块更一致。

## 仍然坚持的边界
- 未改 backend route / service / schema。
- 未引入复杂状态机和重型设计系统改造。
- 未伪造后端未提供字段：缺失字段一律走 placeholder/fallback 显示。
