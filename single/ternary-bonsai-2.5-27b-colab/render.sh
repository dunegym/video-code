#!/usr/bin/env bash
set -euo pipefail
PYTHON="E:/Runtime/anaconda/envs/video/python.exe"
for S in S0_Intro S1_Setup S2_Packings S3_Params S4_VRAM S5_MTP S6_Quality S7_Outro; do
  echo "=== Rendering $S ==="
  "$PYTHON" -m manim -qh --fps 30 scenes.py "$S"
done
