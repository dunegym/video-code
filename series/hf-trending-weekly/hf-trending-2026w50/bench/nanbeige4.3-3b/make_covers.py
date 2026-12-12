"""通用实测期封面生成器：一次输出 16:9 / 4:3 / 3:4 三尺寸（HF 暗色科技风）。"""
import json
import os
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, YELLOW, GREEN, BLUE = "#E6EDF3", "#8B949E", "#FFD21E", "#3FB950", "#2F81F7"

_fc = {}
def F(sz, bold=True, mono=False):
    k = (sz, bold, mono)
    if k not in _fc:
        if mono:
            path = r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf"
            _fc[k] = ImageFont.truetype(path, sz)
        else:
            path = r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"
            _fc[k] = ImageFont.truetype(path, sz, index=0)
    return _fc[k]


def make_canvas(W, H):
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((-W * 0.15, -H * 0.35, W * 0.6, H * 0.55), fill="#13294B")
    g.ellipse((W * 0.6, -H * 0.25, W * 1.15, H * 0.45), fill="#1B2E22")
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(170)), 0.88)
    d = ImageDraw.Draw(img)
    for x in range(40, W, 48):
        for y in range(40, int(H * 0.52), 48):
            d.point((x, y), fill="#1B222C")
    return img, d


def tw(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[2] - b[0]


def fit(d, t, sz, maxw, bold=True, mono=False, minsz=16):
    while sz > minsz and tw(d, t, F(sz, bold, mono)) > maxw:
        sz -= 2
    return F(sz, bold, mono)


def render_cover(cfg, W, H, out_path):
    img, d = make_canvas(W, H)
    portrait = H > W
    X0 = 72 if portrait else 100
    maxw = W - 2 * X0

    # Date / Tag pill
    pf = F(30 if portrait else 32)
    pt = cfg["pill"]
    pw = tw(d, pt, pf)
    ph = 60
    py = 68 if portrait else 64
    d.rounded_rectangle((X0, py, X0 + pw + 56, py + ph), radius=30, fill=PANEL, outline=YELLOW, width=3)
    d.text((X0 + 28, py + ph // 2), pt, font=pf, fill=YELLOW, anchor="lm")

    # Avatar top-right
    av_path = cfg.get("avatar")
    if av_path and os.path.exists(av_path):
        av_sz = 136 if portrait else 156
        av = Image.open(av_path).convert("RGBA").resize((av_sz, av_sz), Image.LANCZOS)
        ax, ay = W - X0 - av_sz, py
        m = Image.new("L", (av_sz, av_sz), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, av_sz - 1, av_sz - 1), radius=28, fill=255)
        img.paste(av.convert("RGB"), (ax, ay), m)
        d.rounded_rectangle((ax - 2, ay - 2, ax + av_sz + 1, ay + av_sz + 1), radius=29, outline=BORDER, width=3)

    # Title & subtitle
    ty = py + 100 if not portrait else py + 115
    title_w = maxw - (190 if not portrait else 160)
    f1 = fit(d, cfg["title1"], 108 if not portrait else 92, title_w)
    d.text((X0, ty), cfg["title1"], font=f1, fill=FG)
    ty += f1.size + 18
    f2 = fit(d, cfg["title2"], 88 if not portrait else 74, maxw)
    d.text((X0, ty), cfg["title2"], font=f2, fill=YELLOW)
    ty += f2.size + 26
    fs = fit(d, cfg["sub"], 38 if not portrait else 36, maxw, bold=False)
    d.text((X0, ty), cfg["sub"], font=fs, fill=MUTED)

    # Metric cards
    metrics = cfg["metrics"]
    if portrait:
        cy = ty + 84
        ch = 185
        gap = 24
        for big, lab, note, col in metrics:
            d.rounded_rectangle((X0, cy, X0 + maxw, cy + ch), radius=22, fill=PANEL, outline=col, width=4)
            bf = fit(d, big, 76, maxw - 60, mono=False)
            d.text((X0 + 36, cy + 28), big, font=bf, fill=col)
            lf = fit(d, lab, 34, maxw - 60)
            d.text((X0 + 36, cy + 118), lab, font=lf, fill=FG)
            nf = fit(d, note, 24, maxw - 60, bold=False)
            d.text((X0 + maxw - 32, cy + ch // 2), note, font=nf, fill=MUTED, anchor="rm")
            cy += ch + gap
    else:
        n = len(metrics)
        gap = 28
        cw = (maxw - gap * (n - 1)) // n
        ch = 330
        cy = H - ch - 78
        for i, (big, lab, note, col) in enumerate(metrics):
            cx = X0 + i * (cw + gap)
            d.rounded_rectangle((cx, cy, cx + cw, cy + ch), radius=24, fill=PANEL, outline=col, width=4)
            bf = fit(d, big, 78, cw - 48)
            d.text((cx + cw // 2, cy + 92), big, font=bf, fill=col, anchor="mm")
            lf = fit(d, lab, 34, cw - 40)
            d.text((cx + cw // 2, cy + 190), lab, font=lf, fill=FG, anchor="mm")
            nf = fit(d, note, 24, cw - 36, bold=False)
            d.text((cx + cw // 2, cy + 258), note, font=nf, fill=MUTED, anchor="mm")

    # Footer hardware line
    if cfg.get("footer"):
        ff = fit(d, cfg["footer"], 26, maxw, bold=False)
        d.text((X0, H - 36), cfg["footer"], font=ff, fill=MUTED, anchor="lm")

    img.save(out_path)
    print("wrote", out_path, img.size)


def main():
    root = pathlib.Path(__file__).resolve().parent
    cfg = json.loads((root / "cover_cfg.json").read_text(encoding="utf-8"))
    for name, (W, H) in [("cover.png", (1920, 1080)), ("cover_4x3.png", (1440, 1080)), ("cover_3x4.png", (1080, 1440))]:
        render_cover(cfg, W, H, str(root / name))


if __name__ == "__main__":
    main()
