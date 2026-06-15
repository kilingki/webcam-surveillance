#!/usr/bin/env bash
set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PY="$APP_DIR/.venv/bin/python"

cd "$APP_DIR"

exec "$VENV_PY" -m uvicorn app:app --host 0.0.0.0 --port 8000