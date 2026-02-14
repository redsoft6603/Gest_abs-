#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "[1/4] Running Python unit tests..."
python -m unittest discover -s tests -v

echo "[2/4] Running Python compile check..."
python -m compileall auth_service attendance_service reporting_service notification_service gateway_service simulate_excel_input.py

if ! command -v docker >/dev/null 2>&1; then
  echo "[3/4] Docker not found. Skipping docker compose integration test."
  echo "Done (partial checks only)."
  exit 0
fi

COMPOSE_CMD="docker compose"
if ! docker compose version >/dev/null 2>&1; then
  if command -v docker-compose >/dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
  else
    echo "[3/4] Neither 'docker compose' nor 'docker-compose' is available."
    echo "Done (unit checks only)."
    exit 0
  fi
fi

echo "[3/4] Starting Docker Compose stack..."
$COMPOSE_CMD up --build -d

cleanup() {
  echo "[cleanup] Stopping Docker Compose stack..."
  $COMPOSE_CMD down -v || true
}
trap cleanup EXIT

echo "[4/4] Running end-to-end simulation..."
python simulate_excel_input.py > /tmp/orchestration_output.json

if rg -q '"status": "completed"' /tmp/orchestration_output.json; then
  echo "E2E simulation succeeded."
else
  echo "E2E simulation failed: expected 'status: completed' not found."
  cat /tmp/orchestration_output.json
  exit 1
fi

echo "All checks passed."
