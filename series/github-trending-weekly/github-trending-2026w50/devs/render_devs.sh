#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY="/e/Runtime/anaconda/envs/video/python.exe"
SCENES=(S0_Intro D5a D5b D5c D4a D4b D4c D3a D3b D3c D2a D2b D2c D1a D1b D1c S6_Outro)
for s in "${SCENES[@]}"; do
  echo "=== Rendering $s ==="
  "$PY" -m manim -qh --fps 30 --media_dir media_devs scenes_devs.py "$s"
  "$PY" peek.py "$s"
done
