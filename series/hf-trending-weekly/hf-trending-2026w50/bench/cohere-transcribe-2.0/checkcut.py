"""对 Cohere Transcribe 2.0 实测成片逐场景抽帧复核"""
import json, os, subprocess
from PIL import Image
from script import ORDER

os.makedirs("build_chk_final", exist_ok=True)
tm = json.load(open("timing.json", encoding="utf-8"))
off, shots = 0.0, []
for s in ORDER:
    d = tm[s]["total"]
    for f in (0.2, 0.45, 0.7, 0.95):
        shots.append((s, round(off + d * f, 2)))
    off += d

ims = []
for s, t in shots:
    out = f"build_chk_final/f_{s}_{t}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", "hf_bench_cohere_transcribe_2_w50.mp4", "-frames:v", "1", "-vf", "scale=640:-1", out], check=True)
    ims.append(out)

for k in range(0, len(ims), 8):
    W = Image.new("RGB", (2560, 720))
    for i, p in enumerate(ims[k:k + 8]):
        W.paste(Image.open(p), ((i % 4) * 640, (i // 4) * 360))
    W.save(f"build_chk_final/cut_{k // 8:02d}.png")
print("checked", len(ims), "frames")
