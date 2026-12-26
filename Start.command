#!/bin/bash
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import fastapi, uvicorn' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements.txt
fi
(sleep 2; open http://127.0.0.1:8000) &
exec .venv/bin/python server.py
