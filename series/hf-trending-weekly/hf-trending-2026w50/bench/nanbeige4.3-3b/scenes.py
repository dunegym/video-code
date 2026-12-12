"""Nanbeige4.3-3B 实测场景——Manim CE 1080p30。"""
import json
import os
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


def stat_card(big, lab, w=3.1, h=1.32, col=BLUE, bsize=32, lsize=16, note=None):
    b = box(w, h, color=col, fill="#0F141B")
    bt = fit(M(big, bsize, col, weight=BOLD), w - 0.24)
    lt = fit(T(lab, lsize, FG), w - 0.22)
    g = VGroup(bt, lt)
    if note:
        g.add(fit(T(note, 13, MUTED), w - 0.22))
    g.arrange(DOWN, buff=0.06).move_to(b)
    return VGroup(b, g)


def hbars(rows, maxv, bw=5.0, lw=2.8, size=16, h=0.33, gap=0.16, fmt="{:g}"):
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

    def top_bar(self, sec, col=GREEN):
        l = T("Nanbeige4.3-3B 实测", 24, HF, weight=BOLD)
        r = VGroup(Dot(radius=0.05, color=col), T(sec, 19, MUTED)).arrange(RIGHT, buff=0.1)
        g = VGroup(l, r).arrange(RIGHT, buff=0.4).to_corner(UL, buff=0.28)
        ln = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        return VGroup(g, ln)


class S01_Intro(Base):
    key = "S01_Intro"

    def construct(self):
        badge = chip("2026 第 50 周本地部署实测 #2 · Apache-2.0", color=GREEN, dot=GREEN, size=20).move_to(UP * 2.85)
        t1 = T("Nanbeige4.3-3B 循环 Transformer", 46, FG, weight=BOLD).move_to(UP * 1.95)
        t2 = T("四档 GGUF · 128K 长上下文与显存红线全实测", 30, HF, weight=BOLD).move_to(UP * 1.18)
        self.P(FadeIn(badge, shift=DOWN * 0.1), FadeIn(t1, shift=UP * 0.12), FadeIn(t2, shift=UP * 0.1), rt=0.8)

        self.W(self.cue(3) - 0.1)
        hw_title = T("实测硬件与引擎环境", 22, YELLOW, weight=BOLD).move_to(UP * 0.25)
        hw = VGroup(
            stat_card("NVIDIA L4", "Ada Lovelace · 24 GB", w=3.15, h=1.35, col=GREEN, bsize=28, note="300 GB/s 带宽 · 72W TDP"),
            stat_card("llama.cpp", "源码编译 CUDA sm_89", w=3.15, h=1.35, col=BLUE, bsize=26, note="rev a4b2f3b · 官方四档 GGUF"),
            stat_card("Ubuntu 24.04", "CUDA 13.0 · 驱动 580.82", w=3.15, h=1.35, col=PURPLE, bsize=26, note="12 核 Xeon · 53 GB RAM"),
            stat_card("0 → 128K", "长上下文 + KV 量化", w=3.15, h=1.35, col=HF, bsize=28, note="含 Thinking / Non-Thinking 抽检"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 0.98)
        self.P(FadeIn(hw_title), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in hw], lag_ratio=0.12), rt=0.95)
        self.finish()


class S02_QuantLoop(Base):
    key = "S02_QuantLoop"

    def construct(self):
        tb = self.top_bar("四档 GGUF 速度梯度与循环层带宽成因（NVIDIA L4）", GREEN)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("生成解码速度 tg128（tok/s · FA=1）", 21, GREEN, weight=BOLD).move_to([-3.45, 2.52, 0])
        b_l = hbars([
            ("Q4_K_M (2.79 GB)", 52.2, GREEN),
            ("Q6_K (3.72 GB)", 40.4, HF),
            ("Q8_0 (4.43 GB)", 32.9, BLUE),
            ("BF16 (8.34 GB)", 18.6, ORANGE),
        ], maxv=60, bw=3.1, lw=2.3, size=16, h=0.38, gap=0.22, fmt="{:.1f}").move_to([-3.45, 0.72, 0])

        t_r = T("预填充速度 pp512（tok/s · FA=1）", 21, BLUE, weight=BOLD).move_to([3.45, 2.52, 0])
        b_r = hbars([
            ("Q8_0 (4.43 GB)", 3340.9, BLUE),
            ("Q4_K_M (2.79 GB)", 3257.5, GREEN),
            ("Q6_K (3.72 GB)", 2923.9, HF),
            ("BF16 (8.34 GB)", 2880.4, PURPLE),
        ], maxv=3800, bw=3.1, lw=2.3, size=16, h=0.38, gap=0.22, fmt="{:.0f}").move_to([3.45, 0.72, 0])

        why = card_rows("为什么 2.79 GB 权重只跑 52.2 tok/s？（循环架构物理代价）", [
            ("普通 3B Q4 在 300 GB/s 带宽上可达 ~100 tok/s，但循环层每 token 反复读取权重", HF),
            ("相当于用 3B 显存换出 6B–8B 稠密模型的有效带宽消耗与推理深度", GREEN),
            ("Transformers 5.27.1 直接加载自定义远程代码报错，现阶段优先用 llama.cpp GGUF", ORANGE),
        ], w=12.8, col=HF, size=16, tsize=18).move_to(DOWN * 1.65)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), FadeIn(t_r), FadeIn(b_r, shift=RIGHT * 0.12), rt=0.85)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(why, shift=UP * 0.12), rt=0.7)
        self.finish()


class S03_Params128K(Base):
    key = "S03_Params128K"

    def construct(self):
        tb = self.top_bar("推理参数消融与 0 → 128K 长上下文衰减（Q6_K）", BLUE)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("Q6_K 参数消融（FA / KV 量化）", 21, BLUE, weight=BOLD).move_to([-3.45, 2.52, 0])
        b_l = hbars([
            ("FA OFF · f16 (pp)", 2315.4, RED),
            ("FA ON · f16 (pp)", 2868.4, GREEN),
            ("FA ON · q8/q5 (pp)", 2736.3, HF),
            ("FA ON · q8/q8 (pp)", 2746.5, BLUE),
            ("FA ON · q4/q4 (pp)", 2762.5, TEAL),
        ], maxv=3200, bw=2.9, lw=2.4, size=15, h=0.33, gap=0.18, fmt="{:.0f}").move_to([-3.45, 0.72, 0])

        c_l = card_rows("参数调优结论", [
            ("-fa on 预填充直涨 +23.9%，解码 +5%，无条件必开", GREEN),
            ("官方配对 KV q8_0/q5_1 解码仅降 3.5% (40.2→38.8)", HF),
        ], w=6.1, col=BLUE, size=15, tsize=17).move_to([-3.45, -1.65, 0])

        t_r = T("128K 深度解码衰减 tg64（tok/s · q8/q5）", 21, ORANGE, weight=BOLD).move_to([3.45, 2.52, 0])
        b_r = hbars([
            ("0K (pp 2,751)", 38.9, GREEN),
            ("4K (pp 2,052)", 29.4, TEAL),
            ("16K (pp 1,072)", 18.3, BLUE),
            ("32K (pp 660)", 11.1, HF),
            ("64K (pp 366)", 6.3, ORANGE),
            ("128K (pp 192)", 3.2, RED),
        ], maxv=44, bw=3.0, lw=2.2, size=15, h=0.30, gap=0.15, fmt="{:.1f}").move_to([3.45, 0.65, 0])

        c_r = card_rows("长上下文衰减成因", [
            ("循环层每次迭代均需扫描全量稠密 KV Cache", ORANGE),
            ("日常本地智能体窗口控在 32K–64K 体验最均衡", GREEN),
        ], w=6.1, col=ORANGE, size=15, tsize=17).move_to([3.45, -1.65, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), FadeIn(c_l, shift=UP * 0.1), rt=0.8)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(t_r), FadeIn(b_r, shift=RIGHT * 0.12), FadeIn(c_r, shift=UP * 0.1), rt=0.8)
        self.finish()


class S04_VRAMRedline(Base):
    key = "S04_VRAMRedline"

    def construct(self):
        tb = self.top_bar("消费级显存红线实测（llama-server + nvidia-smi）", HF)
        self.P(FadeIn(tb), rt=0.45)

        t_b = T("实测总显存占用（GB · 越低越省）", 22, HF, weight=BOLD).move_to([0, 2.55, 0])
        bars = hbars([
            ("Q4_K_M · 32K · q5_1 (8GB 卡稳跑)", 5.11, GREEN),
            ("Q6_K · 32K · f16 (12GB 卡稳跑)", 9.20, TEAL),
            ("Q4_K_M · 128K · q5_1 (12GB 卡塞满 128K!)", 11.77, BLUE),
            ("Q6_K · 128K · q8/q5 · np4 (16GB 卡)", 14.15, PURPLE),
            ("Q6_K · 128K · q8/q5 · np1 (16GB 甜点)", 14.24, HF),
            ("Q8_0 · 128K · q8/q8 (24GB 卡稳跑)", 16.62, ORANGE),
        ], maxv=20.0, bw=6.0, lw=4.5, size=16, h=0.34, gap=0.16, fmt="{:.2f} GB").move_to([0, 0.52, 0])

        oom = chip("避坑红线：Q6_K + 128K + f16 KV 与 BF16 + 128K 在 24 GB L4 上均直接 OOM，128K 必须开 KV 量化！", color=RED, dot=RED, size=16).move_to(DOWN * 1.95)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(oom, shift=UP * 0.1), rt=0.6)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(t_b), FadeIn(bars, shift=RIGHT * 0.12), rt=0.9)
        self.finish()


class S05_QualCmd(Base):
    key = "S05_QualCmd"

    def construct(self):
        tb = self.top_bar("效果抽检（Q6_K）与消费级一键部署命令", GREEN)
        self.P(FadeIn(tb), rt=0.45)

        qual = card_rows("四组真实任务抽检（Thinking vs Non-Thinking）", [
            ("数学工程题（Thinking）：17.72s / 657 tok，准确答对 18 小时", GREEN),
            ("数学工程题（Non-Thinking）：9.02s / 336 tok，提速近 2× 同样答对", HF),
            ("Python O(1) LRU Cache：写满 1024 tok 截断且多引未用 import，偏啰嗦", ORANGE),
            ("PowerShell 5.1 管道查大文件：9.55s 给出合法可运行命令，日常无硬伤", BLUE),
        ], w=6.55, col=GREEN, size=16, tsize=18).move_to([-3.30, 0.35, 0])

        cmd_box = box(6.05, 4.25, color=HF, fill="#0F141B").move_to([3.55, 0.35, 0])
        ct = T("16 GB 显卡 128K 甜点一键命令（Q6_K）", 19, HF, weight=BOLD).move_to(cmd_box.get_top() + DOWN * 0.38)
        code_lines = [
            "llama-server \\",
            "  -hf Nanbeige/Nanbeige4.3-3B-GGUF:Q6_K \\",
            "  -ngl 99 -fa on -c 131072 \\",
            "  -ctk q8_0 -ctv q5_1 -np 1 --jinja \\",
            "  --reasoning-format deepseek",
            "# 12 GB 显卡 128K：换 :Q4_K_M + -ctk q5_1 -ctv q5_1",
            "# 8 GB 显卡：换 :Q4_K_M + -c 32768 (仅占 5.11 GB)",
            "# 快速模式传 enable_thinking=false 提速近 2 倍",
        ]
        cl = VGroup(*[fit(M(line, 15, GREEN if line.startswith("#") else FG), 5.55) for line in code_lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        cl.move_to(cmd_box.get_center() + DOWN * 0.24).align_to(cmd_box.get_left() + RIGHT * 0.25, LEFT)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(qual, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(cmd_box), FadeIn(ct), FadeIn(cl, shift=UP * 0.1), rt=0.8)
        self.finish()
