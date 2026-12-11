#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY="/e/Runtime/anaconda/envs/video/python.exe"
SCENES=(S0_Intro P5a P5b P5c P4a P4b P4c P3a P3b P3c P2a P2b P2c P1a P1b P1c S6_Outro)
for s in "${SCENES[@]}"; do
  echo "=== Rendering $s ==="
  "$PY" -m manim -qh --fps 30 --media_dir media_repos scenes_repos.py "$s"
  "$PY" peek.py "$s"
done
