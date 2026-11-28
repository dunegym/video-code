"""Hugging Face 本周热门 Top 5（2026 第 48 周）—— Manim CE 场景。
时间轴由 timing.json（MiniMax 语音对齐时间戳）驱动。"""
import json, os, textwrap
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
    "sulphur": dict(
        chips=["MiniMax H3 视频微调", "原榜 #3", "创建于 2026-10-31"],
        what="去限制视频生成微调 · 含 RL LoRA 与校正器",
        note="近期全面公开 · 30 天下载 53.9 万 · 不展示样例",
    ),
    "bonsai": dict(
        chips=["1.76-bit 三值模型", "Apache-2.0", "原榜 #4 · 5.93 GB"],
        what="基于 Qwen3.8-27B 的三值智能体模型",
        note="离线 Hadamard 旋转 + MTP 草稿头 · 非常规 PTQ",
    ),
    "inworld": dict(
        chips=["audio-to-audio", "Apache-2.0", "原榜 #6 · 48 kHz"],
        what="全频带人声分离：64M 离线 + 58M 实时流式",
        note="上周候补 #8 → 本周进前五 · 点赞列表完全一致",
    ),
    "ocria": dict(
        chips=["image-to-text", "8.1M 纯 CPU", "原榜 #8 · LiteParse"],
        what="从 4B 蒸馏缩小 500 倍的轻量文档解析管线",
        note="支持 CLI / Python / Node / 浏览器 WebAssembly",
    ),
    "nemotron": dict(
        chips=["text-to-image", "30B-A3B 自回归", "原榜 #9 · 非商用"],
        what="Pixel as Code 视觉创作框架的栅格出图模块",
        note="配套 642M Leech 格分词器 · Harness 尚在审批",
    ),
}
PIDS = ["sulphur", "bonsai", "inworld", "ocria", "nemotron"]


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
    def sub_t(self, prefix):
        for x in self.tm["subs"]:
            if prefix in x["text"]:
                return x["start"]
        return self.t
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
        date = chip("2026 年第 48 周 · 11 月 28 日", color=HF, size=22).next_to(title, DOWN, buff=0.3)

        self.P(FadeIn(emo, scale=0.6), FadeIn(tt, shift=RIGHT * 0.3), rt=0.8)
        self.P(FadeIn(date, shift=UP * 0.12), rt=0.45)

        skip_note = chip("近两周已讲一笔带过：#1 Inkling-2-Mini（含 6 衍生仓）· #7 LTX-2.5", color=BORDER, dot=MUTED, size=17, fg=MUTED).next_to(date, DOWN, buff=0.22)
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
        rank_lab = T(f"本周顺延 · 原榜 #{d['trending_position']}", 21, MUTED).next_to(rank, RIGHT, buff=0.22).align_to(rank, DOWN).shift(UP * 0.16)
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
    def panel(self, h=5.3):
        return box(6.5, h, color=BORDER, fill="#0F141B").move_to([3.55, 0.35, 0])


# ───────────────────────────── #1 Sulphur-3
class P1a(IntroScene):
    key = "P1a"; pid = "sulphur"
    def right(self):
        b = self.panel()
        t = T("公开点赞列表复核", 22, FG, weight=BOLD)
        st = fit(T("2026 年 8 月及以后注册占比 · 5 个入选模型横向对照", 15, MUTED), 6.0)
        bars = hbars([
            ("Sulphur-3（#1）", 36.5, HF),
            ("Nemotron-Image（#5）", 33.3, BLUE),
            ("OCRia-nano-1（#4）", 31.8, TEAL),
            ("voice-isolator（#3）", 28.8, GREEN),
            ("Ternary-Bonsai（#2）", 26.7, PURPLE),
        ], 60, bw=2.5, lw=2.5, size=15, h=0.25, gap=0.11, fmt="{:.1f}%")
        note1 = fit(T("页面显示 1,392 赞，公开 /likers 列表 1,392 条，完全一致", 14, GREEN), 6.0)
        note2 = fit(T("说明：仅统计账号 ObjectId 注册时间（2026-11-28），正常区间", 13, MUTED), 6.0)
        G = VGroup(VGroup(t, st).arrange(DOWN, aligned_edge=LEFT, buff=0.07), bars, note1, note2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        G.move_to(b)
        self.P(FadeIn(b), FadeIn(G[0]), rt=0.4)
        self.G = G
    def later(self):
        self.W(self.cue(2) - 0.15)
        self.P(grow(self.G[1]), FadeIn(self.G[2]), FadeIn(self.G[3]), rt=1.2)


class P1b(Base):
    key = "P1b"
    def construct(self):
        self.head("sulphur", "权重结构与边界")
        t1 = T("仓库核心权重与体积（safetensors）", 21, FG, weight=BOLD).move_to([-2.9, 2.5, 0], aligned_edge=LEFT)
        t1.align_to(LEFT * 6.5, LEFT)
        bars = hbars([
            ("s3.safetensors（主推 · 含 RL LoRA）", 40.23, HF),
            ("s3_raw.safetensors（未合 RL）", 40.23, BLUE),
            ("quantized/s3_raw_int8", 20.95, TEAL),
            ("quantized/s3_w4a8", 11.43, GREEN),
            ("s3_corrector（可选伪影校正）", 7.99, PURPLE),
            ("s3_raw_lora（独立 LoRA）", 4.77, ORANGE),
        ], 45, bw=3.6, lw=3.8, size=16, h=0.30, gap=0.15, fmt="{:.1f} GB")
        bars.next_to(t1, DOWN, buff=0.24).align_to(t1, LEFT)
        src1 = fit(T("来源：HF API 文件清单（SulphurAI/Sulphur-3，2026-11-28）", 13, MUTED), 7.4).next_to(bars, DOWN, buff=0.18).align_to(t1, LEFT)

        self.P(FadeIn(t1), grow(bars), FadeIn(src1), rt=1.2)

        c_right = card_rows("关键定位与使用边界", [
            ("底座：MiniMax H3 视频与音频生成模型", BLUE),
            ("校正器配 ComfyUI 节点，可通用于其他 H3 模型", PURPLE),
            ("无正式基准测试，第三方榜单尚未收录", ORANGE),
            ("许可：承袭 MiniMax H3 Community License", YELLOW),
            ("主打去限制生成，本片不展示任何画面样例", RED),
        ], w=5.0, col=ORANGE, size=16, tsize=20).move_to([4.0, 0.3, 0])

        self.W(self.cue(1) - 0.2)
        self.P(FadeIn(c_right, shift=LEFT * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── #2 Ternary Bonsai 2.5 27B
class P2a(IntroScene):
    key = "P2a"; pid = "bonsai"
    def right(self):
        b = self.panel()
        t = T("体积压到九分之一：53.8 GB → 5.93 GB", 21, FG, weight=BOLD)
        st = fit(T("同为 Qwen3.8-27B 底座的低比特 GGUF 体积对比（官方模型卡）", 14, MUTED), 6.0)
        bars = hbars([
            ("FP16 原模型 (16-bit)", 53.8, DIM),
            ("GSQ-RCO IQ3_XXS (3.00-bit)", 10.1, BLUE),
            ("Unsloth UD-IQ2_XS (2.27-bit)", 7.6, TEAL),
            ("Bonsai 2.5 Q2_0 (原版 llama.cpp)", 7.67, GREEN),
            ("Bonsai 2.5 PTQ1_0 (1.76-bit)", 5.93, HF),
        ], 58, bw=2.4, lw=2.8, size=15, h=0.25, gap=0.11, fmt="{:.2f} GB")
        foot = fit(T("保留 262K 上下文 · Apache-2.0 · 视觉塔 mmproj 按需加载", 14, MUTED), 6.0)
        G = VGroup(VGroup(t, st).arrange(DOWN, aligned_edge=LEFT, buff=0.07), bars, foot).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        G.move_to(b)
        self.P(FadeIn(b), FadeIn(G[0]), rt=0.4)
        self.G = G
    def later(self):
        self.W(self.cue(1) - 0.15)
        self.P(grow(self.G[1]), FadeIn(self.G[2]), rt=1.15)


class P2b(Base):
    key = "P2b"
    def construct(self):
        self.head("bonsai", "三值结构与官方自报评测")
        # Top row: mechanism flow
        n1 = node("离线分块 Hadamard 旋转", 3.1, 0.8, BLUE, 17, "折叠进权重 · 零额外搬运")
        n2 = node("三值权重 {-1, 0, +1}", 2.9, 0.8, HF, 17, "g128 共享 FP16 缩放 · 1.76 bpw")
        n3 = node("三种 GGUF 打包 + MTP", 3.4, 0.8, GREEN, 17, "PTQ1_0 / PQ2_0 / Q2_0 · 提速 1.5–1.8×")
        fl = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.45).move_to(UP * 2.35)
        arrs = VGroup(*[Arrow(fl[i].get_right(), fl[i + 1].get_left(), buff=0.06, color=MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.24) for i in range(2)])
        self.P(LaggedStart(FadeIn(n1), FadeIn(n2), FadeIn(n3), lag_ratio=0.18), Create(arrs), rt=0.95)

        # Bottom left: Tool calling & Coding comparison (official self-reported)
        t_left = T("智能体基准（官方自报 · xhigh）", 19, FG, weight=BOLD)
        b_left = hbars([
            ("工具调用均分 · FP16", 77.7, DIM),
            ("工具调用均分 · Bonsai 2.5", 77.2, HF),
            ("AppWorld · Bonsai 2 → 2.5", 90.5, GREEN),
            ("SWE-bench Verified · 2.5", 75.6, BLUE),
            ("Terminal-Bench 2.1 · 2.5", 60.1, TEAL),
            ("DeepSWE (Bonsai 2 为 0)", 27.0, PURPLE),
        ], 100, bw=2.5, lw=2.9, size=15, h=0.24, gap=0.10, fmt="{:.1f}")
        s_left = fit(T("来源：Prism ML 模型卡（自报；Bonsai 2 AppWorld 为 51.2）", 13, MUTED), 6.2)
        g_left = VGroup(t_left, b_left, s_left).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([-3.3, -0.55, 0])

        # Bottom right: MTP Decode speed & community caveats
        t_right = T("MTP 解码速度（官方自报 tok/s）", 19, FG, weight=BOLD)
        b_right = hbars([
            ("RTX 5090 (PTQ1_0+MTP)", 312, HF),
            ("NVIDIA B200", 309, BLUE),
            ("NVIDIA H200", 306, BLUE),
            ("RTX 4090", 204, TEAL),
            ("Apple M4 Pro (Metal)", 29.2, GREEN),
        ], 340, bw=2.2, lw=2.6, size=15, h=0.24, gap=0.10, fmt="{:g}")
        s_right = fit(T("第三方 AA 未收录；8–10GB 消费卡服务模式建议加 -np 1", 13, ORANGE), 5.6)
        g_right = VGroup(t_right, b_right, s_right).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([3.45, -0.55, 0])

        self.W(self.cue(2) - 0.2)
        self.P(FadeIn(t_left), grow(b_left), FadeIn(s_left), rt=1.2)
        self.W(self.cue(3) - 0.25)
        self.P(FadeIn(t_right), grow(b_right), FadeIn(s_right), rt=1.0)
        self.finish()


# ───────────────────────────── #3 Inworld Voice Isolator
class P3a(IntroScene):
    key = "P3a"; pid = "inworld"
    def right(self):
        b = self.panel()
        t = T("一套架构，两个检查点", 22, FG, weight=BOLD)
        c1 = stat_card("64.0M", "voice-isolator-v1（离线）", 2.8, 1.55, BLUE, 34, 15, "每帧看整段 8s 块 · 2s 重叠")
        c2 = stat_card("58.2M", "v1-realtime（实时流式）", 2.8, 1.55, GREEN, 34, 15, "因果结构 · 20ms 前瞻 · 63ms 延迟")
        pair = VGroup(c1, c2).arrange(RIGHT, buff=0.24)
        note1 = fit(T("48 kHz 单声道全频带 · 原声减人声即可得背景音轨", 15, FG), 6.0)
        note2 = fit(T("公开点赞 1,018 条与热榜完全一致 · 8 月后新号占 28.8%", 14, MUTED), 6.0)
        G = VGroup(t, pair, note1, note2).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        G.move_to(b)
        self.P(FadeIn(b), FadeIn(t), rt=0.4)
        self.G = G
    def later(self):
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(self.G[1], shift=UP * 0.15), FadeIn(self.G[2]), FadeIn(self.G[3]), rt=0.9)


class P3b(Base):
    key = "P3b"
    def construct(self):
        self.head("inworld", "双路径架构与 VIBE 降噪榜")
        # Top architecture flow
        f1 = node("48 kHz STFT", 2.1, 0.78, BLUE, 17, "10ms 帧 · 46 不等宽频带")
        f2 = node("7 层双路径交替", 3.2, 0.78, HF, 17, "4×时频注意力 + 3×时频 Mamba")
        f3 = node("有界复数掩码 + 残差", 2.9, 0.78, GREEN, 17, "去噪声/伴奏 · 留呼吸/笑声")
        fl = VGroup(f1, f2, f3).arrange(RIGHT, buff=0.45).move_to(UP * 2.35)
        arrs = VGroup(*[Arrow(fl[i].get_right(), fl[i + 1].get_left(), buff=0.06, color=MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.24) for i in range(2)])
        self.P(LaggedStart(FadeIn(f1), FadeIn(f2), FadeIn(f3), lag_ratio=0.18), Create(arrs), rt=0.95)

        # Left: VIBE denoising chart
        t_v = T("Inworld VIBE 全频带降噪分（官方自报）", 19, FG, weight=BOLD)
        bars = hbars([
            ("Inworld 离线版 (64M)", 0.768, HF),
            ("Inworld 实时版* (58M)", 0.718, GREEN),
            ("ClearerVoice MossFormer2", 0.695, BLUE),
            ("resemble-enhance", 0.646, DIM),
            ("FastEnhancer-L 48k*", 0.589, DIM),
            ("DeepFilterNet3*", 0.510, DIM),
        ], 0.9, bw=2.7, lw=3.0, size=15, h=0.25, gap=0.10, fmt="{:.3f}")
        s_v = fit(T("来源：Inworld VIBE v0（* 为流式；差距 < 0.03 视为平手）", 13, MUTED), 6.5)
        g_left = VGroup(t_v, bars, s_v).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([-3.2, -0.55, 0])

        # Right: caveats card
        c_right = card_rows("阅读榜单的两个前提", [
            ("自建自测：5,502 条内部集未公开", ORANGE),
            ("实时版 0.718 与 MossFormer2 0.695 打平", YELLOW),
            ("定位为降噪：不补全缺失频段（修复留 v2）", BLUE),
            ("社区反馈：强混响场景吃力，部分环境偏慢", RED),
        ], w=5.4, col=ORANGE, size=16, tsize=19).move_to([3.55, -0.55, 0])

        self.W(self.cue(2) - 0.2)
        self.P(FadeIn(t_v), grow(bars), FadeIn(s_v), rt=1.15)
        self.W(self.cue(3) - 0.2)
        self.P(FadeIn(c_right, shift=LEFT * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── #4 OCRia-nano-1
class P4a(IntroScene):
    key = "P4a"; pid = "ocria"
    def right(self):
        b = self.panel()
        t = T("从 4B 教师模型压缩 500 倍", 22, FG, weight=BOLD)
        c1 = stat_card("8.1M", "总参数量（ONNX）", 2.8, 1.48, HF, 34, 15, "OCR 栈 3.9M + LayoutNet 4.27M")
        c2 = stat_card("27.8 页/秒", "16 vCPU 吞吐", 2.8, 1.48, GREEN, 30, 15, "单核 426 ms/页 · 约 Tesseract 2×")
        pair = VGroup(c1, c2).arrange(RIGHT, buff=0.24)
        note1 = fit(T("嵌入开源 LiteParse：CLI / Python / Node / 浏览器 WASM", 15, FG), 6.0)
        note2 = fit(T("浏览器单线程 WASM 约 1–4 秒/页 · 无需 GPU", 14, MUTED), 6.0)
        G = VGroup(t, pair, note1, note2).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        G.move_to(b)
        self.P(FadeIn(b), FadeIn(t), rt=0.4)
        self.G = G
    def later(self):
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(self.G[1], shift=UP * 0.15), FadeIn(self.G[2]), FadeIn(self.G[3]), rt=0.9)


class P4b(Base):
    key = "P4b"
    def construct(self):
        self.head("ocria", "8.1M 管线拆解与 ParseBench-2")
        # Top pipeline flow
        n1 = node("行检测 0.08M", 2.1, 0.78, BLUE, 16, "det.onnx")
        n2 = node("语种路由 0.04M", 2.2, 0.78, TEAL, 16, "分流 + 倒置检测")
        n3 = node("4 个 CTC 识别器", 2.7, 0.78, HF, 16, "拉丁/CJK/RTL/世界 3.8M")
        n4 = node("LayoutNet 4.27M", 2.8, 0.78, GREEN, 16, "6 层 Transformer + CNN")
        fl = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.32).move_to(UP * 2.35)
        arrs = VGroup(*[Arrow(fl[i].get_right(), fl[i + 1].get_left(), buff=0.05, color=MUTED, stroke_width=2.8, max_tip_length_to_length_ratio=0.26) for i in range(3)])
        self.P(LaggedStart(FadeIn(n1), FadeIn(n2), FadeIn(n3), FadeIn(n4), lag_ratio=0.14), Create(arrs), rt=1.0)

        # Bottom left: ParseBench-2 CPU vs teacher
        t_l = T("ParseBench-2 总分对比（官方自报）", 19, FG, weight=BOLD)
        bars = hbars([
            ("OCRia-1 4B（教师 · GPU）", 87.0, PURPLE),
            ("LiteParse + OCRia-nano-1", 59.2, HF),
            ("Indra 1.1.2 (CPU)", 55.1, BLUE),
            ("Marker 2.2.0 fast (CPU)", 52.5, TEAL),
            ("LiteParse + Tesseract", 48.7, DIM),
        ], 95, bw=2.7, lw=3.0, size=15, h=0.26, gap=0.11, fmt="{:.1f}")
        s_l = fit(T("来源：OCRia-nano-1 技术报告（16 vCPU 同机测试）", 13, MUTED), 6.3)
        g_left = VGroup(t_l, bars, s_l).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([-3.2, -0.55, 0])

        # Bottom right: Sub-score gap & License
        c_right = card_rows("强项、短板与许可分层", [
            ("版面 72.4、表格 59.5，领先同类 CPU 方案", GREEN),
            ("图表仅 3.1（4B 教师模型 77.4），短板明显", RED),
            ("LiteParse 框架为 Apache-2.0", BLUE),
            ("权重定制 RAIL-M：>$2M 营收/融资或竞品需授权", ORANGE),
        ], w=5.4, col=ORANGE, size=16, tsize=19).move_to([3.55, -0.55, 0])

        self.W(self.cue(2) - 0.2)
        self.P(FadeIn(t_l), grow(bars), FadeIn(s_l), rt=1.15)
        self.W(self.cue(3) - 0.2)
        self.P(FadeIn(c_right, shift=LEFT * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── #5 Nemotron-Labs-Image-30B-A3B
class P5a(IntroScene):
    key = "P5a"; pid = "nemotron"
    def right(self):
        b = self.panel()
        t = T("配套 642M Leech 格视觉分词器", 21, FG, weight=BOLD)
        st = fit(T("17.8 万张图像重建对比 Emu3.5 IBQ（官方自报 · A100）", 14, MUTED), 6.0)
        c1 = stat_card("29.57 dB", "PSNR 重建质量", 2.8, 1.38, HF, 30, 15, "Emu3.5 IBQ 为 26.08 dB")
        c2 = stat_card("41 / 37 ms", "编码 / 解码延迟", 2.8, 1.38, GREEN, 28, 15, "比 Emu3.5 快 7.1× / 10.9×")
        pair = VGroup(c1, c2).arrange(RIGHT, buff=0.22)
        note1 = fit(T("16×16 patch · 196,560 固定码本 · 自回归预测离散视觉 token", 14, FG), 6.0)
        note2 = fit(T("由 Nemotron 3 Nano 初始化，经渐进中期训练 + GRPO 对齐", 14, MUTED), 6.0)
        G = VGroup(VGroup(t, st).arrange(DOWN, aligned_edge=LEFT, buff=0.06), pair, note1, note2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        G.move_to(b)
        self.P(FadeIn(b), FadeIn(G[0]), rt=0.4)
        self.G = G
    def later(self):
        self.W(self.cue(2) - 0.15)
        self.P(FadeIn(self.G[1], shift=UP * 0.15), FadeIn(self.G[2]), FadeIn(self.G[3]), rt=0.95)


class P5b(Base):
    key = "P5b"
    def construct(self):
        self.head("nemotron", "Pixel as Code 现状与自报成绩")
        # Top: Release status pills
        p1 = node("Image-30B-A3B + 分词器", 3.6, 0.78, GREEN, 17, "已开源（32 分片 · 非商用）")
        p2 = node("VisualCreation Harness", 3.4, 0.78, ORANGE, 17, "待法务审批（未发布）")
        p3 = node("VisionCode 30B / 120B", 3.4, 0.78, ORANGE, 17, "待法务审批（未发布）")
        row = VGroup(p1, p2, p3).arrange(RIGHT, buff=0.35).move_to(UP * 2.35)
        self.P(LaggedStart(FadeIn(p1), FadeIn(p2), FadeIn(p3), lag_ratio=0.16), rt=0.9)

        # Bottom left: VisualCreation benchmark bars
        t_l = T("完整 VisualCreation 系统自报分", 19, FG, weight=BOLD)
        bars = hbars([
            ("LongTextBench (系统)", 97.98, HF),
            ("GenEval (系统 vs GPT 89.0)", 92.86, BLUE),
            ("WISE Verified (系统)", 91.50, TEAL),
            ("BizGenEval (系统 vs GPT 83.2)", 86.00, GREEN),
            ("FLUX.2 Dev (BizGenEval)", 4.90, DIM),
        ], 105, bw=2.5, lw=3.2, size=15, h=0.25, gap=0.11, fmt="{:.1f}")
        s_l = fit(T("来源：模型卡自报；上表为完整系统最佳配置，非单模型裸跑", 13, ORANGE), 6.4)
        g_left = VGroup(t_l, bars, s_l).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([-3.2, -0.55, 0])

        # Bottom right: practical caveats
        c_right = card_rows("上手前的三项现实门槛", [
            ("口径区分：评测含系统调度，但 Harness 尚未开源", ORANGE),
            ("硬件需求：32 个权重分片，参考脚本用 4×H100 80GB", BLUE),
            ("许可限制：NVIDIA OneWay Noncommercial 非商用", RED),
            ("第三方验证：Artificial Analysis 尚未收录", MUTED),
        ], w=5.4, col=RED, size=16, tsize=19).move_to([3.55, -0.55, 0])

        self.W(self.cue(1) - 0.2)
        self.P(FadeIn(t_l), grow(bars), FadeIn(s_l), rt=1.15)
        self.W(self.cue(2) - 0.2)
        self.P(FadeIn(c_right, shift=LEFT * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── S6 结尾回顾
class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        t1 = T("看热榜，更要看清", 38, FG, weight=BOLD)
        t2 = T("什么已经开源、什么还在路上", 38, HF, weight=BOLD)
        title = VGroup(t1, t2).arrange(DOWN, buff=0.12).move_to(UP * 2.55)
        notes = [
            ("#1  SulphurAI/Sulphur-3", "MiniMax H3 视频微调与校正器，近期公开"),
            ("#2  prism-ml/Ternary-Bonsai-2.5-27B", "1.76-bit 三值智能体，5.93 GB 逼近 FP16"),
            ("#3  inworld/voice-isolator", "48 kHz 离线与 63ms 实时人声分离（Apache-2.0）"),
            ("#4  llamaindex/OCRia-nano-1", "8.1M 纯 CPU / WASM 文档解析（定制许可）"),
            ("#5  nvidia/Nemotron-Labs-Image-30B-A3B", "30B-A3B 自回归文生图，非商用且 Harness 未发"),
        ]
        rows = Group()
        for i, (a, b) in enumerate(notes):
            pid = PIDS[i]
            av = avatar(pid, 0.42)
            lab = VGroup(fit(T(a, 21, FG, weight=BOLD), 6.2), fit(T(b, 17, MUTED), 8.6)).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
            rows.add(Group(av, lab).arrange(RIGHT, buff=0.2, aligned_edge=UP))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.14).next_to(title, DOWN, buff=0.24)
        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.12), rt=1.5)
        self.W(self.cue(2) - 0.15)
        self.P(FadeIn(title, shift=UP * 0.14), rt=0.65)
        bye = T("下周见。", 28, MUTED).next_to(rows, DOWN, buff=0.16)
        self.W(self.cue(3) if len(self.tm["cues"]) > 3 else self.tm["total"] - 1.8)
        self.P(FadeIn(bye), rt=0.45)
        self.finish()
