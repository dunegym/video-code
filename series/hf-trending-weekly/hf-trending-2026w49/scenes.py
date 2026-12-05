"""Hugging Face 本周热门 Top 5（2026 第 49 周）—— Manim CE 场景。
时间轴由 timing.json（MiniMax 语音对齐时间戳）驱动。"""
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
DATA = DJ["items"]
A = "assets/proc/"
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, DIM = "#E6EDF3", "#8B949E", "#6E7681"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
HF = "#FFD21E"

INFO = {
    "qwen4": dict(
        chips=["image-text-to-text", "Apache-2.0", "原榜 #1 · 含 7 衍生仓"],
        what="35B-A3B 混合线性/稀疏注意 · 原生 1M 上下文",
        note="含 20B n-gram 词表 + 2B MTP · 进入本周本地实测队列",
    ),
    "ergo": dict(
        chips=["text-generation", "1.1T-A55B MoE", "原榜 #2 · 626 GB"],
        what="亚马逊前沿开源代码与长程智能体大模型",
        note="支持免费商用 · 需 8×H200 多卡 · 不进入消费级实测",
    ),
    "svg": dict(
        chips=["image-text-to-text", "MIT", "原榜 #3 · 6.69 GB"],
        what="基于 DeepSeek-OCR 的 0.5B 激活图转 SVG 模型",
        note="2048×2048 压缩至 1024 视觉 token · 进入本周实测队列",
    ),
    "kandinsky": dict(
        chips=["image-to-image", "MIT", "原榜 #7 · 8.13 GB"],
        what="无提示词 ×1 / ×2 / ×4 扩散图像增强与超分",
        note="零文本条件烘焙 + FLUX.1 VAE · 进入本周本地实测队列",
    ),
    "docling": dict(
        chips=["image-text-to-text", "Apache-2.0", "原榜 #8 · 5.38 GB"],
        what="IBM 2.2B 端到端文档解析 · 原生输出 DocLang",
        note="SigLIP2 + Granite 4.0 + 3 层 MTP · 进入本周实测队列",
    ),
}
PIDS = ["qwen4", "ergo", "svg", "kandinsky", "docling"]


def T(s, size=28, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)

def M(s, size=24, color=FG, **kw):
    return Text(s, font=MONO, font_size=size, color=color, **kw)

def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m

def box(w, h, color=BORDER, fill=PANEL, r=0.16, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)

def node(label, w=2.0, h=0.82, color=BLUE, size=20, sub=None, subsize=15):
    b = box(w, h, color=color, fill="#0F141B")
    t = T(label, size, FG, weight=BOLD)
    g = VGroup(t, T(sub, subsize, MUTED)).arrange(DOWN, buff=0.06) if sub else t
    fit(g, w - 0.22)
    if g.height > h - 0.14:
        g.scale_to_fit_height(h - 0.14)
    g.move_to(b)
    return VGroup(b, g)

def chip(text, color=MUTED, dot=None, size=19, font=FONT, fg=FG):
    t = Text(text, font=font, font_size=size, color=fg)
    inner = VGroup(Dot(radius=0.06, color=dot), t).arrange(RIGHT, buff=0.1) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.34, height=max(0.42, inner.height + 0.18), corner_radius=0.18,
                         stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)

def avatar(pid, h=0.5):
    im = ImageMobject(A + f"av_{pid}.png").scale_to_fit_height(h)
    return Group(im, SurroundingRectangle(im, buff=0, color=BORDER, stroke_width=1.5, corner_radius=0.06))

def heart(s=0.28, color=RED):
    c1 = Circle(radius=s * 0.28).set_fill(color, 1).set_stroke(width=0).shift(LEFT * s * 0.2 + UP * s * 0.1)
    c2 = c1.copy().shift(RIGHT * s * 0.4)
    sq = Square(side_length=s * 0.56).set_fill(color, 1).set_stroke(width=0).rotate(PI / 4).shift(DOWN * s * 0.12)
    return VGroup(c1, c2, sq)

def down_icon(s=0.28, color=BLUE):
    return VGroup(
        Line(UP * s * 0.5, DOWN * s * 0.2, color=color, stroke_width=4.5),
        Triangle(color=color).set_fill(color, 1).set_stroke(width=0).scale(s * 0.28).rotate(PI).shift(DOWN * s * 0.25),
        Line(LEFT * s * 0.4 + DOWN * s * 0.5, RIGHT * s * 0.4 + DOWN * s * 0.5, color=color, stroke_width=4.5),
    )

def trend_icon(s=0.28, color=GREEN):
    return VMobject(color=color, stroke_width=4.5).set_points_as_corners(
        [np.array([-0.5, -0.4, 0]) * s, np.array([-0.15, 0.0, 0]) * s, np.array([0.1, -0.2, 0]) * s, np.array([0.5, 0.4, 0]) * s]
    )

def hbars(rows, maxv, bw=3.8, lw=2.6, size=18, h=0.30, gap=0.14, fmt="{:g}", base=0.0):
    g = VGroup()
    for i, (lab, v, c) in enumerate(rows):
        y = -i * (h + gap)
        lt = fit(T(lab, size, FG if c not in (DIM, MUTED) else MUTED), lw - 0.12).move_to([-0.14, y, 0], aligned_edge=RIGHT)
        wv = 0.02 if v is None else max((v - base) / (maxv - base) * bw, 0.02)
        bar = Rectangle(width=wv, height=h, stroke_width=0).set_fill(c, 1).move_to([0, y, 0], aligned_edge=LEFT)
        vt = M("–" if v is None else fmt.format(v), size - 1, FG).next_to(bar, RIGHT, buff=0.1)
        g.add(VGroup(lt, bar, vt))
    return g

def grow(rows, lag=0.08):
    return LaggedStart(*[AnimationGroup(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])) for r in rows], lag_ratio=lag)

def stat_card(big, lab, w=2.7, h=1.35, col=BLUE, bsize=34, lsize=17, note=None):
    b = box(w, h, color=col, fill="#0F141B")
    fn = T if any(ord(ch) > 127 for ch in big) else M
    bt = fit(fn(big, bsize, col, weight=BOLD), w - 0.3)
    lt = fit(T(lab, lsize, FG), w - 0.25)
    g = VGroup(bt, lt)
    if note:
        g.add(fit(T(note, 13, MUTED), w - 0.25))
    g.arrange(DOWN, buff=0.08).move_to(b)
    return VGroup(b, g)

def card_rows(title, rows, w, col=BLUE, size=19, tsize=22):
    t = fit(T(title, tsize, col, weight=BOLD), w - 0.5)
    rs = VGroup(*[VGroup(Dot(radius=0.055, color=c or col), fit(T(r, size, FG), w - 0.85)).arrange(RIGHT, buff=0.16) for r, c in rows])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    b = box(w, inner.height + 0.52, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.28, LEFT)
    return VGroup(b, t, rs)

def note_line(s, w=6.3, size=17):
    return fit(T(s, size, MUTED), w)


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
    def header(self, pid, section, color=BLUE):
        d = DATA[pid]
        av = avatar(pid, 0.48)
        rk = T(f"#{d['rank']}", 32, YELLOW, weight=BOLD)
        nm = fit(M(d["repo"], 23, FG), 7.8)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 18, MUTED)).arrange(RIGHT, buff=0.1)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.2).to_corner(UL, buff=0.3)
        line = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        return Group(g, line)
    def head(self, pid, section, color=BLUE):
        h = self.header(pid, section, color)
        self.P(FadeIn(h), rt=0.4)
        return h
    def counter(self, label, value, color, icon, w=2.02):
        b = box(w, 1.2)
        lab = T(label, 17, MUTED).move_to(b.get_top() + DOWN * 0.26)
        vt = ValueTracker(0)
        num = always_redraw(
            lambda: fit(M(f"{int(vt.get_value()):,}", 30, color, weight=BOLD), w - 0.72)
            .move_to(b.get_center() + DOWN * 0.18 + RIGHT * 0.18)
        )
        ic = always_redraw(lambda: icon().next_to(num, LEFT, buff=0.12))
        return VGroup(b, lab, num, ic), vt.animate(rate_func=rate_functions.ease_out_cubic).set_value(value)


# ───────────────────────────── S0 开场
class S0_Intro(Base):
    key = "S0_Intro"
    def construct(self):
        face = Circle(radius=0.58).set_fill(HF, 1).set_stroke(width=0)
        eyes = VGroup(*[Ellipse(width=0.11, height=0.19).set_fill("#3A2A00", 1).set_stroke(width=0).move_to(face.get_center() + [dx, 0.14, 0]) for dx in (-0.21, 0.21)])
        mouth = Arc(radius=0.28, start_angle=PI * 1.15, angle=PI * 0.7, color="#3A2A00", stroke_width=5.5).move_to(face.get_center() + DOWN * 0.18)
        hands = VGroup(*[Circle(radius=0.16).set_fill("#F4B400", 1).set_stroke(width=0).move_to(face.get_center() + [dx, -0.4, 0]) for dx in (-0.42, 0.42)])
        emo = VGroup(face, eyes, mouth, hands)
        t1 = T("Hugging Face", 60, FG, weight=BOLD)
        t2 = T("本周热门模型 Top 5", 50, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        title = VGroup(emo, tt).arrange(RIGHT, buff=0.45).move_to(UP * 2.15)
        date = chip("2026 年第 49 周 · 12 月 5 日", color=HF, size=22).next_to(title, DOWN, buff=0.3)

        self.P(FadeIn(emo, scale=0.6), FadeIn(tt, shift=RIGHT * 0.3), rt=0.8)
        self.P(FadeIn(date, shift=UP * 0.12), rt=0.45)

        skip_note = chip("近两周已讲一笔带过：#5 Inkling-2-Mini · #6 Ternary-Bonsai-2.5-27B", color=BORDER, dot=MUTED, size=17, fg=MUTED).next_to(date, DOWN, buff=0.22)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(skip_note, shift=UP * 0.1), rt=0.5)

        cards = Group()
        for pid in PIDS:
            d = DATA[pid]
            b = box(2.48, 1.95)
            av = avatar(pid, 0.66)
            rk = T(f"#{d['rank']}", 28, YELLOW, weight=BOLD)
            nm = fit(T(d["name"], 17, FG), 2.22)
            Group(av, rk, nm).arrange(DOWN, buff=0.12).move_to(b)
            cards.add(Group(b, av, rk, nm))
        cards.arrange(RIGHT, buff=0.18).move_to(DOWN * 1.45)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.1)
        self.P(cards[0][0].animate.set_stroke(YELLOW, 3), rt=0.35)
        self.finish()


# ───────────────────────────── 通用模型简介基类
class IntroScene(Base):
    pid = ""
    def construct(self):
        d = DATA[self.pid]
        info = INFO[self.pid]
        likes, dl, ts = d["likes"], d["downloads_30d"], d["trendingScore"]
        rank = T(f"#{d['rank']}", 98, YELLOW, weight=BOLD).to_corner(UL, buff=0.42)
        pos_txt = f"原榜 #{d['trending_position']}" if d["rank"] == d["trending_position"] else f"本周顺延 · 原榜 #{d['trending_position']}"
        rank_lab = T(pos_txt, 21, MUTED).next_to(rank, RIGHT, buff=0.22).align_to(rank, DOWN).shift(UP * 0.16)
        av = avatar(self.pid, 0.44)
        owner = M(d["repo"].split("/")[0] + " /", 26, MUTED)
        og = Group(av, owner).arrange(RIGHT, buff=0.14).next_to(rank, DOWN, buff=0.22).align_to(rank, LEFT)
        repo = fit(M(d["repo"].split("/")[1], 40, FG, weight=BOLD), 6.2).next_to(og, DOWN, buff=0.1).align_to(rank, LEFT)
        chips = VGroup(*[chip(c, size=18) for c in info["chips"]]).arrange(RIGHT, buff=0.1)
        fit(chips, 6.3).next_to(repo, DOWN, buff=0.26).align_to(rank, LEFT)
        c1, a1 = self.counter("点赞", likes, FG, lambda: heart(0.28))
        c2, a2 = self.counter("近 30 天下载", dl, FG, lambda: down_icon(0.28))
        c3, a3 = self.counter("热度分", ts, HF, lambda: trend_icon(0.28, HF))
        cards = VGroup(c1, c2, c3).arrange(RIGHT, buff=0.1).next_to(chips, DOWN, buff=0.34).align_to(rank, LEFT)
        what = fit(T(info["what"], 25, FG), 6.05).next_to(cards, DOWN, buff=0.38).align_to(rank, LEFT).shift(RIGHT * 0.18)
        bar = Line(what.get_corner(UL) + LEFT * 0.14, what.get_corner(DL) + LEFT * 0.14, color=HF, stroke_width=4)
        nt = note_line(info["note"], 6.25, 16).next_to(what, DOWN, buff=0.24).align_to(rank, LEFT)
        allg = Group(rank, rank_lab, og, repo, chips, cards, what, bar, nt)
        allg.shift(UP * (0.35 - (allg.get_top()[1] + allg.get_bottom()[1]) / 2))
        self.P(FadeIn(rank, shift=RIGHT * 0.25), FadeIn(rank_lab), FadeIn(og), FadeIn(repo, shift=UP * 0.18), rt=0.75)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in chips], lag_ratio=0.16), rt=0.5)
        self.P(FadeIn(c1), FadeIn(c2), FadeIn(c3), rt=0.25)
        self.P(a1, a2, a3, rt=1.35)
        self.right()
        self.W(max(self.cue(1) - 0.25, self.t) if len(self.tm["cues"]) > 1 else self.t)
        self.P(FadeIn(what, shift=RIGHT * 0.18), Create(bar), FadeIn(nt), rt=0.55)
        self.later()
        self.finish()
    def right(self): pass
    def later(self): pass


# ───────────────────────────── #1 Qwen4-35B-A3B
class P1a(IntroScene):
    key, pid = "P1a", "qwen4"
    def right(self):
        c1 = card_rows("Top 40 内共 8 个相关仓库（合并计数）", [
            ("#1 Qwen4-35B-A3B（官方 BF16 原仓）", HF),
            ("#4 unsloth/GGUF · #10 官方 FP8", BLUE),
            ("#38 strata-engine 专化推理引擎版", TEAL),
            ("#14 / #17 / #23 / #35 社区去审查衍生", MUTED),
        ], 6.0, col=HF, size=17, tsize=20).move_to([3.7, 1.35, 0])
        self.P(FadeIn(c1, shift=LEFT * 0.2), rt=0.6)
    def later(self):
        self.W(self.cue(2) - 0.15)
        g = VGroup(
            stat_card("35B / 3B", "总参数 / 激活参数", 2.9, 1.45, BLUE, 32, 16, "+20B n-gram + 2B MTP"),
            stat_card("1M", "原生上下文长度", 2.9, 1.45, GREEN, 34, 16, "1,048,576 tokens"),
        ).arrange(RIGHT, buff=0.2).move_to([3.7, -1.45, 0])
        src = note_line("来源：HF Trending API（2026-12-05）与官方模型卡", 6.0, 14).next_to(g, DOWN, buff=0.2)
        self.P(FadeIn(g, shift=UP * 0.15), FadeIn(src), rt=0.6)


class P1b(Base):
    key = "P1b"
    def construct(self):
        self.head("qwen4", "混合架构 · 独立评测与社区反馈", BLUE)
        # Left: architecture block
        at = T("40 层混合注意力布局（10 组循环）", 21, BLUE, weight=BOLD).move_to([-3.65, 2.55, 0])
        blk = VGroup(
            node("3× Gated DeltaNet", 3.1, 0.78, TEAL, 18, "线性注意力 · 极低缓存"),
            node("1× Qwen Sparse Attn", 3.1, 0.78, BLUE, 18, "稀疏注意 · 512 块预算"),
        ).arrange(RIGHT, buff=0.25).move_to([-3.65, 1.65, 0])
        arr = Arrow(blk[0].get_right(), blk[1].get_left(), buff=0.04, color=MUTED, stroke_width=3)
        sub_box = card_rows("权重结构与部署亮点（BF16 113.7 GB）", [
            ("L2 外挂 20B n-gram 词表：查表不占算力", YELLOW),
            ("256 路由专家（8 激活 + 1 共享）+ 2B MTP", GREEN),
            ("社区实测：16GB 单卡 40+ tok/s / 纯 CPU 24–32 tok/s", TEAL),
        ], 6.45, col=TEAL, size=17, tsize=19).move_to([-3.65, -0.45, 0])
        self.P(FadeIn(at), FadeIn(blk), Create(arr), rt=0.7)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(sub_box, shift=UP * 0.15), rt=0.65)

        # Right: benchmarks
        self.W(self.cue(2) - 0.15)
        bt = T("官方自报 & 第三方 Artificial Analysis", 21, HF, weight=BOLD).move_to([3.55, 2.55, 0])
        bars = hbars([
            ("AA 智能指数 (4B-40B中位11)", 25.0, HF),
            ("DeepSWE v1.1 (Qwen4)", 61.8, BLUE),
            ("DeepSWE (Inkling2 Mini)", 48.2, MUTED),
            ("DeepSWE (Qwen3.8-27B)", 42.2, DIM),
            ("NL2Repo (Qwen4)", 51.7, GREEN),
        ], 70, bw=3.1, lw=3.0, size=16, h=0.30, gap=0.14).move_to([3.45, 1.05, 0])
        self.P(FadeIn(bt), grow(bars), rt=1.0)

        self.W(self.cue(3) - 0.15)
        warn = card_rows("第三方与社区提醒", [
            ("AA 指出偏啰嗦：评测共生成 175M token（中位 96M）", ORANGE),
            ("社区反馈：部分小语种回退、工具参数偶发截断", RED),
            ("后续专题：拉起 GPU 实测 GGUF / Strata 消费级显存", GREEN),
        ], 6.3, col=ORANGE, size=16, tsize=19).move_to([3.55, -1.55, 0])
        src = note_line("出处：Artificial Analysis 独立榜 / Qwen4 模型卡 / HF 讨论区", 12.5, 14).move_to([0, -3.25, 0])
        self.P(FadeIn(warn, shift=UP * 0.15), FadeIn(src), rt=0.65)
        self.finish()


# ───────────────────────────── #2 Amazon Ergo
class P2a(IntroScene):
    key, pid = "P2a", "ergo"
    def right(self):
        t = T("官方三档开源权重体积", 21, ORANGE, weight=BOLD).move_to([3.7, 2.45, 0])
        bars = hbars([
            ("MXFP4（本仓）", 626, HF),
            ("MXFP8", 1170, BLUE),
            ("BF16 原始精度", 2220, PURPLE),
        ], 2400, bw=3.4, lw=2.0, size=18, h=0.38, gap=0.22, fmt="{:g} GB").move_to([3.55, 1.25, 0])
        self.P(FadeIn(t), grow(bars), rt=0.9)
    def later(self):
        self.W(self.cue(2) - 0.15)
        c = card_rows("核心规格与许可（2026-12-01 发布）", [
            ("1.1T 总参数 / 55B 激活 · 256 路由 + 1 共享专家", BLUE),
            ("原生 1M 上下文 · 最高输出 128K token", GREEN),
            ("Amazon Ergo 开源许可：可免费商用、微调与分发", YELLOW),
        ], 6.0, col=BLUE, size=17, tsize=19).move_to([3.7, -1.25, 0])
        self.P(FadeIn(c, shift=UP * 0.15), rt=0.6)


class P2b(Base):
    key = "P2b"
    def construct(self):
        self.head("ergo", "代码智能体评测 · 定位与硬件门槛", ORANGE)
        # Left: DeepSWE & AA comparison
        lt = T("DeepSWE（官方表）与 AA 独立指数", 21, HF, weight=BOLD).move_to([-3.55, 2.55, 0])
        b1 = hbars([
            ("Kimi K3.1 Pro", 77.9, MUTED),
            ("Amazon Ergo", 74.2, HF),
            ("GLM 5.3", 69.5, DIM),
            ("Inkling 2 Small", 67.3, DIM),
            ("Mistral Large 4", 59.1, DIM),
        ], 85, bw=3.5, lw=2.3, size=17, h=0.32, gap=0.16, fmt="{:.1f}%").move_to([-3.65, 1.0, 0])
        sc = VGroup(
            stat_card("38", "AA 智能指数", 2.95, 1.35, BLUE, 34, 16, "第三方独立评测 · 美系开源前列"),
            stat_card("400+", "Bedrock tok/s", 2.95, 1.35, GREEN, 32, 16, "$1/$3 每百万 · Turbo 2,200"),
        ).arrange(RIGHT, buff=0.2).move_to([-3.65, -1.6, 0])
        self.P(FadeIn(lt), grow(b1), rt=0.95)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(sc, shift=UP * 0.15), rt=0.6)

        # Right: limitations & exclusion
        self.W(self.cue(2) - 0.15)
        c1 = card_rows("模型卡自述短板", [
            ("纯文本模型：无法读取截图、UI 或架构图", ORANGE),
            ("固定开启深度思考：简单任务也消耗较多 token", ORANGE),
            ("聚焦工程与代理，通用百科与科学推理偏弱", MUTED),
        ], 6.2, col=ORANGE, size=17, tsize=20).move_to([3.55, 1.15, 0])
        self.P(FadeIn(c1, shift=LEFT * 0.2), rt=0.65)

        self.W(self.cue(3) - 0.15)
        c2 = card_rows("本地部署评估：排除出本周实测队列", [
            ("MXFP4 单权重 626 GB，官方教程需 8×H200 节点", RED),
            ("社区 2-bit 极限压至 391 GiB，仍远超消费级单卡", RED),
            ("本周实测聚焦 12–24 GB 消费级显卡可跑模型", MUTED),
        ], 6.2, col=RED, size=17, tsize=20).move_to([3.55, -1.45, 0])
        src = note_line("出处：Amazon Ergo 模型卡 / Artificial Analysis v5.0.2 / HF 讨论区", 12.5, 14).move_to([0, -3.25, 0])
        self.P(FadeIn(c2, shift=UP * 0.15), FadeIn(src), rt=0.65)
        self.finish()


# ───────────────────────────── #3 Unlimited-SVG
class P3a(IntroScene):
    key, pid = "P3a", "svg"
    def right(self):
        t = T("从输入与解码两端打破 SVG 长序列瓶颈", 20, TEAL, weight=BOLD).move_to([3.7, 2.45, 0])
        n1 = node("2048×2048 原图", 2.5, 0.85, BLUE, 18, "不切片 · 保留细线小字")
        n2 = node("DeepEncoder", 2.5, 0.85, TEAL, 18, "压缩至 1,024 视觉 token")
        n3 = node("0.5B 激活 MoE", 2.5, 0.85, GREEN, 18, "12 层 64 专家（总 3.3B）")
        n4 = node("10K+ token SVG", 2.5, 0.85, HF, 18, "结构化可编辑矢量代码")
        g1 = VGroup(n1, n2).arrange(RIGHT, buff=0.55)
        g2 = VGroup(n3, n4).arrange(RIGHT, buff=0.55)
        pipe = VGroup(g1, g2).arrange(DOWN, buff=0.45).move_to([3.7, 0.95, 0])
        a1 = Arrow(n1.get_right(), n2.get_left(), buff=0.05, color=MUTED, stroke_width=3)
        a2 = Arrow(n3.get_right(), n4.get_left(), buff=0.05, color=MUTED, stroke_width=3)
        self.P(FadeIn(t), FadeIn(pipe), Create(a1), Create(a2), rt=0.85)
    def later(self):
        self.W(self.cue(2) - 0.15)
        g = VGroup(
            stat_card("6.69 GB", "完整 BF16 权重", 2.9, 1.35, GREEN, 32, 16, "MIT 许可 · 12GB 显存可跑"),
            stat_card("100%", "点赞列表一致", 2.9, 1.35, BLUE, 32, 16, "1,844 条 · 近期新号 18.4%"),
        ).arrange(RIGHT, buff=0.2).move_to([3.7, -1.5, 0])
        self.P(FadeIn(g, shift=UP * 0.15), rt=0.6)


class P3b(Base):
    key = "P3b"
    def construct(self):
        self.head("svg", "架构细节 · 温度策略与社区实况", TEAL)
        c1 = card_rows("基于 DeepSeek-OCR 底座的工程设计", [
            ("视觉编码：SAM-ViT-B + CLIP-L 联合 DeepEncoder", TEAL),
            ("白底合成透明通道，等比填充至 2048 灰画布", BLUE),
            ("支持 Transformers 与 vLLM（32K 上下文 / 全图无切片）", GREEN),
        ], 6.3, col=TEAL, size=17, tsize=20).move_to([-3.55, 1.25, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.65)

        self.W(self.cue(1) - 0.15)
        c2 = card_rows("官方推荐采样温度（按图类切换）", [
            ("CAD / 图表 / UI：temperature 0.0 – 0.3（保几何精度）", HF),
            ("照片 / 自然场景：temperature 0.5 – 0.8（防路径死循环）", ORANGE),
        ], 6.3, col=HF, size=17, tsize=20).move_to([-3.55, -1.45, 0])
        self.P(FadeIn(c2, shift=UP * 0.15), rt=0.6)

        self.W(self.cue(2) - 0.15)
        c3 = card_rows("评测缺口与社区讨论概述", [
            ("无官方定量基准表，第三方评测榜尚未收录", ORANGE),
            ("正面反馈：适合 2D 游戏/动画背景与图标矢量化", GREEN),
            ("争议点：复杂照片质量一般；讨论区指出代码含 eval", RED),
        ], 6.2, col=ORANGE, size=17, tsize=20).move_to([3.55, 1.15, 0])
        self.P(FadeIn(c3, shift=LEFT * 0.2), rt=0.65)

        self.W(self.cue(3) - 0.15)
        c4 = card_rows("进入本周本地实测队列", [
            ("将在单卡 GPU 实测 Transformers vs vLLM 吞吐与显存", BLUE),
            ("对比图表、图标与复杂场景三类输入的真实 SVG 输出", GREEN),
        ], 6.2, col=GREEN, size=17, tsize=20).move_to([3.55, -1.45, 0])
        src = note_line("出处：baidu/Unlimited-SVG 模型卡、config.json 与 HF 讨论区", 12.5, 14).move_to([0, -3.25, 0])
        self.P(FadeIn(c4, shift=UP * 0.15), FadeIn(src), rt=0.6)
        self.finish()


# ───────────────────────────── #4 Kandinsky-ImageSR-2.0
class P4a(IntroScene):
    key, pid = "P4a", "kandinsky"
    def right(self):
        t = T("单套权重覆盖三档缩放模式", 21, PURPLE, weight=BOLD).move_to([3.7, 2.4, 0])
        modes = VGroup(
            stat_card("×1", "原分辨率增强", 1.88, 1.45, TEAL, 36, 16, "默认 t=0.05"),
            stat_card("×2", "两倍超分", 1.88, 1.45, BLUE, 36, 16, "默认 t=0.15"),
            stat_card("×4", "四倍超分", 1.88, 1.45, PURPLE, 36, 16, "默认 t=0.244"),
        ).arrange(RIGHT, buff=0.16).move_to([3.7, 1.1, 0])
        self.P(FadeIn(t), LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in modes], lag_ratio=0.15), rt=0.85)
    def later(self):
        self.W(self.cue(2) - 0.15)
        c = card_rows("权重构成与许可（总计 8.13 GB）", [
            ("BF16 DiT 主干 7.39 GiB（MIT 许可）", PURPLE),
            ("复用 FLUX.1-schnell VAE（Apache-2.0 许可）", BLUE),
            ("同步提供 GGUF Q8_0 / INT8 / W4A8 ConvRot 与 ComfyUI", GREEN),
        ], 6.0, col=PURPLE, size=17, tsize=19).move_to([3.7, -1.25, 0])
        self.P(FadeIn(c, shift=UP * 0.15), rt=0.6)


class P4b(Base):
    key = "P4b"
    def construct(self):
        self.head("kandinsky", "无提示词设计 · H100 速度与量化生态", PURPLE)
        c1 = card_rows("零文本烘焙 + Creativity 0–8 滑块", [
            ("砍掉文本编码器：零文本条件与 26 步调制预烘焙", PURPLE),
            ("Creativity 0–2：忠实还原原像素，少改动", TEAL),
            ("Creativity 6–8：生成发丝/皮肤细节，但文字易改花", ORANGE),
        ], 6.3, col=PURPLE, size=17, tsize=20).move_to([-3.55, 1.15, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)

        self.W(self.cue(1) - 0.15)
        c2 = card_rows("消费级显存与社区反馈", [
            ("H100 编译 ×4 峰值仅 9.35 GiB（1024 输入，25% 重叠）", GREEN),
            ("8–16 GB 消费卡靠分块瓦片（Tiling）避免 4K 爆显存", BLUE),
            ("无传统 PSNR 榜单，社区评价细节观感优于 Real-ESRGAN", MUTED),
        ], 6.3, col=BLUE, size=17, tsize=20).move_to([-3.55, -1.45, 0])
        self.P(FadeIn(c2, shift=UP * 0.15), rt=0.65)

        self.W(self.cue(2) - 0.15)
        rt_title = T("官方自报 H100 耗时（1024² 输入，秒）", 20, HF, weight=BOLD).move_to([3.55, 2.55, 0])
        bars = hbars([
            ("×1 Eager", 0.327, MUTED),
            ("×1 Compiled", 0.172, TEAL),
            ("×2 Eager", 2.86, MUTED),
            ("×2 Compiled", 1.46, BLUE),
            ("×4 Eager", 7.96, ORANGE),
            ("×4 Compiled", 4.04, HF),
        ], 8.8, bw=3.5, lw=1.9, size=16, h=0.28, gap=0.14, fmt="{:g}s").move_to([3.55, 0.85, 0])
        self.P(FadeIn(rt_title), grow(bars), rt=0.95)

        self.W(self.cue(3) - 0.15)
        c3 = card_rows("进入本周本地实测队列", [
            ("实测 BF16 vs 量化版本在单卡上的 ×1/×2/×4 耗时与显存", GREEN),
            ("对比 Creativity 0 / 4 / 8 在文字与纹理图上的真实表现", YELLOW),
        ], 6.2, col=GREEN, size=17, tsize=19).move_to([3.55, -1.75, 0])
        src = note_line("出处：Kandinsky-ImageSR-2.0 模型卡（H100 80GB 3 次预热中位数）", 12.5, 14).move_to([0, -3.25, 0])
        self.P(FadeIn(c3, shift=UP * 0.15), FadeIn(src), rt=0.6)
        self.finish()


# ───────────────────────────── #5 Granite Docling V2 2B
class P5a(IntroScene):
    key, pid = "P5a", "docling"
    def right(self):
        t = T("2.2B 主体 + 208M MTP 草稿头（总 2.68B）", 20, BLUE, weight=BOLD).move_to([3.7, 2.45, 0])
        bars = hbars([
            ("Granite 4.0 解码器", 1460, BLUE),
            ("SigLIP2 视觉编码器", 414, TEAL),
            ("词嵌入 / 输出头", 548, PURPLE),
            ("3 层 MTP 投机头", 208, HF),
            ("DeepStack 连接器", 55, GREEN),
        ], 1600, bw=3.1, lw=2.3, size=16, h=0.28, gap=0.14, fmt="{:g}M").move_to([3.55, 0.95, 0])
        self.P(FadeIn(t), grow(bars), rt=0.9)
    def later(self):
        self.W(self.cue(2) - 0.15)
        c = card_rows("定位与本周垂类趋势", [
            ("单次生成同时产出标题、段落、表格、公式、坐标与图注", GREEN),
            ("整包 5.38 GB（Apache-2.0），支持 vLLM / Transformers / MLX", BLUE),
            ("同榜候补 #9 CellGemma、#12 MedGemma，垂类小模型齐发力", MUTED),
        ], 6.0, col=BLUE, size=16, tsize=19).move_to([3.7, -1.55, 0])
        self.P(FadeIn(c, shift=UP * 0.15), rt=0.6)


class P5b(Base):
    key = "P5b"
    def construct(self):
        self.head("docling", "DocLang 标记 · 官方评测与注意事项", BLUE)
        # Left: DocLang + prompt flow
        c1 = card_rows("DocLang 单 Token 坐标与按需提取", [
            ("元素类型 + 512 网格四坐标（x0 y0 x1 y1）各占 1 token", BLUE),
            ("表格采用 OTSL 单元格标记，公式原生输出 LaTeX", TEAL),
            ("支持 <doclang> [<table>] / [<formula>] 按需局部解码", GREEN),
            ("经 docling-core 无损导出 Markdown / HTML / JSON", HF),
        ], 6.3, col=BLUE, size=16, tsize=19).move_to([-3.55, 1.15, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)

        self.W(self.cue(1) - 0.15)
        sc = VGroup(
            stat_card("10.1", "H100 页/秒 (+MTP)", 3.05, 1.35, HF, 34, 16, "无 MTP 6.8 页/秒（+49%）"),
            stat_card("1.9×", "MLX 单页加速", 3.05, 1.35, GREEN, 34, 16, "8-bit 约 4 GB 内存可跑"),
        ).arrange(RIGHT, buff=0.2).move_to([-3.55, -1.5, 0])
        self.P(FadeIn(sc, shift=UP * 0.15), rt=0.6)

        # Right: 10-benchmark pooled score
        self.W(self.cue(2) - 0.15)
        bt = T("10 基准 20,502 页综合 1−NED（官方自报）", 19, HF, weight=BOLD).move_to([3.55, 2.55, 0])
        bars = hbars([
            ("Docling V2 2B", 95.8, HF),
            ("Docling V2 500M", 94.0, BLUE),
            ("dots.mocr (3B)", 93.5, MUTED),
            ("MinerU 2.5 Pro", 93.0, MUTED),
            ("Nemotron 3.5 Parse", 91.6, DIM),
            ("Docling 258M (旧)", 76.7, DIM),
        ], 100, bw=3.1, lw=2.3, size=16, h=0.28, gap=0.13, fmt="{:.1f}%", base=65).move_to([3.5, 0.9, 0])
        self.P(FadeIn(bt), grow(bars), rt=0.95)

        self.W(self.cue(3) - 0.15)
        c2 = card_rows("口径提示与社区反馈（进入本地实测）", [
            ("官方声明：真值经人工重标为 DocLang，勿与原榜直比", ORANGE),
            ("社区反馈：倾斜扫描书页偶发漏字与连字符断词偏差", RED),
            ("实测预告：单卡对比 Transformers / vLLM 与 MTP 加速", GREEN),
        ], 6.2, col=ORANGE, size=16, tsize=19).move_to([3.55, -1.65, 0])
        src = note_line("出处：Granite Docling V2 技术报告（arXiv:2611.37727）与模型卡", 12.5, 14).move_to([0, -3.25, 0])
        self.P(FadeIn(c2, shift=UP * 0.15), FadeIn(src), rt=0.6)
        self.finish()


# ───────────────────────────── S6 总结
class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        t = T("2026 第 49 周 · Top 5 与本周本地实测队列", 36, FG, weight=BOLD).to_edge(UP, buff=0.55)
        self.P(FadeIn(t, shift=DOWN * 0.15), rt=0.6)

        tags = {
            "qwen4": ("混合注意 1M · 进入实测", GREEN),
            "ergo": ("626 GB 多卡 · 排除实测", MUTED),
            "svg": ("0.5B 图转矢量 · 进入实测", GREEN),
            "kandinsky": ("无提示词超分 · 进入实测", GREEN),
            "docling": ("2.2B 文档解析 · 进入实测", GREEN),
        }
        cards = Group()
        for pid in PIDS:
            d = DATA[pid]
            tag_txt, tag_col = tags[pid]
            b = box(2.55, 3.05, color=tag_col if tag_col == GREEN else BORDER)
            av = avatar(pid, 0.72)
            rk = T(f"#{d['rank']}", 30, YELLOW, weight=BOLD)
            nm = fit(T(d["name"], 17, FG, weight=BOLD), 2.3)
            lk = VGroup(heart(0.20, RED), M(f"{d['likes']:,}", 17, MUTED)).arrange(RIGHT, buff=0.08)
            tg = fit(chip(tag_txt, color=tag_col, size=14, fg=tag_col), 2.32)
            Group(av, rk, nm, lk, tg).arrange(DOWN, buff=0.14).move_to(b)
            cards.add(Group(b, av, rk, nm, lk, tg))
        cards.arrange(RIGHT, buff=0.16).move_to(UP * 0.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.12), rt=1.0)

        self.W(self.cue(2) - 0.15)
        foot = chip("接下来 4 期实测预告：Qwen4-35B-A3B · Unlimited-SVG · Kandinsky ImageSR 2.0 · Granite Docling V2 2B", color=HF, dot=HF, size=18, fg=FG).move_to(DOWN * 2.35)
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()
