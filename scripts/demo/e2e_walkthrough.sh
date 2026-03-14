#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
SEED_DIR="${SEED_DIR:-examples/seed}"

echo "== JobRadar E2E Demo Walkthrough =="
echo "Base URL: ${BASE_URL}"
echo

echo "[1/2] Running live + placeholder-aware smoke..."
BASE_URL="${BASE_URL}" SEED_DIR="${SEED_DIR}" scripts/smoke/e2e_demo_smoke.sh

echo
echo "[2/2] Manual walkthrough references"
echo "- E2E guide: docs/demo/e2e_demo_flow.md"
echo "- Walkthrough notes: docs/demo/demo_walkthrough_notes.md"
echo "- Workflow YAML: examples/seed/workflows/e2e_demo_sequence.yaml"
echo "- Snapshots: examples/snapshots/"
