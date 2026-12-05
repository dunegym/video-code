#!/usr/bin/env python3
"""Qwen4-35B-A3B 实测三尺寸封面生成器（16:9 / 4:3 / 3:4）。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, BLUE, GREEN, PURPLE = "#E6EDF3", "#8B949E", "#FFD21E", "#2F81F7", "#3FB950", "#A371F7"
AV = "../../assets/proc/av_qwen4.png"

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
    g.ellipse((-W * .15, -H * .35, W * .60, H * .55), fill="#13294B")
    g.ellipse((W * .60, -H * .25, W * 1.15, H * .50), fill="#241B3D")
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
    w = b[2] - b[0]
    h = round(sz * 1.9)
    d.rounded_rectangle((x, y, x + w + round(sz * 1.7), y + h), radius=h // 2, fill=PANEL, outline=outline, width=3)
    d.text((x + round(sz * 0.85), y + h // 2), text, font=f, fill=fg, anchor="lm")
    return w + round(sz * 1.7)

def build_wide(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 96 if W >= 1800 else 72
    pw = draw_pill(d, X0, 66, "2026-12-05 · NVIDIA L4 实测", 32, YELLOW, YELLOW)
    draw_pill(d, X0 + pw + 22, 66, "HF 本周热榜 #1", 32, BLUE, BLUE)
    av_sz = 180 if W >= 1800 else 150
    paste_av(img, d, AV, W - X0 - av_sz, 72, av_sz, 32)
    d.text((X0, 166), "Qwen4-35B-A3B", font=F(108 if W >= 1800 else 86), fill=FG, anchor="la")
    d.text((X0, 296 if W >= 1800 else 274), "12–16GB 显卡跑满 128K 实测", font=F(68 if W >= 1800 else 54), fill=YELLOW, anchor="la")
    d.text((X0, 396 if W >= 1800 else 362), "三档量化内核坑 × 128K 混合注意衰减 × 显存红线 × MTP 投机解码", font=F(34 if W >= 1800 else 27, bold=False), fill=MUTED, anchor="la")

    cards = [
        ("IQ2_XXS 峰值解码", "71.2", "tok/s · 预填充 2,440", GREEN),
        ("128K + MTP 显存", "15.32", "GiB · 稳压 16GB 单卡", YELLOW),
        ("满载 128K 解码", "29.5", "tok/s · 混合注意流畅", BLUE),
        ("MTP 工具调用", "2.60×", "提速 · 12GB 压进 10.9G", PURPLE),
    ]
    gap = 24
    cw = (W - 2 * X0 - 3 * gap) // 4
    ch = 290
    y0 = H - ch - 90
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
    d.text((X0, 178), "Qwen4-35B-A3B", font=F(88), fill=FG, anchor="la")
    d.text((X0, 282), "128K 消费卡实测", font=F(72), fill=YELLOW, anchor="la")
    d.text((X0, 392), "三档 GGUF · 混合稀疏注意 · MTP 投机加速", font=F(32, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("UD-IQ2_XXS 解码 / 预填充", "71.2 / 2440", "tok/s · 命中高速 CUDA 内核", GREEN),
        ("128K + MTP 实测显存", "15.32 GiB", "16GB 稳跑 · IQ1_S 仅 10.88 GiB", YELLOW),
        ("满载 128K 上下文解码", "29.54 tok/s", "3×DeltaNet + 1×稀疏注意", BLUE),
        ("MTP 投机加速 (n_max=3)", "2.60× 提速", "工具调用 14.4 → 37.4 tok/s", PURPLE),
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
