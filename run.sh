#!/bin/sh
# Start the API and the Streamlit frontend. Ctrl+C stops both.
cd "$(dirname "$0")" || exit 1
API_PORT="${API_PORT:-8010}"
export API_URL="http://127.0.0.1:$API_PORT"

.venv/bin/python -m uvicorn backend.main:app --port "$API_PORT" &
api=$!
trap 'kill "$api" 2>/dev/null' EXIT
trap 'exit 130' INT TERM

.venv/bin/python -m streamlit run frontend/app.py
