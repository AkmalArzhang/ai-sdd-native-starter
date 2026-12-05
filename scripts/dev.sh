#!/usr/bin/env bash
set -eu

(cd services/backend && exec uv run --frozen uvicorn app.main:create_app --factory --reload --host "${DEV_API_HOST:-127.0.0.1}" --port "${DEV_API_PORT:-8000}" --no-access-log) &
api_pid=$!
(cd apps/web-app && exec "$@" dev) &
web_pid=$!
cleanup() {
  kill "$api_pid" "$web_pid" 2>/dev/null || true
  wait "$api_pid" "$web_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

while kill -0 "$api_pid" 2>/dev/null && kill -0 "$web_pid" 2>/dev/null; do
  sleep 1
done
if ! kill -0 "$api_pid" 2>/dev/null; then
  wait "$api_pid"
else
  wait "$web_pid"
fi
