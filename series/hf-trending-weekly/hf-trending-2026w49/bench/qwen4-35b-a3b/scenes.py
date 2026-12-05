"""Qwen4-35B-A3B 本地部署与 128K 推理性能实测 —— Manim CE 场景。"""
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
D = json.load(open("data.json", encoding="utf-8"))
AV_PATH = "../../assets/proc/av_qwen4.png"
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, DIM = "#E6EDF3", "#8B949E", "#6E7681"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
HF = "#FFD21E"

def T(s, size=26, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)

def M(s, size=22, color=FG, **kw):
    return Text(s, font=MONO, font_size=size, color=color, **kw)

def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m

def box(w, h, color=BORDER, fill=PANEL, r=0.16, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)

def chip(text, color=MUTED, dot=None, size=18, fg=FG):
    t = T(text, size, fg)
    inner = VGroup(Dot(radius=0.055, color=dot), t).arrange(RIGHT, buff=0.1) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.34, height=max(0.42, inner.height + 0.18), corner_radius=0.18,
                         stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)

def hbars(rows, maxv, bw=3.6, lw=2.5, size=17, h=0.30, gap=0.15, fmt="{:g}"):
    g = VGroup()
    for i, (lab, v, c) in enumerate(rows):
        y = -i * (h + gap)
        lt = fit(T(lab, size, FG if c not in (DIM, MUTED) else MUTED), lw - 0.12).move_to([-0.14, y, 0], aligned_edge=RIGHT)
        wv = max(v / maxv * bw, 0.04)
        bar = Rectangle(width=wv, height=h, stroke_width=0).set_fill(c, 1).move_to([0, y, 0], aligned_edge=LEFT)
        vt = M(fmt.format(v), size - 1, FG).next_to(bar, RIGHT, buff=0.1)
        g.add(VGroup(lt, bar, vt))
    return g

def grow(rows, lag=0.08):
    return LaggedStart(*[AnimationGroup(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])) for r in rows], lag_ratio=lag)

def stat_card(big, lab, w=2.9, h=1.45, col=BLUE, bsize=34, lsize=16, note=None):
    b = box(w, h, color=col, fill="#0F141B")
    fn = T if any(ord(ch) > 127 for ch in big) else M
    bt = fit(fn(big, bsize, col, weight=BOLD), w - 0.3)
    lt = fit(T(lab, lsize, FG), w - 0.25)
    g = VGroup(bt, lt)
    if note:
        g.add(fit(T(note, 13, MUTED), w - 0.25))
    g.arrange(DOWN, buff=0.08).move_to(b)
    return VGroup(b, g)

def card_rows(title, rows, w, col=BLUE, size=17, tsize=20):
    t = fit(T(title, tsize, col, weight=BOLD), w - 0.5)
    rs = VGroup(*[VGroup(Dot(radius=0.055, color=c or col), fit(T(r, size, FG), w - 0.85)).arrange(RIGHT, buff=0.16) for r, c in rows])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
    b = box(w, inner.height + 0.48, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.28, LEFT)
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
    def P(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt
    def W(self, until):
        if until > self.t + 1 / 30:
            self.wait(until - self.t)
            self.t = until
    def finish(self):
        end = self.tm["total"]
        self.W(end - 0.55)
        self.P(*[FadeOut(m) for m in self.mobjects], rt=0.45)
        self.W(end)
        os.makedirs("build", exist_ok=True)
        json.dump(self.ov, open(f"build/ov_{self.key}.json", "w", encoding="utf-8"), indent=1)
    def head(self, section, color=BLUE):
        av = ImageMobject(AV_PATH).scale_to_fit_height(0.46)
        nm = M("Qwen/Qwen4-35B-A3B", 23, FG, weight=BOLD)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 18, MUTED)).arrange(RIGHT, buff=0.1)
        g = Group(av, nm, sec).arrange(RIGHT, buff=0.22).to_corner(UL, buff=0.3)
        line = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        h = Group(g, line)
        self.P(FadeIn(h), rt=0.4)
        return h


class S0_Intro(Base):
    key = "S0_Intro"
    def construct(self):
        av = ImageMobject(AV_PATH).scale_to_fit_height(1.15)
        t1 = T("Qwen4-35B-A3B", 58, FG, weight=BOLD)
        t2 = T("消费级 12–16 GB 显卡 · 128K 实机压测", 38, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        top = Group(av, tt).arrange(RIGHT, buff=0.42).move_to(UP * 1.95)
        date = chip("2026-12-05 · 第 49 周热榜 #1 实测 · NVIDIA L4 24GB", color=HF, size=20).next_to(top, DOWN, buff=0.32)
        self.P(FadeIn(top, shift=UP * 0.2), FadeIn(date), rt=0.8)

        self.W(self.cue(1) - 0.15)
        cards = VGroup(
            stat_card("71.2", "UD-IQ2_XXS 解码 tok/s", 3.0, 1.55, GREEN, 38, 16, "预填充 2,440 tok/s"),
            stat_card("10.88 GiB", "128K 最低显存 (IQ1_S)", 3.0, 1.55, BLUE, 34, 16, "稳压 12 GB 消费卡"),
            stat_card("15.32 GiB", "128K + MTP 满配显存", 3.0, 1.55, HF, 34, 16, "稳压 16 GB 消费卡"),
            stat_card("2.60×", "MTP 工具调用提速", 3.0, 1.55, PURPLE, 38, 16, "14.4 → 37.4 tok/s"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 1.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.0)
        self.finish()


class S1_Hardware(Base):
    key = "S1_Hardware"
    def construct(self):
        self.head("硬件画像 · 引擎与双分片内存卸载", BLUE)
        c1 = card_rows("测试硬件与系统环境", [
            ("GPU：NVIDIA L4（23,034 MiB，Ada sm_89，300 GB/s，72W TDP）", HF),
            ("CPU / 内存：12 核 Intel Xeon @ 2.20GHz · 52 GiB RAM", BLUE),
            ("系统：Ubuntu 24.04.4 LTS · Linux 6.6 · CUDA 13.0 · 驱动 580.82", TEAL),
            ("引擎：llama.cpp 1.1.1-dev（0a06981，sm_89 原生编译）", GREEN),
        ], 6.4, col=BLUE, size=16, tsize=20).move_to([-3.45, 0.9, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)

        self.W(self.cue(2) - 0.15)
        c2 = card_rows("Unsloth GGUF 双分片架构（为什么能进消费卡）", [
            ("分片 1（GPU 显存）：35B MoE 主干（9.75 – 17.21 GB）", GREEN),
            ("分片 2（CPU 内存）：20B n-gram 词表（11.52 GB IQ4_NL）", HF),
            ("查表零算力开销：n-gram 常驻 RAM，不挤占宝贵显存", TEAL),
            ("额外可选：2.01 GB Q8_0 MTP 投机草稿头", PURPLE),
        ], 6.2, col=HF, size=16, tsize=20).move_to([3.55, 0.9, 0])
        note = T("注：三档量化共享同一份 11.52 GB IQ4_NL n-gram 词表分片", 16, MUTED).move_to([0, -2.5, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), FadeIn(note), rt=0.75)
        self.finish()


class S2_Quants(Base):
    key = "S2_Quants"
    def construct(self):
        self.head("三档量化实测 · 发现 15 倍预填充内核坑", ORANGE)
        t1 = T("预填充速度 pp2048（tok/s，fa=1，ngl=99）", 19, HF, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("UD-IQ1_S (9.75G)", 160.23, RED),
            ("UD-IQ2_XXS (11.88G)", 2439.87, GREEN),
            ("UD-IQ3_XXS (17.21G)", 165.15, RED),
        ], 2600, bw=3.4, lw=2.5, size=16, h=0.38, gap=0.22).move_to([-3.65, 1.05, 0])

        t2 = T("解码速度 tg128（tok/s，0 深度）", 19, BLUE, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("UD-IQ1_S (9.75G)", 53.56, BLUE),
            ("UD-IQ2_XXS (11.88G)", 71.19, HF),
            ("UD-IQ3_XXS (17.21G)", 46.22, MUTED),
        ], 80, bw=3.4, lw=2.5, size=16, h=0.38, gap=0.22).move_to([3.45, 1.05, 0])

        self.P(FadeIn(t1), grow(b1), FadeIn(t2), grow(b2), rt=1.0)
        self.W(self.cue(2) - 0.15)
        warn = card_rows("核心发现：IQ2_XXS 命中高速 CUDA MMQ 路径", [
            ("UD-IQ2_XXS 预填充 2,440 tok/s，比 IQ1_S / IQ3_XXS（~160）快 15.2 倍", GREEN),
            ("解码 71.19 tok/s 同样全场最高，远超更小的 IQ1_S（53.56）", HF),
            ("选型结论：16 GB 显卡首选 UD-IQ2_XXS；仅 12 GB 刚需再降级 IQ1_S", ORANGE),
        ], 12.6, col=ORANGE, size=17, tsize=20).move_to([0, -1.65, 0])
        self.P(FadeIn(warn, shift=UP * 0.15), rt=0.7)
        self.finish()


class S3_Params_128K(Base):
    key = "S3_Params_128K"
    def construct(self):
        self.head("参数调优与 0 → 128K 长上下文衰减（UD-IQ2_XXS）", TEAL)
        t1 = T("Flash Attention & Batch 调优（pp2048）", 19, BLUE, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("FA OFF (d=4K)", 1441.88, RED),
            ("FA ON (d=4K)", 2359.08, BLUE),
            ("b512 / ub256", 1829.21, MUTED),
            ("b1024 / ub512", 2378.15, TEAL),
            ("b2048 / ub1024", 2536.27, GREEN),
        ], 2700, bw=3.3, lw=2.2, size=16, h=0.30, gap=0.14).move_to([-3.65, 0.85, 0])
        kv_note = card_rows("KV Cache 量化速度对比（d=4096）", [
            ("f16: 67.41  |  q8_0: 66.00  |  q4_0: 66.04 tok/s", HF),
            ("速度损耗仅 ~2%，推荐无脑开 q8_0 省显存", GREEN),
        ], 6.3, col=TEAL, size=16, tsize=19).move_to([-3.55, -1.75, 0])
        self.P(FadeIn(t1), grow(b1), rt=0.95)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(kv_note, shift=UP * 0.15), rt=0.6)

        self.W(self.cue(2) - 0.15)
        t2 = T("0 → 128K 上下文解码衰减（tg128, q8_0 KV）", 19, HF, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("0 tokens", 69.04, GREEN),
            ("4K tokens", 66.51, GREEN),
            ("16K tokens", 46.98, BLUE),
            ("32K tokens", 43.44, BLUE),
            ("64K tokens", 38.14, TEAL),
            ("128K 满载", 29.54, HF),
        ], 75, bw=3.4, lw=1.8, size=16, h=0.30, gap=0.14, fmt="{:.2f}").move_to([3.55, 0.65, 0])
        c2 = note_line_box = chip("3×Gated DeltaNet + 1×稀疏注意：128K 满载仍稳守 29.5 tok/s", color=HF, dot=HF, size=16).move_to([3.55, -2.05, 0])
        fit(c2, 6.2)
        self.P(FadeIn(t2), grow(b2), FadeIn(c2), rt=1.0)
        self.finish()


class S4_VRAM(Base):
    key = "S4_VRAM"
    def construct(self):
        self.head("128K 实测显存红线（llama-server + nvidia-smi）", HF)
        t = T("各配置满载 128K（131,072）总显存占用（GiB）", 21, FG, weight=BOLD).move_to([0, 2.55, 0])
        bars = hbars([
            ("UD-IQ1_S · q8 · np=1（12GB 稳过）", 10.88, GREEN),
            ("UD-IQ2_XXS · q4 · np=1（12GB 边缘）", 12.07, ORANGE),
            ("UD-IQ2_XXS · q8 · np=1（16GB 主力）", 12.86, BLUE),
            ("UD-IQ2_XXS · q8 · np=4（4 并发）", 12.95, TEAL),
            ("UD-IQ2_XXS · f16 · np=1", 14.04, MUTED),
            ("UD-IQ2_XXS · q8 + MTP（16GB 满配）", 15.32, HF),
            ("UD-IQ3_XXS · q8 · np=1（24GB 档）", 17.83, PURPLE),
        ], 20.0, bw=5.6, lw=4.8, size=17, h=0.33, gap=0.16, fmt="{:.2f} GiB").move_to([0.2, 0.25, 0])
        self.P(FadeIn(t), grow(bars), rt=1.1)

        self.W(self.cue(2) - 0.15)
        foot = chip("实测结论：12GB 卡用 IQ1_S (10.88G) · 16GB 卡用 IQ2_XXS+MTP (15.32G) · 24GB 卡用 IQ3_XXS (17.83G)", color=HF, dot=HF, size=17).move_to([0, -2.55, 0])
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()


class S5_MTP_Quality(Base):
    key = "S5_MTP_Quality"
    def construct(self):
        self.head("MTP 投机解码加速与四项真实任务抽检", PURPLE)
        t1 = T("MTP OFF vs MTP ON（n_max=3, p_min=0.1）", 19, PURPLE, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("工具调用 OFF", 14.38, MUTED),
            ("工具调用 +MTP (2.60×)", 37.35, GREEN),
            ("Python 编码 OFF", 50.06, MUTED),
            ("Python 编码 +MTP (1.27×)", 63.51, HF),
            ("数学推理 +MTP (1.07×)", 53.79, BLUE),
            ("中文问答 +MTP (1.08×)", 52.95, TEAL),
        ], 70, bw=3.1, lw=2.8, size=16, h=0.30, gap=0.15, fmt="{:.1f}").move_to([-3.65, 0.55, 0])
        self.P(FadeIn(t1), grow(b1), rt=1.0)

        self.W(self.cue(1) - 0.15)
        c1 = card_rows("四项真实任务质量抽检（UD-IQ2_XXS）", [
            ("工具调用 PASS：精准触发 get_weather(Tokyo, fahrenheit)", GREEN),
            ("Python 编码 PASS：手写 __slots__ 双向链表 O(1) LRU", GREEN),
            ("数学推理 注意：512 输出预算被默认思考链全部吃光", ORANGE),
            ("中文问答 注意：同上，正文未及输出即触发长度截断", ORANGE),
        ], 6.3, col=ORANGE, size=16, tsize=19).move_to([3.55, 0.9, 0])
        self.P(FadeIn(c1, shift=LEFT * 0.2), rt=0.7)

        self.W(self.cue(3) - 0.15)
        tip = chip("避坑建议：实战 max_tokens 至少设 ≥2048，或对简单任务显式关闭思考模式", color=RED, dot=RED, size=17).move_to([0, -2.55, 0])
        fit(tip, 12.8)
        self.P(FadeIn(tip, shift=UP * 0.15), rt=0.6)
        self.finish()


class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        t = T("Qwen4-35B-A3B · 消费级推荐部署方案", 34, FG, weight=BOLD).to_edge(UP, buff=0.55)
        self.P(FadeIn(t, shift=DOWN * 0.15), rt=0.6)
        cards = VGroup(
            card_rows("12 GB 消费卡方案", [
                ("模型：UD-IQ1_S (9.75 GB)", BLUE),
                ("配置：128K + q8_0 + np=1", FG),
                ("实测显存：10.88 GiB", GREEN),
            ], 4.1, col=BLUE, size=16, tsize=20),
            card_rows("16 GB 消费卡甜点（首选）", [
                ("模型：UD-IQ2_XXS + MTP Q8", HF),
                ("配置：128K + q8_0 + n_max=3", FG),
                ("显存 15.32 GiB · 编码 63.5 tok/s", GREEN),
            ], 4.3, col=HF, size=16, tsize=20),
            card_rows("24 GB 消费卡方案", [
                ("模型：UD-IQ3_XXS (17.21 GB)", PURPLE),
                ("配置：128K + q8_0 + np=1", FG),
                ("实测显存：17.83 GiB", GREEN),
            ], 4.1, col=PURPLE, size=16, tsize=20),
        ).arrange(RIGHT, buff=0.22).move_to(UP * 0.65)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.15), rt=0.95)

        self.W(self.cue(1) - 0.15)
        cmd_box = card_rows("16 GB 满配启动命令（注意新版参数名与 ≥24GB 内存）", [
            ("llama-server -m Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf -md mtp-Qwen4-35B-A3B-Q8_0.gguf", TEAL),
            ("-ngl 99 -fa on -c 131072 -np 1 -ctk q8_0 -ctv q8_0 --spec-draft-n-max 3 --spec-draft-p-min 0.1", HF),
        ], 12.8, col=GREEN, size=15, tsize=19).move_to(DOWN * 1.85)
        self.P(FadeIn(cmd_box, shift=UP * 0.15), rt=0.7)
        self.finish()
