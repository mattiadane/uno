#!/usr/bin/env bash
set -euo pipefail

trap 'kill 0' EXIT

source .venv/bin/activate

# Avvia il backend senza buffering dell'output
(
  cd backend
  PYTHONUNBUFFERED=1 fastapi dev main.py
) &

# Aspetta 1 secondo così i log iniziali del backend appaiono per primi
sleep 1

# Avvia il frontend
(
  cd frontend
  npm run dev -- --clearScreen false
)