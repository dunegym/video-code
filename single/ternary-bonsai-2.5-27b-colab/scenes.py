"""Ternary Bonsai 2.5 27B Colab L4 实测 —— Manim CE 场景。
沿用 HF 系列暗色科技风（#0D1117 / #161B22 / #FFD21E），时间轴由 timing.json 驱动。"""
import json, os
import numpy as np
from manim import *
from PIL import Image as _PILImage

_fromarray = _PILImage.fromarray
def _fa(arr, mode=None):
    if mode == "RGBA" and getattr(arr, "ndim", 3) == 2:
        return _PILImage.new("RGBA", (arr.shape[1], arr.shape[0]))
    return _fromarray(arr, mode) if mode else _fromarray(arr)
_PILImage.fromarray = _fa

config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30
TM = json.load(open("timing.json", encoding="utf-8"))
DJ = json.load(open("data.json", encoding="utf-8"))
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, DIM = "#E6EDF3", "#8B949E", "#6E7681"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
HF = "#FFD21E"


def T(s, size=26, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)

def M(s, size=22, color=FG, **kw):
    f = FONT if any(ord(c) > 0x2E80 for c in s) else MONO
    return Text(s, font=f, font_size=size, color=color, **kw)

def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m

def box(w, h, color=BORDER, fill=PANEL, r=0.14, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)

def chip(text, color=MUTED, dot=None, size=18, font=FONT, fg=FG):
    t = Text(text, font=font, font_size=size, color=fg)
    inner = VGroup(Dot(radius=0.055, color=dot), t).arrange(RIGHT, buff=0.09) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.30, height=max(0.38, inner.height + 0.16), corner_radius=0.17,
                         stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)

def hbars(rows, maxv, bw=3.6, lw=2.6, size=17, h=0.32, gap=0.16, fmt="{:.2f}", suffix="", base=0.0):
    g = VGroup()
    for i, (lab, v, c) in enumerate(rows):
        y = -i * (h + gap)
        lt = fit(T(lab, size, FG if c not in (DIM, MUTED) else MUTED), lw - 0.10).move_to([-0.12, y, 0], aligned_edge=RIGHT)
        wv = max((v - base) / (maxv - base) * bw, 0.04)
        bar = Rectangle(width=wv, height=h, stroke_width=0).set_fill(c, 1).move_to([0, y, 0], aligned_edge=LEFT)
        vt = M(fmt.format(v) + suffix, size - 1, FG).next_to(bar, RIGHT, buff=0.10)
        g.add(VGroup(lt, bar, vt))
    return g

def header(badge_text, title_text, right_text="Colab NVIDIA L4 · 24GB", accent=HF):
    b = chip(badge_text, color=accent, fg=accent, size=17).to_corner(UL, buff=0.40)
    ti = fit(T(title_text, 28, FG, weight=BOLD), 7.2).next_to(b, RIGHT, buff=0.20)
    rt = fit(M(right_text, 15, MUTED), 3.4).to_corner(UR, buff=0.45)
    line = Line(LEFT * 6.7, RIGHT * 6.7, color=BORDER, stroke_width=1.5).move_to([0, 3.02, 0])
    return VGroup(b, ti, rt, line)


class BaseScene(Scene):
    sid = None

    def setup(self):
        self.camera.background_color = BG
        self._elapsed = 0.0
        self._info = TM[self.sid]
        self._cues = self._info["cues"]
        self._total = self._info["total"]

    def play_t(self, *anims, run_time=0.6):
        self.play(*anims, run_time=run_time)
        self._elapsed += run_time

    def wait_to(self, target_t):
        dt = target_t - self._elapsed
        if dt > 0.03:
            self.wait(dt)
            self._elapsed += dt

    def cue(self, idx):
        if idx < len(self._cues):
            return self._cues[idx]["start"]
        return self._total - 0.5

    def finish(self):
        self.wait_to(self._total)


class S0_Intro(BaseScene):
    sid = "S0_Intro"

    def construct(self):
        tag = chip("2026-11-28 · 消费级 GPU 部署实测", color=HF, dot=HF, fg=HF, size=20).move_to([0, 2.85, 0])
        av_im = ImageMobject("assets/proc/av_bonsai.png").scale_to_fit_height(1.15)
        av_fr = SurroundingRectangle(av_im, buff=0.04, color=HF, stroke_width=2.5, corner_radius=0.14)
        av = Group(av_im, av_fr)
        title = VGroup(
            T("Ternary Bonsai 2.5 27B", 48, FG, weight=BOLD),
            T("HF 第 48 周热榜 #2 · 1.76-bit 三值智能体 Colab L4 压测", 24, MUTED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        hero = Group(av, title).arrange(RIGHT, buff=0.42).move_to([0, 1.45, 0])

        badges = VGroup(
            chip("27.36B → 5.93 GB (1/9 FP16)", color=GREEN, dot=GREEN, size=18),
            chip("NVIDIA L4 · 24GB · 72W", color=BLUE, dot=BLUE, size=18),
            chip("Apache-2.0 开源", color=PURPLE, dot=PURPLE, size=18),
        ).arrange(RIGHT, buff=0.22).move_to([0, 0.25, 0])

        # Roadmap 4 cards
        cards = VGroup()
        items = [
            ("01 量化与引擎", "PTQ1_0 / PQ2_0 / Q2_0\nPrismML vs 原版 llama.cpp", BLUE),
            ("02 推理参数", "Flash Attention · KV 量化\nBatch 与 16K 长上下文", TEAL),
            ("03 MTP 加速", "多 Token 预测投机解码\n4 类真实任务吞吐与调参", GREEN),
            ("04 显存与效果", "8GB 消费卡红线验证\n工具调用 / 编码 / 推理", HF),
        ]
        for k, sub, col in items:
            b = box(2.95, 1.55, color=col)
            t1 = T(k, 21, col, weight=BOLD).move_to(b.get_top() + DOWN * 0.38)
            t2 = T(sub, 16, FG, line_spacing=1.2).move_to(b.get_center() + DOWN * 0.22)
            fit(t2, 2.70)
            cards.add(VGroup(b, t1, t2))
        cards.arrange(RIGHT, buff=0.24).move_to([0, -1.45, 0])

        self.play_t(FadeIn(tag, shift=DOWN * 0.15), FadeIn(hero, shift=UP * 0.15), run_time=0.8)
        self.wait_to(self.cue(1))
        self.play_t(FadeIn(badges, shift=UP * 0.1), run_time=0.6)
        self.wait_to(self.cue(2))
        self.play_t(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.15), run_time=1.0)
        self.finish()


class S1_Setup(BaseScene):
    sid = "S1_Setup"

    def construct(self):
        hd = header("01 环境与部署", "Colab L4 硬件画像与双引擎对照", "CUDA 13.0 宿主机 · CUDA 12.8 预编译", BLUE)
        self.play_t(FadeIn(hd), run_time=0.5)

        # Left: Hardware card
        hw_box = box(4.2, 4.4, color=BLUE).move_to([-4.3, -0.05, 0])
        hw_t = T("NVIDIA L4 (Colab)", 24, BLUE, weight=BOLD).move_to(hw_box.get_top() + DOWN * 0.42)
        hw_rows = [
            ("架构", "Ada Lovelace (sm_89)"),
            ("显存容量", "23,034 MiB (≈ 24 GB)"),
            ("显存带宽", "300 GB/s"),
            ("功耗 TDP", "72 W"),
            ("消费卡对标", "RTX 4060 Ti / 4070 档"),
            ("宿主环境", "12 vCPU · 52GB RAM"),
        ]
        hw_g = VGroup()
        for k, v in hw_rows:
            r = VGroup(T(k, 17, MUTED), M(v, 17, FG)).arrange(RIGHT, buff=0.25)
            hw_g.add(r)
        hw_g.arrange(DOWN, aligned_edge=LEFT, buff=0.24).next_to(hw_t, DOWN, buff=0.35)
        fit(hw_g, 3.85)
        hw_card = VGroup(hw_box, hw_t, hw_g)

        # Right top: Engines + Models
        em_box = box(8.3, 2.55, color=PURPLE).move_to([2.25, 0.88, 0])
        em_t = T("双推理引擎 × 四个 GGUF 权重", 22, PURPLE, weight=BOLD).move_to(em_box.get_top() + DOWN * 0.36)
        e1 = chip("PrismML fork (b12232) · 三值定制内核 + MTP", color=GREEN, dot=GREEN, size=16)
        e2 = chip("Upstream llama.cpp (b12833) · 原版 Q2_0 兼容", color=BLUE, dot=BLUE, size=16)
        eng_row = VGroup(e1, e2).arrange(RIGHT, buff=0.18).next_to(em_t, DOWN, buff=0.24)
        fit(eng_row, 7.9)
        m_chips = VGroup(
            chip("PTQ1_0 · 5.99 GB", color=HF, fg=HF, size=16),
            chip("PTQ1_0-mtp · 6.23 GB", color=GREEN, fg=GREEN, size=16),
            chip("PQ2_0 · 7.25 GB", color=MUTED, size=16),
            chip("Q2_0 · 7.67 GB", color=MUTED, size=16),
        ).arrange(RIGHT, buff=0.14).next_to(eng_row, DOWN, buff=0.24)
        fit(m_chips, 7.9)
        em_card = VGroup(em_box, em_t, eng_row, m_chips)

        # Right bottom: Colab pitfall note
        pit_box = box(8.3, 1.55, color=ORANGE, fill="#1C1712").move_to([2.25, -1.48, 0])
        pit_t = T("Colab 实操踩坑提示（CUDA 13 宿主机跑 CUDA 12.8 二进制）", 19, ORANGE, weight=BOLD).move_to(pit_box.get_top() + DOWN * 0.34)
        pit_b = M("LD_LIBRARY_PATH=$BIN:$CUDART_12_8:/usr/lib64-nvidia", 17, FG).next_to(pit_t, DOWN, buff=0.18)
        pit_s = T("必须保留 /usr/lib64-nvidia 中的 libcuda.so.1，否则会静默回退到纯 CPU 推理", 16, MUTED).next_to(pit_b, DOWN, buff=0.14)
        fit(pit_s, 7.9)
        pit_card = VGroup(pit_box, pit_t, pit_b, pit_s)

        self.play_t(FadeIn(hw_card, shift=RIGHT * 0.2), run_time=0.7)
        self.wait_to(self.cue(1))
        self.play_t(FadeIn(em_card, shift=LEFT * 0.2), run_time=0.7)
        self.wait_to(self.cue(2))
        self.play_t(FadeIn(pit_card, shift=UP * 0.15), run_time=0.7)
        self.finish()


class S2_Packings(BaseScene):
    sid = "S2_Packings"

    def construct(self):
        hd = header("02 量化与引擎", "三种打包格式 × 两套引擎实测（llama-bench）", "ngl=99 · fa=1 · 5 轮复测", GREEN)
        self.play_t(FadeIn(hd), run_time=0.5)

        # Left: Decode tg128
        lp = box(6.35, 3.65, color=GREEN).move_to([-3.35, 0.55, 0])
        lt = T("单路解码速度 tg128 (tok/s · 越高越好)", 20, GREEN, weight=BOLD).move_to(lp.get_top() + DOWN * 0.38)
        dec_rows = [
            ("PrismML PTQ1_0 (5.99G)", 35.40, GREEN),
            ("PrismML PQ2_0 (7.25G)",  30.66, BLUE),
            ("PrismML Q2_0 (7.67G)",   29.22, TEAL),
            ("Upstream Q2_0 (7.67G)",  27.95, MUTED),
        ]
        dbars = hbars(dec_rows, maxv=40.0, bw=2.55, lw=2.55, size=16, h=0.38, gap=0.22, fmt="{:.2f}")
        dbars.move_to(lp.get_center() + DOWN * 0.22 + LEFT * 0.08)
        lcard = VGroup(lp, lt, dbars)

        # Right: Prefill pp2048
        rp = box(6.35, 3.65, color=BLUE).move_to([3.35, 0.55, 0])
        rt = T("长提示预填充 pp2048 (tok/s · 越高越好)", 20, BLUE, weight=BOLD).move_to(rp.get_top() + DOWN * 0.38)
        pp_rows = [
            ("Upstream Q2_0 (b12833)", 848.13, BLUE),
            ("PrismML PTQ1_0 (b12232)", 836.63, GREEN),
            ("PrismML Q2_0 (b12232)",   814.66, TEAL),
            ("PrismML PQ2_0 (b12232)",  807.10, MUTED),
        ]
        pbars = hbars(pp_rows, maxv=960.0, bw=2.45, lw=2.55, size=16, h=0.38, gap=0.22, fmt="{:.1f}")
        pbars.move_to(rp.get_center() + DOWN * 0.22 + LEFT * 0.08)
        rcard = VGroup(rp, rt, pbars)

        # Bottom insight bar
        ib = box(13.05, 1.15, color=HF, fill="#16181F").move_to([0, -2.05, 0])
        it1 = T("核心结论：单路解码卡在显存带宽（L4 300 GB/s → PTQ1_0 吃满 ~71% 有效带宽，比原版 Q2_0 快 +26.7%）", 18, HF, weight=BOLD).move_to(ib.get_center() + UP * 0.22)
        it2 = T("预填充看算力内核：最新原版 llama.cpp b12833 在同文件 Q2_0 上反超 PrismML 分支 +4.1%", 17, FG).move_to(ib.get_center() + DOWN * 0.22)
        fit(it1, 12.6); fit(it2, 12.6)
        icard = VGroup(ib, it1, it2)

        self.play_t(FadeIn(lcard, shift=UP * 0.15), run_time=0.7)
        self.wait_to(self.cue(2))
        self.play_t(FadeIn(icard[0]), FadeIn(icard[1]), run_time=0.6)
        self.wait_to(self.cue(3))
        self.play_t(FadeIn(rcard, shift=UP * 0.15), FadeIn(icard[2]), run_time=0.7)
        self.finish()


class S3_Params(BaseScene):
    sid = "S3_Params"

    def construct(self):
        hd = header("03 推理参数调优", "Flash Attention · Batch · 长上下文与 KV 量化", "固定 PTQ1_0 · L4 实测", TEAL)
        self.play_t(FadeIn(hd), run_time=0.5)

        # Top-Left: Flash Attention + Batch
        p1 = box(6.35, 3.80, color=TEAL).move_to([-3.35, 0.45, 0])
        t1 = T("Flash Attention & Batch 对 pp2048 影响", 19, TEAL, weight=BOLD).move_to(p1.get_top() + DOWN * 0.36)
        fa_rows = [
            ("b=512 / ub=256 (FA ON)", 860.27, GREEN),
            ("d=0  FA ON (b=2048)",    843.61, TEAL),
            ("d=4K FA ON (+16.7%!)",   828.26, BLUE),
            ("d=0  FA OFF",            817.51, MUTED),
            ("d=4K FA OFF (明显回落)", 709.89, ORANGE),
        ]
        fbars = hbars(fa_rows, maxv=960.0, bw=2.40, lw=2.65, size=15, h=0.32, gap=0.18, fmt="{:.1f}")
        fbars.move_to(p1.get_center() + DOWN * 0.20 + LEFT * 0.05)
        c1 = VGroup(p1, t1, fbars)

        # Top-Right: Depth scaling + KV quant
        p2 = box(6.35, 3.80, color=PURPLE).move_to([3.35, 0.45, 0])
        t2 = T("16K 上下文衰减 & KV 缓存量化 (tg128)", 19, PURPLE, weight=BOLD).move_to(p2.get_top() + DOWN * 0.36)
        dep_rows = [
            ("深度 0  (f16 KV)",       35.89, GREEN),
            ("深度 2K (f16 KV)",       35.07, BLUE),
            ("深度 8K (f16 KV)",       33.37, PURPLE),
            ("深度 16K (仅 -13.0%!)",  31.22, HF),
            ("深度 4K · KV q4_0 vs f16", 34.79, TEAL),
        ]
        dbars = hbars(dep_rows, maxv=42.0, bw=2.35, lw=2.65, size=15, h=0.32, gap=0.18, fmt="{:.2f}")
        dbars.move_to(p2.get_center() + DOWN * 0.20 + LEFT * 0.05)
        c2 = VGroup(p2, t2, dbars)

        # Bottom summary
        ib = box(13.05, 1.08, color=BORDER, fill=PANEL).move_to([0, -2.10, 0])
        it = T("75% 线性注意力 + 25% 全注意力混合架构 → 16K 上下文仅掉速 13%；KV 量化 q8/q4 对速度影响 <1.5%，但能大幅省显存", 17, FG).move_to(ib)
        fit(it, 12.6)

        self.play_t(FadeIn(c1, shift=UP * 0.15), run_time=0.7)
        self.wait_to(self.cue(2))
        self.play_t(Indicate(fbars[0], color=GREEN), run_time=0.6)
        self.wait_to(self.cue(3))
        self.play_t(FadeIn(c2, shift=UP * 0.15), FadeIn(ib), FadeIn(it), run_time=0.8)
        self.finish()


class S4_VRAM(BaseScene):
    sid = "S4_VRAM"

    def construct(self):
        hd = header("04 显存实测", "8 GB 消费级显卡红线验证（llama-server）", "nvidia-smi 实测总显存", HF)
        self.play_t(FadeIn(hd), run_time=0.5)

        panel = box(13.05, 4.75, color=BORDER).move_to([0, -0.05, 0])
        # Build bars manually so we can place an exact 8 GiB dashed line
        rows = DJ["exp3a_vram"]
        max_gib = 9.5
        x_bar0 = -1.6
        bw = 6.8
        y0 = 1.72
        step = 0.56
        bars_g = VGroup()
        for i, r in enumerate(rows):
            y = y0 - i * step
            col = RED if not r["fits_8g"] else (HF if "32K · f16" in r["label"] or "MTP" in r["label"] else (GREEN if "q4_0" in r["label"] or "q8_0" in r["label"] or "16K · f16 · np=1" in r["label"] else BLUE))
            lt = fit(M(r["label"], 17, FG if r["fits_8g"] else RED), 4.5).move_to([x_bar0 - 0.18, y, 0], aligned_edge=RIGHT)
            w = r["gib"] / max_gib * bw
            bar = Rectangle(width=w, height=0.34, stroke_width=0).set_fill(col, 0.92).move_to([x_bar0, y, 0], aligned_edge=LEFT)
            tag = "超 8GB!" if not r["fits_8g"] else ("省 960MB" if "q8_0" in r["label"] else ("+438MB" if "np=4" in r["label"] else ""))
            vt = M(f"{r['gib']:.2f} GiB  {tag}".strip(), 16, col if tag else FG).next_to(bar, RIGHT, buff=0.12)
            bars_g.add(VGroup(lt, bar, vt))

        # 8.0 GiB red dashed line
        x_8g = x_bar0 + (8.0 / max_gib) * bw
        line_8g = DashedLine([x_8g, 2.08, 0], [x_8g, -1.95, 0], color=RED, stroke_width=2.5, dash_length=0.12)
        lbl_8g = T("8.0 GiB 消费卡红线", 16, RED, weight=BOLD).next_to(line_8g, UP, buff=0.06)

        self.play_t(FadeIn(panel), FadeIn(line_8g), FadeIn(lbl_8g), run_time=0.6)
        self.wait_to(self.cue(1))
        self.play_t(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.1) for b in bars_g[:5]], lag_ratio=0.12), run_time=1.0)
        self.wait_to(self.cue(2))
        self.play_t(FadeIn(bars_g[5], shift=RIGHT * 0.1), FadeIn(bars_g[6], shift=RIGHT * 0.1), run_time=0.7)
        self.wait_to(self.cue(3))
        self.play_t(Indicate(bars_g[2], color=GREEN), run_time=0.8)
        self.finish()


class S5_MTP(BaseScene):
    sid = "S5_MTP"

    def construct(self):
        hd = header("05 MTP 投机解码", "四类真实任务吞吐对比与草稿参数调优", "PTQ1_0-mtp · llama-server", GREEN)
        self.play_t(FadeIn(hd), run_time=0.5)

        # Legend
        leg = VGroup(
            chip("MTP OFF (基线 ~35 tok/s)", color=MUTED, dot=MUTED, size=15),
            chip("MTP n=3, p=0.1 (官方推荐 ★)", color=GREEN, dot=GREEN, size=15, fg=GREEN),
            chip("MTP n=5, p=0.05 (激进参数 · 反而变慢)", color=ORANGE, dot=ORANGE, size=15, fg=ORANGE),
        ).arrange(RIGHT, buff=0.20).move_to([0, 2.52, 0])

        # 4 grouped bar columns
        tasks = DJ["exp3b_mtp"]
        cols = VGroup()
        max_ts = 100.0
        max_h = 2.85
        for tk in tasks:
            b_off = Rectangle(width=0.56, height=tk["off"] / max_ts * max_h, stroke_width=0).set_fill(MUTED, 0.85)
            b_n3  = Rectangle(width=0.56, height=tk["n3"]  / max_ts * max_h, stroke_width=0).set_fill(GREEN, 0.95)
            b_n5  = Rectangle(width=0.56, height=tk["n5"]  / max_ts * max_h, stroke_width=0).set_fill(ORANGE, 0.85)
            grp = VGroup(b_off, b_n3, b_n5).arrange(RIGHT, buff=0.12, aligned_edge=DOWN)
            v_off = M(f"{tk['off']:.1f}", 14, MUTED).next_to(b_off, UP, buff=0.06)
            v_n3  = M(f"{tk['n3']:.1f}", 15, GREEN).next_to(b_n3, UP, buff=0.06)
            v_n5  = M(f"{tk['n5']:.1f}", 14, ORANGE).next_to(b_n5, UP, buff=0.06)
            nm = T(tk["name"], 18, FG, weight=BOLD).next_to(grp, DOWN, buff=0.16)
            sp = M(f"{tk['speedup']:.2f}x · 采纳 {tk['acc_n3']:.0f}%", 14, HF).next_to(nm, DOWN, buff=0.08)
            cols.add(VGroup(grp, v_off, v_n3, v_n5, nm, sp))
        cols.arrange(RIGHT, buff=0.85, aligned_edge=DOWN).move_to([0, 0.36, 0])

        # Bottom takeaway
        ib = box(13.05, 0.98, color=ORANGE, fill="#191614").move_to([0, -2.22, 0])
        it = T("调参教训：n=5, p=0.05 让 4 项任务全线倒退 11%–28%（L4 校验算力有限）；同时 MTP 会使预填充慢 16%–21%", 17, FG).move_to(ib)
        fit(it, 12.6)

        self.play_t(FadeIn(leg), run_time=0.5)
        self.wait_to(self.cue(1))
        self.play_t(FadeIn(cols[0], shift=UP * 0.15), run_time=0.7)
        self.wait_to(self.cue(2))
        self.play_t(FadeIn(cols[1], shift=UP * 0.15), FadeIn(cols[2], shift=UP * 0.15), FadeIn(cols[3], shift=UP * 0.15), run_time=0.9)
        self.wait_to(self.cue(3))
        self.play_t(FadeIn(ib), FadeIn(it), run_time=0.6)
        self.finish()


class S6_Quality(BaseScene):
    sid = "S6_Quality"

    def construct(self):
        hd = header("06 模型效果抽检", "四类真实任务输出质量复核（辅）", "temperature=0.0 · 实机输出", PURPLE)
        self.play_t(FadeIn(hd), run_time=0.5)

        q_items = [
            ("01 工具调用 (Tool Call)", "PASS · 1.60s", GREEN,
             'query_gpu_price(gpu="L4", region="asia-southeast1")',
             "一次精准选中目标函数并抽取出正确区域参数，零多余文本"),
            ("02 Python 编码 (O(1) LRU)", "PASS · 6.77s", GREEN,
             "class Node(__slots__) + Doubly Linked List + HashMap",
             "按要求禁用 OrderedDict，手写完整 O(1) 结构与断言，耗时腰斩"),
            ("03 数学思考模式 (Medium)", "PASS · 9.84s", BLUE,
             "17.14 / 0.0625 = 274K (f16)  |  548K (q8_0)",
             "分步推导并反向验算边界值，端到端耗时从 22.5s 降至 9.84s"),
            ("04 中文技术总结", "NOTE · 3.08s", ORANGE,
             "逻辑三点清晰自洽，但将权重体积错写成「约 4.7 GB」",
             "实际为 5.93 GB；极低比特保住了推理与结构，但精确数字仍需核对"),
        ]

        grid = VGroup()
        for title, st, col, code_line, desc in q_items:
            b = box(6.30, 2.22, color=col)
            t1 = T(title, 20, FG, weight=BOLD).move_to(b.get_corner(UL) + RIGHT * 0.25 + DOWN * 0.34, aligned_edge=LEFT)
            st_c = chip(st, color=col, fg=col, size=14).move_to(b.get_corner(UR) + LEFT * 0.25 + DOWN * 0.34, aligned_edge=RIGHT)
            cb = box(5.85, 0.56, color=BORDER, fill="#0D1117", r=0.08, sw=1).move_to(b.get_center() + UP * 0.05)
            ct = fit(M(code_line, 15, col), 5.55).move_to(cb)
            dt = fit(T(desc, 16, MUTED), 5.85).move_to(b.get_bottom() + UP * 0.42)
            grid.add(VGroup(b, t1, st_c, cb, ct, dt))

        grid.arrange_in_grid(rows=2, cols=2, buff=(0.35, 0.32)).move_to([0, -0.05, 0])

        self.play_t(FadeIn(grid[0], shift=UP * 0.12), FadeIn(grid[1], shift=UP * 0.12), run_time=0.8)
        self.wait_to(self.cue(1))
        self.play_t(FadeIn(grid[2], shift=UP * 0.12), run_time=0.6)
        self.wait_to(self.cue(2))
        self.play_t(FadeIn(grid[3], shift=UP * 0.12), run_time=0.7)
        self.finish()


class S7_Outro(BaseScene):
    sid = "S7_Outro"

    def construct(self):
        hd = header("总结与推荐配置", "8 GB 消费级显卡部署 Ternary Bonsai 2.5 27B 最佳实践", "实测验证 · Apache-2.0", HF)
        self.play_t(FadeIn(hd), run_time=0.5)

        # 3 headline metric cards
        mcards = VGroup()
        stats = [
            ("6.86 ~ 7.68 GiB", "16K 上下文实测显存", "稳压 8 GB 消费卡红线", YELLOW),
            ("35.4 → 91.9 tok/s", "MTP 投机解码峰值", "工具/编码/推理提速 2.3~2.6×", GREEN),
            ("仅 -13% 衰减", "16K 长上下文解码", "混合注意力 + q8 KV 省 960MB", BLUE),
        ]
        for val, lab, sub, col in stats:
            b = box(4.15, 1.85, color=col)
            v = fit(M(val, 30, col), 3.8).move_to(b.get_top() + DOWN * 0.52)
            l = T(lab, 19, FG, weight=BOLD).move_to(b.get_center() + DOWN * 0.12)
            s = T(sub, 15, MUTED).move_to(b.get_bottom() + UP * 0.36)
            mcards.add(VGroup(b, v, l, s))
        mcards.arrange(RIGHT, buff=0.30).move_to([0, 1.38, 0])

        # Recommended command box
        cmd_box = box(13.05, 2.05, color=GREEN, fill="#0F1613").move_to([0, -1.05, 0])
        cmd_t = T("推荐启动命令（PrismML llama.cpp 分支 · 8GB+ NVIDIA 显卡）", 19, GREEN, weight=BOLD).move_to(cmd_box.get_top() + DOWN * 0.36)
        cmd_l1 = M("llama-server -m Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf \\", 18, FG)
        cmd_l2 = M("  -ngl 99 -fa on -c 16384 -np 1 -ctk q8_0 -ctv q8_0 \\", 18, HF)
        cmd_l3 = M("  --spec-type draft-mtp --spec-draft-n-min 0 --spec-draft-n-max 3 --spec-draft-p-min 0.1", 18, BLUE)
        cmd_lines = VGroup(cmd_l1, cmd_l2, cmd_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.14).next_to(cmd_t, DOWN, buff=0.24)
        fit(cmd_lines, 12.5)
        cmd_card = VGroup(cmd_box, cmd_t, cmd_lines)

        self.play_t(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in mcards], lag_ratio=0.15), run_time=0.9)
        self.wait_to(self.cue(1))
        self.play_t(FadeIn(cmd_card, shift=UP * 0.15), run_time=0.8)
        self.finish()
