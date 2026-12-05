#!/usr/bin/env python3
"""Granite Docling V2 2B 实测三尺寸封面生成器。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, BLUE, GREEN, TEAL = "#E6EDF3", "#8B949E", "#FFD21E", "#2F81F7", "#3FB950", "#39C5CF"
AV = "../../assets/proc/av_docling.png"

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
    g.ellipse((W * .60, -H * .25, W * 1.15, H * .50), fill="#10303A")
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
    draw_pill(d, X0 + pw + 22, 66, "HF 本周热榜 #5", 32, BLUE, BLUE)
    av_sz = 180 if W >= 1800 else 150
    paste_av(img, d, AV, W - X0 - av_sz, 72, av_sz, 32)
    d.text((X0, 166), "Granite Docling V2 2B", font=F(96 if W >= 1800 else 76), fill=FG, anchor="la")
    d.text((X0, 290 if W >= 1800 else 268), "双引擎极限吞吐实测", font=F(66 if W >= 1800 else 52), fill=YELLOW, anchor="la")
    d.text((X0, 392 if W >= 1800 else 356), "vLLM 7.64 页/秒 × 5.15 GiB 轻量显存 × 按需抽表提速 2.59×", font=F(34 if W >= 1800 else 27, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("vLLM Batch=32", "7.64", "页/秒 · 1,529 tok/s", GREEN),
        ("BF16 最低显存", "5.15", "GiB · 6GB 卡稳跑", YELLOW),
        ("仅抽表格提速", "2.59×", "3.90s · 省 66% token", BLUE),
        ("DocLang 解析", "100%", "6/6 无损转 Markdown", TEAL),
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
    d.text((X0, 178), "Granite Docling", font=F(86), fill=FG, anchor="la")
    d.text((X0, 282), "V2 2B 实机压测", font=F(72), fill=YELLOW, anchor="la")
    d.text((X0, 392), "5.38 GB · Apache-2.0 · DocLang 文档解析", font=F(32, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("vLLM Batch=32 吞吐上限", "7.64 页/秒", "1,528.8 tok/s · 较 HF 提速 50.9×", GREEN),
        ("BF16 单页最低总显存", "5.15 GiB", "6GB / 8GB 消费卡轻松落地", YELLOW),
        ("<doclang> [<table>] 抽表", "3.90 秒", "比全页快 2.59× · 省 66% token", BLUE),
        ("财务表格 / 代码抽检", "6/6 有效", "表格零误差 · 代码偶发漏点", TEAL),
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
