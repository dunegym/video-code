"""成片抽帧复核：从最终成片按等间隔抽 9 帧拼 3x3 预览图到 build_chk_final/。"""
import os, subprocess
from PIL import Image

NAME = "ternary_bonsai_2_5_27b_colab_l4.mp4"
os.makedirs("build_chk_final", exist_ok=True)
dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", NAME], text=True
).strip())
imgs = []
for i in range(9):
    t = dur * (i + 0.5) / 9.0
    fp = f"build_chk_final/f{i}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", NAME, "-frames:v", "1", fp], check=True)
    imgs.append(Image.open(fp).resize((640, 360), Image.LANCZOS))
grid = Image.new("RGB", (1920, 1080))
for i, im in enumerate(imgs):
    grid.paste(im, ((i % 3) * 640, (i // 3) * 360))
grid.save("build_chk_final/final_grid.png")
print("final grid saved, dur=", round(dur, 2))
