#!/usr/bin/env python3
"""Kandinsky-ImageSR-2.0 实测三尺寸封面生成器。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, BLUE, GREEN, PURPLE = "#E6EDF3", "#8B949E", "#FFD21E", "#2F81F7", "#3FB950", "#A371F7"
AV = "../../assets/proc/av_kandinsky.png"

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
    g.ellipse((-W * .15, -H * .35, W * .60, H * .55), fill="#241B3D")
    g.ellipse((W * .60, -H * .25, W * 1.15, H * .50), fill="#13294B")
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
    w, h = b[2] - b[0], round(sz * 1.9)
    d.rounded_rectangle((x, y, x + w + round(sz * 1.7), y + h), radius=h // 2, fill=PANEL, outline=outline, width=3)
    d.text((x + round(sz * 0.85), y + h // 2), text, font=f, fill=fg, anchor="lm")
    return w + round(sz * 1.7)

def build_wide(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 96 if W >= 1800 else 72
    pw = draw_pill(d, X0, 66, "2026-12-05 · NVIDIA L4 实测", 32, YELLOW, YELLOW)
    draw_pill(d, X0 + pw + 22, 66, "HF 本周热榜 #4", 32, PURPLE, PURPLE)
    av_sz = 180 if W >= 1800 else 150
    paste_av(img, d, AV, W - X0 - av_sz, 72, av_sz, 32)
    d.text((X0, 166), "Kandinsky ImageSR 2.0", font=F(96 if W >= 1800 else 76), fill=FG, anchor="la")
    d.text((X0, 290 if W >= 1800 else 268), "无提示词 4K 扩散超分实测", font=F(68 if W >= 1800 else 54), fill=YELLOW, anchor="la")
    d.text((X0, 392 if W >= 1800 else 356), "×1 / ×2 / ×4 滑窗耗时 × 4K 恒定显存 × torch.compile 加速", font=F(34 if W >= 1800 else 27, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("1024² ×1 增强", "1.76s", "编译提速 -18%", GREEN),
        ("2048² ×2 放大", "15.6s", "编译提速 -18.7%", BLUE),
        ("4K 恒定总显存", "12.40", "GiB · 全程不爆卡", YELLOW),
        ("创造力 0/4/8", "+0.0s", "改档位零额外开销", PURPLE),
    ]
    gap = 24
    cw = (W - 2 * X0 - 3 * gap) // 4
    ch, y0 = 290, H - 380
    for i, (lab, val, sub, acc) in enumerate(cards):
        cx = X0 + i * (cw + gap)
        d.rounded_rectangle((cx, y0, cx + cw, y0 + ch), radius=22, fill=PANEL, outline=acc, width=4)
        d.text((cx + 24, y0 + 28), lab, font=F(26 if W >= 1800 else 22, bold=False), fill=MUTED, anchor="la")
        d.text((cx + 24, y0 + 96), val, font=F(70 if W >= 1800 else 56, mono=True), fill=acc, anchor="la")
        d.text((cx + 24, y0 + ch - 30), sub, font=F(24 if W >= 1800 else 20, bold=False), fill=FG, anchor="ls")
    img.save(out_name)

def build_tall(W, H, out_name):
    img, d = make_canvas(W, H)
    X0 = 72
    draw_pill(d, X0, 68, "2026-12-05 · NVIDIA L4 实测", 30, YELLOW, YELLOW)
    paste_av(img, d, AV, W - X0 - 150, 64, 150, 28)
    d.text((X0, 178), "Kandinsky", font=F(88), fill=FG, anchor="la")
    d.text((X0, 282), "ImageSR 2.0 实测", font=F(72), fill=YELLOW, anchor="la")
    d.text((X0, 392), "8.13 GB · 无提示词扩散超分 · MIT 开源", font=F(32, bold=False), fill=MUTED, anchor="la")
    cards = [
        ("512→4K 全程恒定显存", "12.40 GiB", "单瓦片滑窗 · 16GB 卡稳出 4K", YELLOW),
        ("1024² ×1 增强耗时", "1.76 秒", "torch.compile 提速 18%", GREEN),
        ("1024→2048 ×2 放大", "15.61 秒", "编译前 19.19s → 提速 18.7%", BLUE),
        ("1024→4096 ×4 超分", "53.99 秒", "72W 显卡零 OOM 完成 4K", PURPLE),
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
