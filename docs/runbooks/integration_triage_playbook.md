# Integration Triage Playbook

Updated: 2026-03-13

## How to Use
1. Pick the matching symptom section.
2. Run checks in order.
3. Record findings with `docs/runbooks/triage_issue_template.md`.
4. Escalate to mainline owners only after reproducing with commands.

## 1) API 起不来
### Symptoms
- `curl http://localhost:8000/health` 连接失败
- API container repeatedly restarting

### Quick Checks
```bash
docker compose ps
curl -sS http://localhost:8000/health
```

### Likely Causes
- API process未启动
- 端口冲突
- `.env` 配置无效

### Actions
```bash
docker compose up api
# or local
uvicorn apps.api.main:app --reload
```

## 2) DB 迁移问题
### Symptoms
- API 启动时报表不存在/列不存在
- import/upload 请求返回 500

### Quick Checks
```bash
alembic current
alembic upgrade head
```

### Docker Path
```bash
docker compose --profile migrate run migrate
```

### Actions
- 确认 `DATABASE_URL` 指向当前实例。
- 迁移成功后重启 API。

## 3) Endpoint 返回 Shape 不对
### Symptoms
- 前端 adapter 报字段缺失
- smoke 脚本提示 missing fields

### Quick Checks
```bash
curl -sS http://localhost:8000/jobs?limit=1&offset=0
curl -sS http://localhost:8000/preferences
curl -sS http://localhost:8000/resumes
```

### Actions
- 对照 `docs/architecture/api_contract_overview.md`。
- 对照 `examples/snapshots/` 的响应样例。
- 记录具体缺失字段和接口路径后再提集成问题。

## 4) Extraction / Score 没结果
### Symptoms
- `has_extraction=false` 持续不变
- 无 score/class 可显示

### Current Branch Reality
- extraction/score REST endpoint 当前未暴露。
- worker task 名称存在，但实现是 placeholder。

### Quick Checks
```bash
# extraction task (placeholder)
celery -A apps.worker.main.celery_app call ingestion.extract_job --args='["<job_id>"]'

# score task (placeholder)
celery -A apps.worker.main.celery_app call scoring.score_job --args='["<job_id>", "default"]'
```

### Actions
- 不把该问题描述为“线上 bug”，先标注为“主线功能未落地/未暴露”。
- 若主线已实现，补充实际 endpoint 与响应证据。

## 5) Digest 为空
### Symptoms
- 预期有通知，但展示为空

### Current Branch Reality
- 无 notification/digest API 路由。

### Alternate Verification
```bash
docker compose exec db psql -U jobradar -d jobradar \
  -c "SELECT job_id,channel,title,total_score,created_at FROM notifications ORDER BY created_at DESC LIMIT 10;"
```

### Actions
- 若表也为空，先检查 score 触发链。
- 若表有数据但前端无展示，定位 adapter/API contract mismatch。

## 6) Feedback 写入失败
### Symptoms
- 点击反馈后无状态变化/报错

### Current Branch Reality
- feedback REST endpoint 当前未暴露。

### Alternate Verification
```bash
docker compose exec db psql -U jobradar -d jobradar \
  -c "SELECT job_id,user_id,action,resume_used,created_at FROM feedback_events ORDER BY created_at DESC LIMIT 10;"
```

### Actions
- 若无 write path，作为已知缺口记录，不应在 demo 中伪装为完成。

## 7) Frontend 无数据 / Adapter Mismatch
### Symptoms
- 页面空白或字段显示 `undefined`
- 控制台提示 key not found / parsing error

### Quick Checks
- API 直接返回是否正常（curl）
- 前端 adapter 映射字段是否存在 fallback

### Actions
- 使用 `docs/release/frontend_readiness_checklist.md` 逐项排查。
- 同步记录：接口路径、响应 JSON、前端报错位置。
