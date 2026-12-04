#!/bin/bash
cd "$(dirname "$0")"
SC=${@:-S0_Intro D5a D5b D5c D4a D4b D4c D3a D3b D3c D2a D2b D2c D1a D1b D1c S6_Outro}
mkdir -p build/scenes
for S in $SC; do
  manim render -qh --fps 30 -r 1920,1080 --disable_caching -v WARNING --media_dir media_devs scenes_devs.py "$S" > "build/r_$S.log" 2>&1 && echo "ok $S" || { echo "FAIL $S"; tail -n 40 "build/r_$S.log"; exit 1; }
done
