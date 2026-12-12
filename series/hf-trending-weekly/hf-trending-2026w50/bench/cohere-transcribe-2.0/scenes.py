"""Cohere Transcribe 2 (2B + 450M Nano) 实测场景——Manim CE 1080p30。"""
import json
import os
import numpy as np
from manim import *

config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30
TM = json.load(open("timing.json", encoding="utf-8"))
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, DIM = "#E6EDF3", "#8B949E", "#6E7681"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
HF = "#FFD21E"


def T(s, size=28, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)


def M(s, size=24, color=FG, **kw):
    f = FONT if any(ord(ch) > 127 for ch in s) else MONO
    return Text(s, font=f, font_size=size, color=color, **kw)


def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def box(w, h, color=BORDER, fill=PANEL, r=0.14, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)


def chip(text, color=MUTED, dot=None, size=17, fg=FG):
    t = T(text, size, fg)
    inner = VGroup(Dot(radius=0.055, color=dot), t).arrange(RIGHT, buff=0.09) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.30, height=max(0.40, inner.height + 0.16), corner_radius=0.16, stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)


def stat_card(big, lab, w=2.85, h=1.32, col=BLUE, bsize=34, lsize=16, note=None):
    b = box(w, h, color=col, fill="#0F141B")
    bt = fit(M(big, bsize, col, weight=BOLD), w - 0.24)
    lt = fit(T(lab, lsize, FG), w - 0.22)
    g = VGroup(bt, lt)
    if note:
        g.add(fit(T(note, 13, MUTED), w - 0.22))
    g.arrange(DOWN, buff=0.06).move_to(b)
    return VGroup(b, g)


def hbars(rows, maxv, bw=5.4, lw=3.2, size=17, h=0.34, gap=0.16, fmt="{:g}"):
    g = VGroup()
    for i, (lab, v, c) in enumerate(rows):
        y = -i * (h + gap)
        lt = fit(T(lab, size, FG if c not in (DIM, MUTED) else MUTED), lw - 0.14).move_to([-0.14, y, 0], aligned_edge=RIGHT)
        wv = max(v / max(maxv, 1e-6) * bw, 0.05)
        bar = Rectangle(width=wv, height=h, stroke_width=0).set_fill(c, 1).move_to([0, y, 0], aligned_edge=LEFT)
        vt = M(fmt.format(v), size - 1, FG).next_to(bar, RIGHT, buff=0.12)
        g.add(VGroup(lt, bar, vt))
    return g


def card_rows(title, rows, w=6.2, col=BLUE, size=16, tsize=19):
    t = fit(T(title, tsize, col, weight=BOLD), w - 0.4)
    rs = VGroup(*[VGroup(Dot(radius=0.05, color=c or col), fit(T(r, size, FG), w - 0.7)).arrange(RIGHT, buff=0.14) for r, c in rows])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    b = box(w, inner.height + 0.42, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.22, LEFT)
    return VGroup(b, t, rs)


class Base(Scene):
    key = ""

    def setup(self):
        self.camera.background_color = BG
        self.tm = TM[self.key]
        self.t = 0.0
        self.ov = []

    def cue(self, i):
        return self.tm["cues"][min(i, len(self.tm["cues"]) - 1)]["start"]

    def P(self, *anims, rt=0.75, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def W(self, until):
        if until > self.t + 1 / 30:
            self.wait(until - self.t)
            self.t = until

    def finish(self):
        end = self.tm["total"]
        self.W(end - 0.48)
        if self.mobjects:
            self.P(*[FadeOut(m) for m in self.mobjects], rt=0.38)
        self.W(end)
        os.makedirs("build", exist_ok=True)
        json.dump(self.ov, open(f"build/ov_{self.key}.json", "w", encoding="utf-8"), indent=1)

    def top_bar(self, sec, col=BLUE):
        l = T("Cohere Transcribe 2.0 实测", 24, HF, weight=BOLD)
        r = VGroup(Dot(radius=0.05, color=col), T(sec, 19, MUTED)).arrange(RIGHT, buff=0.1)
        g = VGroup(l, r).arrange(RIGHT, buff=0.4).to_corner(UL, buff=0.28)
        ln = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        return VGroup(g, ln)


class S01_Intro(Base):
    key = "S01_Intro"

    def construct(self):
        badge = chip("2026 第 50 周本地部署实测 #1 · Apache-2.0", color=HF, dot=HF, size=20).move_to(UP * 2.85)
        t1 = T("Cohere Transcribe 2.0 + Nano", 48, FG, weight=BOLD).move_to(UP * 1.95)
        t2 = T("消费级 GPU 与纯 CPU 推理性能全实测", 32, BLUE, weight=BOLD).move_to(UP * 1.20)
        self.P(FadeIn(badge, shift=DOWN * 0.1), FadeIn(t1, shift=UP * 0.12), FadeIn(t2, shift=UP * 0.1), rt=0.8)

        self.W(self.cue(3) - 0.1)
        hw_title = T("实测硬件与软件环境", 22, YELLOW, weight=BOLD).move_to(UP * 0.28)
        hw = VGroup(
            stat_card("NVIDIA L4", "Ada Lovelace · 24 GB", w=3.15, h=1.35, col=GREEN, bsize=28, note="300 GB/s 带宽 · 72W TDP"),
            stat_card("12 核 Xeon", "53.0 GB 系统内存", w=3.15, h=1.35, col=BLUE, bsize=28, note="同步测纯 CPU FP32 实时率"),
            stat_card("Ubuntu 24.04", "CUDA 13.0 · 驱动 580.82", w=3.15, h=1.35, col=PURPLE, bsize=26, note="PyTorch 2.14.1 · Transformers 5.27.1"),
            stat_card("2B vs 450M", "双模型全维度对照", w=3.15, h=1.35, col=HF, bsize=28, note="BF16 / FP16 / CPU / 10ms 对齐"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 0.95)
        self.P(FadeIn(hw_title), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in hw], lag_ratio=0.12), rt=0.95)
        self.finish()


class S02_ArchPrecision(Base):
    key = "S02_ArchPrecision"

    def construct(self):
        tb = self.top_bar("模型体量 · BF16 vs FP16 与纯 CPU 实时率", GREEN)
        self.P(FadeIn(tb), rt=0.45)

        cards = VGroup(
            stat_card("2,147.1M", "cohere-transcribe-2.0", w=3.1, h=1.28, col=BLUE, bsize=30, note="BF16 加载 4.59 GB 显存"),
            stat_card("455.9M", "cohere-transcribe-2.0-nano", w=3.1, h=1.28, col=TEAL, bsize=30, note="BF16 加载 1.21 GB 显存"),
            stat_card("16.7 RTFx", "Nano 纯 CPU 30s 音频", w=3.1, h=1.28, col=GREEN, bsize=30, note="12 核 Xeon FP32 仅 1.799s"),
            stat_card("5.9 RTFx", "2B 纯 CPU 30s 音频", w=3.1, h=1.28, col=HF, bsize=30, note="12 核 Xeon FP32 仅 5.111s"),
        ).arrange(RIGHT, buff=0.22).move_to(UP * 2.05)

        self.W(self.cue(1) - 0.1)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in cards[:2]], lag_ratio=0.15), rt=0.7)

        self.W(self.cue(2) - 0.1)
        b_title = T("精度与设备吞吐对照（RTFx 实时倍率，越高越快 · L4 实测）", 21, YELLOW, weight=BOLD).move_to(UP * 0.85)
        bars = hbars([
            ("2B · BF16 · Batch 8 (240s)", 117.1, GREEN),
            ("2B · FP16 · Batch 8 (240s)", 99.9, ORANGE),
            ("2B · BF16 · Batch 1 (30s)", 19.2, BLUE),
            ("2B · FP16 · Batch 1 (30s)", 16.5, MUTED),
            ("Nano · 纯 CPU FP32 (30s)", 16.7, TEAL),
            ("2B · 纯 CPU FP32 (30s)", 5.9, PURPLE),
        ], maxv=130, bw=6.2, lw=3.8, size=17, h=0.34, gap=0.16, fmt="{:.1f}×").move_to(DOWN * 0.95)
        self.P(FadeIn(b_title), FadeIn(bars, shift=RIGHT * 0.12), rt=0.8)

        self.W(self.cue(5) - 0.1)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in cards[2:]], lag_ratio=0.15), rt=0.7)
        self.finish()


class S03_Throughput(Base):
    key = "S03_Throughput"

    def construct(self):
        tb = self.top_bar("音频长度与 Batch 并发扩展曲线（NVIDIA L4 · BF16）", BLUE)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("2B 主模型吞吐扩展（RTFx）", 22, BLUE, weight=BOLD).move_to([-3.4, 2.50, 0])
        b_l = hbars([
            ("b1 · 30s (1.565s)", 19.2, MUTED),
            ("b1 · 60s (1.683s)", 35.7, BLUE),
            ("b4 × 30s (1.686s)", 71.2, TEAL),
            ("b1 · 180s (2.213s)", 81.3, GREEN),
            ("b8 × 30s (2.050s)", 117.1, HF),
        ], maxv=235, bw=3.2, lw=2.3, size=16, h=0.36, gap=0.22, fmt="{:.1f}×").move_to([-3.4, 0.55, 0])

        t_r = T("450M Nano 吞吐扩展（RTFx）", 22, TEAL, weight=BOLD).move_to([3.4, 2.50, 0])
        b_r = hbars([
            ("b1 · 30s (0.817s)", 36.7, MUTED),
            ("b1 · 60s (0.932s)", 64.4, BLUE),
            ("b4 × 30s (0.954s)", 125.8, TEAL),
            ("b1 · 180s (1.181s)", 152.4, GREEN),
            ("b8 × 30s (1.105s)", 217.2, HF),
        ], maxv=235, bw=3.2, lw=2.3, size=16, h=0.36, gap=0.22, fmt="{:.1f}×").move_to([3.4, 0.55, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(t_r), FadeIn(b_r, shift=RIGHT * 0.12), rt=0.8)

        tip = chip("结论：短音频受核函数启动拖累，凑 4–8 路 Batch 吞吐直翻 5–6×（4 分钟音频仅 1.1–2.0 秒）", color=HF, dot=HF, size=17).move_to(DOWN * 2.15)
        self.W(self.cue(5) - 0.1)
        self.P(FadeIn(tip, shift=UP * 0.1), rt=0.6)
        self.finish()


class S04_AlignVRAM(Base):
    key = "S04_AlignVRAM"

    def construct(self):
        tb = self.top_bar("10ms 词级对齐 · 强制对齐与消费级显存红线", PURPLE)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("60 秒音频三模式吞吐对比（RTFx）", 21, PURPLE, weight=BOLD).move_to([-3.45, 2.52, 0])
        b_l = hbars([
            ("2B · 纯转写 (1.683s)", 35.7, BLUE),
            ("2B · +10ms 词级 (1.961s)", 30.6, PURPLE),
            ("2B · 仅强制对齐 (0.214s)", 280.4, GREEN),
            ("Nano · +10ms 词级 (0.975s)", 61.6, TEAL),
            ("Nano · 仅强制对齐 (0.176s)", 340.9, HF),
        ], maxv=370, bw=2.9, lw=2.55, size=15, h=0.34, gap=0.18, fmt="{:.1f}×").move_to([-3.45, 0.72, 0])

        bug_card = card_rows("实测踩坑记录", [
            ("10ms 边界头仅增加 ~16% 耗时，几乎免费附赠", GREEN),
            ("仅强制对齐跳过解码器，速度直接飙升近 8 倍", HF),
            ("Transformers 5.27.1 下 80ms CTC 参数报缺属性，建议用 10ms 头", ORANGE),
        ], w=6.2, col=ORANGE, size=15, tsize=17).move_to([-3.45, -1.68, 0])

        t_r = T("nvidia-smi 实测峰值显存与消费级门槛", 21, GREEN, weight=BOLD).move_to([3.50, 2.52, 0])
        b_r = hbars([
            ("Nano · b1 30s (4GB 卡可跑)", 1.41, TEAL),
            ("Nano · b8 240s (4GB 卡可跑)", 3.00, GREEN),
            ("2B · b1 30s (8GB 卡可跑)", 4.86, BLUE),
            ("2B · b1 180s (8GB 卡可跑)", 5.69, PURPLE),
            ("2B · b8 240s (8GB 卡可跑)", 6.45, HF),
        ], maxv=8.5, bw=3.1, lw=2.55, size=15, h=0.34, gap=0.18, fmt="{:.2f} GB").move_to([3.50, 0.72, 0])

        v_card = card_rows("消费级显存红线结论", [
            ("8 GB 显存（RTX 4060 等）：稳跑 2B BF16 + Batch 8", GREEN),
            ("4 GB 入门独显：稳跑 450M Nano BF16 + Batch 8", TEAL),
            ("无独显纯 CPU：Nano 16.7× / 2B 5.9× 实时", BLUE),
        ], w=6.1, col=GREEN, size=15, tsize=17).move_to([3.50, -1.68, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(bug_card, shift=UP * 0.12), rt=0.65)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(t_r), FadeIn(b_r, shift=RIGHT * 0.12), FadeIn(v_card, shift=UP * 0.12), rt=0.8)
        self.finish()


class S05_QualCmd(Base):
    key = "S05_QualCmd"

    def construct(self):
        tb = self.top_bar("四类真实音频抽检与推荐部署命令", HF)
        self.P(FadeIn(tb), rt=0.45)

        qual = card_rows("四类真实音频实测抽检（2B 与 Nano 全部通过）", [
            ("英文逐字 vs 干净：精准保留/剔除 uh 与重复词 go go", GREEN),
            ("10 秒纯静音检测：2B 与 Nano 均输出空串，0 幻觉", GREEN),
            ("西语自动语种识别：language=None 完整还原标点与语义", BLUE),
            ("真实中英混读音频：精准还原 2026 / Hugging Face / Top 5", HF),
            ("中文 10ms 词级对齐：34 块拼接零漏字（Transformers 5.27.1）", TEAL),
        ], w=6.55, col=GREEN, size=16, tsize=19).move_to([-3.30, 0.35, 0])

        cmd_box = box(6.05, 4.15, color=HF, fill="#0F141B").move_to([3.55, 0.35, 0])
        ct = T("推荐本地部署命令（8GB+ GPU / 纯 CPU）", 19, HF, weight=BOLD).move_to(cmd_box.get_top() + DOWN * 0.38)
        code_lines = [
            "pip install \"transformers[torch,audio]>=5.27.0\"",
            "# 8GB+ 显卡：2B + BF16 + 10ms 词级时间戳",
            "model = AutoModelForSpeechSeq2Seq.from_pretrained(",
            "  \"CohereLabs/cohere-transcribe-2.0\",",
            "  dtype=torch.bfloat16).to(\"cuda\")",
            "# 4GB 显卡 / 纯 CPU：换 450M Nano",
            "# model_id = \"CohereLabs/cohere-transcribe-2.0-nano\"",
            "# 批量转写传 4–8 条音频列表，吞吐直翻 5–6 倍",
        ]
        cl = VGroup(*[fit(M(line, 15, GREEN if line.startswith("#") else FG), 5.55) for line in code_lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        cl.move_to(cmd_box.get_center() + DOWN * 0.24).align_to(cmd_box.get_left() + RIGHT * 0.25, LEFT)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(qual, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(6) - 0.1)
        self.P(FadeIn(cmd_box), FadeIn(ct), FadeIn(cl, shift=UP * 0.1), rt=0.8)
        self.finish()
