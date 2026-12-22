#!/usr/bin/env bash
# Thin wrapper so the serving commands read naturally: scripts/serve.sh start qwen35-4b
set -euo pipefail
cd "$(dirname "$0")/.."
PY=".venv/bin/python"; [ -x "$PY" ] || PY="python3"
exec "$PY" scripts/serve.py "$@"
