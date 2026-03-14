# History / Archive Navigation（v8）

## 目标
把 history/archive 的入口做得更清晰，让 reviewer/demo 观看时能顺畅理解：
- 最新决策（latest）
- 历史变化（history/change）
- 归档快照（archive snapshot）

## 当前导航改进
- 左侧主导航新增 `Archive`
- `Showcase Flow` 新增第 7 步：Export & Archive Review
- 关键页面新增跳转：
  - Dashboard -> Archive
  - Jobs List -> Archive
  - Job Detail -> Archive
  - Notifications -> Archive

## latest vs archived 语义
- latest：以 jobs list / job detail 为准，可继续更新
- archived：以 archive snapshot 为准，定位为复盘/展示参考
- 页面上明确提示两者边界，避免误解为“同一份实时数据”

## 关联区块
- Job Detail：`History & Change View`
- Archive 页面：`Archive Snapshot Previews` + `Digest Snapshot Archive`
- Dashboard：通过 `Showcase Flow` 和 CTA 连接历史/归档链路

## fallback 行为
- 历史 read-model 不可用：仍保留 latest 视图，history 标记 placeholder
- archive endpoint 不可用：`/archive` 走 mock/fallback 并显示提示
- 保证“能看懂流程”，但不伪装数据完整性
