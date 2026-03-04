#!/usr/bin/env bash
# shellcheck disable=SC1091
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_PORT="${EUMYO_API_PORT:-8000}"
WEB_PORT="${EUMYO_WEB_PORT:-3000}"

if [[ -f "$ROOT_DIR/.env" ]]; then
  # shellcheck disable=SC1091
  set -a
  source "$ROOT_DIR/.env"
  set +a
fi

# Local default credentials for MVP testing when .env is missing.
EUMYO_AUTH_DISABLED="${EUMYO_AUTH_DISABLED:-0}"
EUMYO_API_TOKENS="${EUMYO_API_TOKENS:-admin-token:admin,reviewer-token:reviewer}"
export EUMYO_AUTH_DISABLED EUMYO_API_TOKENS

if [[ -f "$ROOT_DIR/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.venv/bin/activate"
fi

if [[ ! -d "$ROOT_DIR/frontend/node_modules" ]]; then
  echo "Installing frontend dependencies..."
  (cd "$ROOT_DIR/frontend" && npm install)
fi

cleanup() {
  if [[ -n "${API_PID:-}" ]]; then
    kill "$API_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${WEB_PID:-}" ]]; then
    kill "$WEB_PID" >/dev/null 2>&1 || true
  fi
}

trap cleanup EXIT INT TERM

echo "Starting API on http://localhost:${API_PORT}"
(
  cd "$ROOT_DIR"
  uvicorn eumyo_api.main:app --reload --host 0.0.0.0 --port "$API_PORT"
) &
API_PID=$!

echo "Starting frontend on http://localhost:${WEB_PORT}"
(
  cd "$ROOT_DIR/frontend"
  EUMYO_API_BASE_URL="${EUMYO_API_BASE_URL:-http://localhost:${API_PORT}/api/v1}" npm run dev -- --port "$WEB_PORT"
) &
WEB_PID=$!

while kill -0 "$API_PID" >/dev/null 2>&1 && kill -0 "$WEB_PID" >/dev/null 2>&1; do
  sleep 1
done

if ! kill -0 "$API_PID" >/dev/null 2>&1; then
  wait "$API_PID"
else
  wait "$WEB_PID"
fi
