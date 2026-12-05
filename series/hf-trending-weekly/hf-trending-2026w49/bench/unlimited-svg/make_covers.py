#!/usr/bin/env python3
"""Unlimited-SVG 实测三尺寸封面生成器。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, BLUE, GREEN, TEAL = "#E6EDF3", "#8B949E", "#FFD21E", "#2F81F7", "#3FB950", "#39C5CF"
AV = "../../assets/proc/av_svg.png"

_fc = {}
def F(sz, bold=True, mono=False):
    k = (sz, bold, mono)
    if k not in _fc:
        path = (r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf") if mono else (r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc")
        _fc[k] = ImageFont.truetype(path, sz) if mono else ImageFont.truetype(path, sz, index=0)
    return _fc[k]

def make_canvas(W, H):
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((-W * .15, -H * .35, W * .60, H * .55), fill="#10303A")
    g.ellipse((W * .60, -H * .25, W * 1.15, H * .50), fill="#13294B")
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(180)), 0.9)
    d = ImageDraw.Draw(img)
    for x in range(40, W, 48):
        for y in range(40, int(H * 0.5), 48):
            d.point((x, y), fill="#1B222C")
    return img, d

def paste_av(img, d, path, x, y, size, r=28):
    av = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    bg = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    bg.alpha_composite(av)
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=r, fill=255)
    img.paste(bg.convert("RGB"), (x, y), m)
    d.rounded_rectangle((x - 3, y - 3, x + size + 2, y + size + 2), radius=r + 2, outline=YELLOW, width=4)

def draw_pill(d, x, y, text, sz, outline=YELLOW, fg=YELLOW):
    f = F(sz)
    b = d.textbbox((0, 0), text, font=f)
    w, h = b[2] - b[0], round(sz * 1.9)
    d.rounded_rectangle((x, y, x + w + round(sz * 1.7), y + h), radius=h // 2, fill=PANEL, outline=outline, width=3)
    d.text((x + round(sz * 0.85), y + h // 2), text, font=f, fill=fg, anchor="lm")
    return w + round(sz * 1.7)

def build_wide(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 96 if W >= 1800 else 72
    pw = draw_pill(d, X0, 66, "2026-12-05 · NVIDIA L4 实测", 32, YELLOW, YELLOW)
    draw_pill(d, X0 + pw + 22, 66, "HF 本周热榜 #3", 32, TEAL, TEAL)
    av_sz = 180 if W >= 1800 else 150
    paste_av(img, d, AV, W - X0 - av_sz, 72, av_sz, 32)
    d.text((X0, 166), "Unlimited-SVG", font=F(108 if W >= 1800 else 86), fill=FG, anchor="la")
    d.text((X0, 296 if W >= 1800 else 274), "8GB 能跑 2048 图转矢量？", font=F(68 if W >= 1800 else 54), fill=YELLOW, anchor="la")
    d.text((X0, 396 if W >= 1800 else 362), "0.5B 激活 MoE × 1024/2048 显存红线 × 三类图像与温度全实测", font=F(34 if W >= 1800 else 27, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("1024² 实测峰值", "7.20", "GiB · 8GB 显卡稳跑", GREEN),
        ("2048² 实测峰值", "13.38", "GiB · 需 16GB 显存", YELLOW),
        ("BF16 解码速率", "24.3", "tok/s · 10 秒出图表", TEAL),
        ("XML 严格校验", "100%", "6/6 组有效可编辑", BLUE),
    ]
    gap = 24
    cw = (W - 2 * X0 - 3 * gap) // 4
    ch, y0 = 290, H - 380
    for i, (lab, val, sub, acc) in enumerate(cards):
        cx = X0 + i * (cw + gap)
        d.rounded_rectangle((cx, y0, cx + cw, y0 + ch), radius=22, fill=PANEL, outline=acc, width=4)
        d.text((cx + 24, y0 + 28), lab, font=F(26 if W >= 1800 else 22, bold=False), fill=MUTED, anchor="la")
        d.text((cx + 24, y0 + 96), val, font=F(74 if W >= 1800 else 60, mono=True), fill=acc, anchor="la")
        d.text((cx + 24, y0 + ch - 30), sub, font=F(24 if W >= 1800 else 20, bold=False), fill=FG, anchor="ls")
    img.save(out_name)

def build_tall(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 72
    draw_pill(d, X0, 68, "2026-12-05 · NVIDIA L4 实测", 30, YELLOW, YELLOW)
    paste_av(img, d, AV, W - X0 - 150, 64, 150, 28)
    d.text((X0, 178), "Unlimited-SVG", font=F(88), fill=FG, anchor="la")
    d.text((X0, 282), "图转矢量显存实测", font=F(72), fill=YELLOW, anchor="la")
    d.text((X0, 392), "6.69 GB · 0.5B 激活 MoE · MIT 开源", font=F(32, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("1024×1024 峰值显存", "7.20 GiB", "8GB 消费级显卡可离线部署", GREEN),
        ("2048×2048 官方默认", "13.38 GiB", "越过 12GB 红线 · 需 16GB 卡", YELLOW),
        ("图表 / 风景出图耗时", "~10.0 秒", "23–24.3 tok/s 稳定解码", TEAL),
        ("架构图 2048 vs 1024", "快 1.79×", "498 vs 730 tokens 更精炼", BLUE),
    ]
    y0, ch, gap = 490, 195, 26
    for i, (lab, val, sub, acc) in enumerate(cards):
        cy = y0 + i * (ch + gap)
        d.rounded_rectangle((X0, cy, W - X0, cy + ch), radius=22, fill=PANEL, outline=acc, width=4)
        d.text((X0 + 30, cy + 26), lab, font=F(28, bold=False), fill=MUTED, anchor="la")
        d.text((X0 + 30, cy + 78), val, font=F(56, mono=True), fill=acc, anchor="la")
        d.text((W - X0 - 30, cy + ch - 28), sub, font=F(26, bold=False), fill=FG, anchor="rs")
    img.save(out_name)

if __name__ == "__main__":
    build_wide(1920, 1080, "cover.png")
    build_wide(1440, 1080, "cover_4x3.png")
    build_tall(1080, 1440, "cover_3x4.png")
    print("wrote cover.png, cover_4x3.png, cover_3x4.png")
