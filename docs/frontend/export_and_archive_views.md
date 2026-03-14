# Export & Archive Views（v8）

## 目标
在 personal-first 前提下，提供可展示、可复盘、可归档说明的轻量视图：
- exported decision summaries
- digest/export snapshots
- feedback history summaries
- archive-friendly decision previews

## 已实现页面与区块
- 新页面：`/archive`
  - Exported Decision Summaries
  - Archive Snapshot Previews
  - Digest Snapshot Archive
  - Feedback History Summary
  - Future-Ready Boundaries（同页联动展示）

## 数据接入（adapter-first）
- 资源函数：`getExportArchiveCenterResource()`
- adapter：`apps/web/lib/adapters/archive.ts`
- contract assumptions：`apps/web/lib/types/contracts.ts`
- view models：`apps/web/lib/types/view-models.ts`

## 端点探测策略（real + fallback）
- export：
  - `/exports`
  - `/exports/latest`
  - `/exports/summaries`
- archive：
  - `/archive/decisions`
  - `/archive/jobs`
  - `/archive/snapshots`
- combined（若后端聚合）：
  - `/archive/center`
  - `/exports/archive`
  - `/archive`
- digest / feedback fallback：
  - 复用 notifications + feedback 端点补齐摘要

## 占位与诚实语义
- download URL 缺失时明确提示 `preview-first`
- archive snapshot 缺失时明确提示“等待 v8 foundation”
- digest snapshot 缺失时显示 empty 状态，不伪装
- 支持字段不完整时标记 `partial/fallback`

## 当前范围边界
- 这是“导出与归档预览层”，不是文件管理系统
- 不提供复杂文档浏览器、不做多用户文件权限流
