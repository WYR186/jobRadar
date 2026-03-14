# Verification Support Guide

Updated: 2026-03-13

## Goal
Provide fast, repeatable verification commands for demo and integration triage.

## 1) Baseline Smoke
```bash
scripts/smoke/full_smoke.sh
```
Covers live endpoints: health, jobs import/list/detail, resumes upload/list/detail, preferences get/patch.

## 2) E2E Demo Smoke (Placeholder-Aware)
```bash
scripts/smoke/e2e_demo_smoke.sh
```
- Validates all currently live paths.
- Reports extraction/score/notification/feedback as warnings if endpoints are not configured.

### Optional endpoint probes
If your mainline branch already exposes extra endpoints, pass paths via env vars:
```bash
EXTRACTION_GET_PATH="/extractions/{job_id}" \
SCORE_GET_PATH="/scores/{job_id}" \
NOTIFICATION_LIST_PATH="/notifications/digest" \
FEEDBACK_POST_PATH="/feedback" \
scripts/smoke/e2e_demo_smoke.sh
```

## 3) Response Shape Probe
Use quick shape checks during adapter mismatch triage:
```bash
scripts/smoke/response_shape_probe.sh http://localhost:8000/health status service version
scripts/smoke/response_shape_probe.sh http://localhost:8000/preferences user_id target_job_types notification_channels
```

## 4) Demo Walkthrough Entry
```bash
scripts/demo/e2e_walkthrough.sh
```
This runs smoke first, then prints the docs/assets to continue the narrative demo.
