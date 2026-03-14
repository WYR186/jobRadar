# JobRadar Demo-Ready Pages

## Demo 推荐顺序

1. `/` Decision Command Center  
2. `/jobs` Decision Jobs List  
3. `/jobs/[id]` Job Decision Detail（旗舰页）  
4. `/notifications` Notifications & Digest Center  
5. `/preferences`（说明可配置通知阈值和风险偏好）  
6. `/resumes`（说明多简历路由场景）  

## 每页演示重点

### `/` Dashboard
- 看点：
  - Action Needed Queue
  - Sponsor-Sensitive Highlights
  - Latest Digest + Recent Alerts
- 讲解关键词：
  - “不是职位聚合，而是决策与动作优先”
  - “系统把高价值与高风险同时可视化”

### `/jobs`
- 看点：
  - 决策化列表（class label / score / best resume / sponsor / reasons / red flags）
  - 筛选器 + 快速跳转反馈
- 讲解关键词：
  - “列表直接服务投递优先级，而不是仅浏览”

### `/jobs/[id]`（旗舰页）
- 看点：
  - Decision Hero
  - Sponsor Evidence
  - Score Breakdown
  - Resume Recommendation
  - Feedback Actions
  - Notification Context
- 讲解关键词：
  - “一页完成：为什么投、用哪份简历、风险在哪、下一步动作是什么”

### `/notifications`
- 看点：
  - 最新 digest
  - recent alerts
  - digest history
- 讲解关键词：
  - “结果不止展示，还能形成消息闭环”

### `/preferences`
- 看点：
  - 阈值 + 通知模式 + 风险偏好
- 讲解关键词：
  - “策略可配置，不同用户可有不同风险容忍”

### `/resumes`
- 看点：
  - 多简历类型管理（SWE/ML/Data/Systems）
  - 为 route recommendation 做准备

## 最适合截图的区块

1. Dashboard 的 `Decision Command Center` + `Action Needed Queue`  
2. Job Detail 的 Hero + Sponsor Evidence + Score Breakdown（同屏）  
3. Job Detail 的 Resume Recommendation + Feedback Actions（同屏）  
4. Notifications 的 Latest Digest + Recent Alerts（同屏）  

## 演示时需要提前说明
- 数据源条（DataStatusBanner）会明确指出 real-api / mock-fallback / mock-forced。
- placeholder 提示是有意设计，用于诚实表达 contract 到位程度，不是 UI 异常。
