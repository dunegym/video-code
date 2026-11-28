#!/usr/bin/env python3
"""单期深度实测封面生成器：输出 16:9 (1920x1080) / 4:3 (1440x1080) / 3:4 (1080x1440) 三尺寸暗色科技风封面。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, BLUE, GREEN, PURPLE = "#E6EDF3", "#8B949E", "#FFD21E", "#2F81F7", "#3FB950", "#A371F7"

_fc = {}
def F(sz, bold=True, mono=False):
    k = (sz, bold, mono)
    if k not in _fc:
        if os.name == "nt":
            path = (r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf") if mono else (r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc")
            _fc[k] = ImageFont.truetype(path, sz, index=0) if not mono else ImageFont.truetype(path, sz)
        else:
            path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
            _fc[k] = ImageFont.truetype(path, sz, index=7 if mono else 2)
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
    bg = Image.new("RGBA", (size, size), (22, 27, 34, 255))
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

def draw_metric_card(d, x, y, w, h, label, value, sub, accent):
    d.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=PANEL, outline=accent, width=4)
    d.text((x + 28, y + 26), label, font=F(30, bold=False), fill=MUTED, anchor="la")
    d.text((x + 28, y + 84), value, font=F(68, mono=True), fill=accent, anchor="la")
    d.text((x + 28, y + h - 32), sub, font=F(28, bold=False), fill=FG, anchor="ls")

def build_wide(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 96 if W >= 1800 else 72
    pw = draw_pill(d, X0, 66, "2026-11-28 · Colab L4 24GB 实测", 32, YELLOW, YELLOW)
    draw_pill(d, X0 + pw + 22, 66, "HF 本周热榜 #2", 32, BLUE, BLUE)
    av_sz = 180 if W >= 1800 else 150
    paste_av(img, d, "assets/proc/av_bonsai.png", W - X0 - av_sz, 72, av_sz, 32)
    t1_sz = 104 if W >= 1800 else 82
    d.text((X0, 166), "Ternary Bonsai 2.5 27B", font=F(t1_sz), fill=FG, anchor="la")
    t2_sz = 72 if W >= 1800 else 58
    d.text((X0, 294 if W >= 1800 else 274), "8GB 消费卡能跑 27B 智能体？", font=F(t2_sz), fill=YELLOW, anchor="la")
    d.text((X0, 396 if W >= 1800 else 362), "三量化格式 × 双引擎 × MTP 投机解码 × 显存与长上下文全实测", font=F(36 if W >= 1800 else 30, bold=False), fill=MUTED, anchor="la")

    cards = [
        ("PTQ1_0 + MTP 峰值", "91.9", "tok/s · 工具调用 2.61×", GREEN),
        ("16K 上下文实测显存", "6.86", "GiB · 压进 8GB 消费卡", YELLOW),
        ("MTP 数学思考 / 编码", "83.4", "tok/s · 等待时间直接腰斩", BLUE),
        ("16K 长上下文衰减", "-13%", "35.9 → 31.2 tok/s 混合架构", PURPLE),
    ]
    gap = 24
    cw = (W - 2 * X0 - 3 * gap) // 4
    ch = 290
    y0 = H - ch - 90
    for i, (lab, val, sub, acc) in enumerate(cards):
        cx = X0 + i * (cw + gap)
        d.rounded_rectangle((cx, y0, cx + cw, y0 + ch), radius=22, fill=PANEL, outline=acc, width=4)
        d.text((cx + 24, y0 + 28), lab, font=F(26 if W >= 1800 else 22, bold=False), fill=MUTED, anchor="la")
        d.text((cx + 24, y0 + 96), val, font=F(76 if W >= 1800 else 62, mono=True), fill=acc, anchor="la")
        d.text((cx + 24, y0 + ch - 30), sub, font=F(24 if W >= 1800 else 20, bold=False), fill=FG, anchor="ls")
    img.save(out_name)

def build_tall(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 72
    draw_pill(d, X0, 68, "2026-11-28 · Colab L4 实测", 30, YELLOW, YELLOW)
    paste_av(img, d, "assets/proc/av_bonsai.png", W - X0 - 150, 64, 150, 28)
    d.text((X0, 178), "Ternary Bonsai", font=F(88), fill=FG, anchor="la")
    d.text((X0, 282), "2.5 27B 消费级实测", font=F(74), fill=YELLOW, anchor="la")
    d.text((X0, 392), "1.76-bit 三值量化 · 5.93 GB · Apache-2.0", font=F(32, bold=False), fill=MUTED, anchor="la")

    cards = [
        ("PTQ1_0 + MTP 工具调用峰值", "91.9 tok/s", "MTP n=3 提速 2.61× · 采纳率 100%", GREEN),
        ("16K 上下文实测显存", "6.86 GiB", "带 MTP 仅 7.68 GiB · 稳压 8GB 红线", YELLOW),
        ("16K 长上下文解码衰减", "-13.0%", "75% 线性 + 25% 全注意力混合架构", BLUE),
        ("编码 & 数学思考模式", "81~83 tok/s", "双引擎 × 三打包 × 参数调优全验证", PURPLE),
    ]
    y0 = 490
    ch = 195
    gap = 26
    for lab, val, sub, acc in cards:
        d.rounded_rectangle((X0, y0, W - X0, y0 + ch), radius=24, fill=PANEL, outline=acc, width=4)
        d.text((X0 + 32, y0 + 26), lab, font=F(30, bold=False), fill=MUTED, anchor="la")
        d.text((X0 + 32, y0 + 82), val, font=F(62, mono=True), fill=acc, anchor="la")
        d.text((W - X0 - 32, y0 + ch - 30), sub, font=F(26, bold=False), fill=FG, anchor="rs")
        y0 += ch + gap
    img.save(out_name)

os.makedirs("build_covers", exist_ok=True)
build_wide(1920, 1080, "cover.png")
build_wide(1440, 1080, "cover_4x3.png")
build_tall(1080, 1440, "cover_3x4.png")
for src, w in [("cover.png", 480), ("cover_4x3.png", 480), ("cover_3x4.png", 360)]:
    im = Image.open(src)
    im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f"build_covers/thumb_{src}")
print("covers generated")
