#!/usr/bin/env bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
if [ ! -f "$HERE/.gemini_local.env" ] && [ -f "$HERE/.gemini_local.env.example" ]; then
  cp "$HERE/.gemini_local.env.example" "$HERE/.gemini_local.env"
fi
python -c "import flask, requests" 2>/dev/null || pip install -q flask requests
exec python "$HERE/run_auto.py"
