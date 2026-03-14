#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
SEED_DIR="${SEED_DIR:-examples/seed}"

echo "== Final Rehearsal Start =="
echo "Base URL: ${BASE_URL}"

echo
"scripts/smoke/health_check.sh"

echo
BASE_URL="${BASE_URL}" SEED_DIR="${SEED_DIR}" "scripts/smoke/e2e_demo_smoke.sh"

echo
"scripts/smoke/response_shape_probe.sh" "${BASE_URL}/health" status service version

echo
echo "Rehearsal docs:"
echo "- docs/demo/final_demo_rehearsal_guide.md"
echo "- docs/runbooks/final_demo_day_runbook.md"
echo "- docs/release/demo_launch_checklist.md"
echo "- docs/release/final_acceptance_checklist.md"
