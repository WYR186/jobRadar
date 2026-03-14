# Future-Ready Frontend Boundaries（v8）

## 为什么要加这个层
v8 需要更清楚地区分：
- 现在已经支持的能力
- 已做前端准备、等待后端稳定的能力
- 当前明确不支持的能力

目标是“可演进产品表达”，不是“假装 SaaS 已完成”。

## 已落地位置
- `Preferences` 页面新增 `Future-Ready Frontend Boundaries` 面板
- `Archive` 页面同步展示边界与 readiness 信息

## 数据来源与结构
- 资源函数：`getFrontendBoundaryResource()`
- adapter：`adaptFrontendBoundaryFromApi(...)`
- 典型字段：
  - `ownership_mode`
  - `export_support`
  - `archive_support`
  - `current_scope[]`
  - `future_ready[]`
  - `not_supported[]`
  - `feature_flags{}`

## 文案与状态策略
- `current scope`：当前已支持并可稳定演示
- `future-ready`：前端结构已预留，依赖后端进一步稳定
- `not supported`：明确声明不在当前阶段
- feature flags：显示 on/off，避免“看起来可用但实际未启用”

## Personal-first honesty
- ownership 默认 `personal-first`
- 不引入 auth/org/billing 伪入口
- 不把 future-ready 文案写成“已上线”

## 后续建议
- 增加 boundary 文案版本号（便于 release note 对齐）
- 在 README/demo 脚本中复用这套边界说明，保持口径一致
