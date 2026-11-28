"""将 raw_av 下的组织头像标准化为 256x256 PNG，保存到 assets/proc/av_<key>.png。"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "assets" / "raw_av"
PROC = ROOT / "assets" / "proc"
PROC.mkdir(parents=True, exist_ok=True)

KEYS = ["sulphur", "bonsai", "inworld", "ocria", "nemotron"]
for k in KEYS:
    src = RAW / f"{k}.png"
    if not src.exists():
        raise SystemExit(f"missing {src}")
    im = Image.open(src).convert("RGBA")
    side = max(im.size)
    # Detect light-colored transparent logos (e.g. Inworld white logo) and composite on dark panel
    px = [p for p in im.getdata() if p[3] > 32]
    avg_lum = sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b, _ in px) / max(len(px), 1)
    bg = (22, 27, 34, 255) if avg_lum > 200 else (255, 255, 255, 255)
    canvas = Image.new("RGBA", (side, side), bg)
    canvas.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    out = canvas.resize((256, 256), Image.LANCZOS).convert("RGB")
    out.save(PROC / f"av_{k}.png")
    print("ok", PROC / f"av_{k}.png", out.size)
