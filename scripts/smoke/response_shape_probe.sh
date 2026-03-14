#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -lt 2 ]]; then
  echo "Usage: $0 <url> <required_key1> [required_key2 ...]" >&2
  exit 2
fi

URL="$1"
shift
REQUIRED_KEYS=("$@")

resp="$(curl -sS --fail "$URL")"

python3 - "$resp" "${REQUIRED_KEYS[@]}" <<'PY'
import json
import sys

payload = json.loads(sys.argv[1])
required = set(sys.argv[2:])
missing = [k for k in required if k not in payload]

if missing:
    print(f"[FAIL] Missing keys: {missing}")
    sys.exit(1)

print(f"[PASS] Shape OK for keys: {sorted(required)}")
PY
