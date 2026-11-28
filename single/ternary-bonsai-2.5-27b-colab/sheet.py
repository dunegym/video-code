"""逐场景抽帧检查工具：每个场景抽 3 帧拼图到 build_chk/。"""
import json, os, subprocess
from PIL import Image
from script import ORDER

tm = json.load(open("timing.json", encoding="utf-8"))
os.makedirs("build_chk", exist_ok=True)
for s in ORDER:
    mp4 = f"media/videos/scenes/1080p30/{s}.mp4"
    if not os.path.exists(mp4):
        continue
    d = tm[s]["total"]
    ts_list = [max(0.5, d * 0.18), d * 0.52, max(0.5, d - 0.8)]
    imgs = []
    for i, t in enumerate(ts_list):
        fp = f"build_chk/{s}_{i}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", fp], check=True)
        imgs.append(Image.open(fp).resize((640, 360), Image.LANCZOS))
    sheet = Image.new("RGB", (1920, 360))
    for i, im in enumerate(imgs):
        sheet.paste(im, (i * 640, 0))
    sheet.save(f"build_chk/sheet_{s}.png")
    print("checked", s)
