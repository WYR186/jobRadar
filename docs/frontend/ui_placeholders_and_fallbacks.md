# UI Placeholders And Fallbacks

## 设计原则
1. 诚实：未完成字段明确标注，不伪装为真实结果。  
2. 连续性：后端部分不可用时，UI 仍可完整浏览主流程。  
3. 可追踪：页面明确显示数据来源（real-api / mock-fallback / mock-forced）。  

## 统一状态组件
- `StateNotice` 用于展示：
  - loading context
  - empty state
  - error state
  - placeholder / partial state
  - success feedback

## 当前 fallback 行为

### Jobs / Job Detail
- 优先 real API；失败时可回退 mock（受 `NEXT_PUBLIC_ALLOW_MOCK_FALLBACK` 控制）。
- 可能 placeholder 的区块：
  - class label
  - overall score
  - best resume
  - sponsor evidence spans
  - score breakdown
  - notification history

### Notifications / Digest
- 优先读取 notifications + digest endpoints。
- 当 digest 不可用时：
  - 可从 alerts 构建临时 digest 视图（若 alerts 可用）
  - 若 alerts/digest 都不可用，进入 mock fallback（配置允许时）
- 可能 placeholder 的区块：
  - digest item sponsor status
  - digest item best resume
  - top reasons（若后端未提供）

### Feedback Actions
- read: `GET /feedback?job_id=...`
- write 优先：`POST /feedback/{job_id}/feedback`
- 若写接口不可用但允许 fallback：
  - UI 仍记录本地 fallback 事件并提示来源

### Resumes
- `/resumes` 目前不一定包含 skills/target roles/experience 等扩展字段
- UI 会在卡片内显示 completeness note，而不是假装数据完整

## 数据源标识规则
- `real-api`: 真实后端数据
- `mock-fallback`: 真实接口失败后回退 mock
- `mock-forced`: 环境变量强制 mock

## 仍依赖后端进一步稳定的字段
- notifications item:
  - `sponsorship_status`
  - `recommended_resume`
  - `key_reasons`
- digest history 稳定返回结构（多周期）
- decision route score 的一致格式（用于更稳定的 resume alternatives 说明）

## 面向下一阶段的前端可封闭任务
1. 为 Job Detail 增加“可折叠元数据区”和“演示模式布局”。  
2. 为 Dashboard 增加轻量 funnel 统计（基于 feedback actions 聚合）。  
3. 为 Notifications 增加 channel/state 过滤器（不引入重型状态管理）。  
