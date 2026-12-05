"""Qwen4-35B-A3B 本地部署与双引擎（llama.cpp vs Strata）极限压测 —— Manim CE 场景。"""
import json, os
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
AV_PATH = "../../assets/proc/av_qwen4.png"
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED, DIM = "#E6EDF3", "#8B949E", "#6E7681"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
HF = "#FFD21E"

def T(s, size=26, color=FG, font=FONT, **kw): return Text(s, font=font, font_size=size, color=color, **kw)
def M(s, size=22, color=FG, **kw): return Text(s, font=MONO, font_size=size, color=color, **kw)
def fit(m, w):
    if m.width > w: m.scale_to_fit_width(w)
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
    if note: g.add(fit(T(note, 13, MUTED), w - 0.25))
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
    def cue(self, i): return self.tm["cues"][min(i, len(self.tm["cues"]) - 1)]["start"]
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
        t2 = T("llama.cpp vs Strata · 128K 窗口极限实测", 36, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        top = Group(av, tt).arrange(RIGHT, buff=0.42).move_to(UP * 1.95)
        date = chip("2026-12-05 · 原生 1M 上下文 · 开启 128K 上下文窗口实测", color=HF, size=20).next_to(top, DOWN, buff=0.32)
        self.P(FadeIn(top, shift=UP * 0.2), FadeIn(date), rt=0.8)
        self.W(self.cue(1) - 0.15)
        cards = VGroup(
            stat_card("85.0", "Strata+MTP 编码 tok/s", 3.0, 1.55, GREEN, 38, 16, "14.06 GiB 稳压 16GB"),
            stat_card("2,440", "llama.cpp 预填充 tok/s", 3.0, 1.55, BLUE, 36, 16, "UD-IQ2_XXS 高速内核"),
            stat_card("10.88 GiB", "128K 窗口最低显存", 3.0, 1.55, HF, 34, 16, "UD-IQ1_S 稳压 12GB"),
            stat_card("62.6", "Strata+MTP 工具调用", 3.0, 1.55, PURPLE, 38, 16, "较 llama.cpp 提速 4.35×"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 1.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.0)
        self.finish()


class S1_Hardware(Base):
    key = "S1_Hardware"
    def construct(self):
        self.head("硬件画像 · 双引擎与内存卸载架构", BLUE)
        c1 = card_rows("测试硬件与系统环境", [
            ("GPU：NVIDIA L4（23,034 MiB，Ada sm_89，300 GB/s，72W TDP）", HF),
            ("CPU / 内存：12 核 Intel Xeon @ 2.20GHz · 52 GiB RAM", BLUE),
            ("系统：Ubuntu 24.04.4 LTS · Linux 6.6 · CUDA 13.0", TEAL),
            ("对比引擎：llama.cpp 1.1.1-dev (0a06981) vs Strata 0.2.28", GREEN),
        ], 6.4, col=BLUE, size=16, tsize=20).move_to([-3.45, 0.85, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)
        self.W(self.cue(2) - 0.15)
        c2 = card_rows("20B n-gram 词表内存卸载（双引擎共通）", [
            ("GPU 显存：35B MoE 主干（9.75–17.21 GB）+ KV 缓存", GREEN),
            ("主机 RAM：20B n-gram 词表（IQ4_NL 11.52G / Q8_0 21.76G）", HF),
            ("查表零算力开销，使 12–16 GB 消费级显卡可运行", TEAL),
        ], 6.2, col=HF, size=16, tsize=20).move_to([3.55, 0.85, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S2_Quants(Base):
    key = "S2_Quants"
    def construct(self):
        self.head("llama.cpp 三档量化实测 · 15 倍预填充内核坑", ORANGE)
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
            ("解码 71.19 tok/s 同样全场最高；16 GB 卡首选 UD-IQ2_XXS", HF),
        ], 12.6, col=ORANGE, size=17, tsize=20).move_to([0, -1.65, 0])
        self.P(FadeIn(warn, shift=UP * 0.15), rt=0.7)
        self.finish()


class S3_Params_128K(Base):
    key = "S3_Params_128K"
    def construct(self):
        self.head("参数调优与开启 128K 上下文窗口下的深度衰减", TEAL)
        t1 = T("Flash Attention & Batch 调优（pp2048）", 19, BLUE, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("FA OFF (d=4K)", 1441.88, RED),
            ("FA ON (d=4K)", 2359.08, BLUE),
            ("b512 / ub256", 1829.21, MUTED),
            ("b1024 / ub512", 2378.15, TEAL),
            ("b2048 / ub1024", 2536.27, GREEN),
        ], 2700, bw=3.3, lw=2.2, size=16, h=0.30, gap=0.14).move_to([-3.65, 0.85, 0])
        kv_note = card_rows("KV 缓存量化（d=4096）", [
            ("f16: 67.41  |  q8_0: 66.00  |  q4_0: 66.04 tok/s（损耗 ~2%）", HF),
        ], 6.3, col=TEAL, size=16, tsize=19).move_to([-3.55, -1.85, 0])
        self.P(FadeIn(t1), grow(b1), rt=0.95)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(kv_note, shift=UP * 0.15), rt=0.6)
        self.W(self.cue(2) - 0.15)
        t2 = T("开启 128K 窗口 · 深度衰减（tg128, q8_0）", 19, HF, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("0 tokens", 69.04, GREEN),
            ("4K tokens", 66.51, GREEN),
            ("16K tokens", 46.98, BLUE),
            ("32K tokens", 43.44, BLUE),
            ("64K tokens", 38.14, TEAL),
            ("128K 深度", 29.54, HF),
        ], 75, bw=3.4, lw=1.8, size=16, h=0.30, gap=0.14, fmt="{:.2f}").move_to([3.55, 0.65, 0])
        c2 = chip("3×Gated DeltaNet + 1×稀疏注意：128K 深度稳守 29.5 tok/s", color=HF, dot=HF, size=16).move_to([3.55, -2.05, 0])
        fit(c2, 6.2)
        self.P(FadeIn(t2), grow(b2), FadeIn(c2), rt=1.0)
        self.finish()


class S4_VRAM(Base):
    key = "S4_VRAM"
    def construct(self):
        self.head("开启 128K 上下文窗口 · 实测显存红线（nvidia-smi）", HF)
        t = T("各引擎/量化开启 128K（131,072）窗口总显存（GiB）", 20, FG, weight=BOLD).move_to([0, 2.55, 0])
        bars = hbars([
            ("llama.cpp UD-IQ1_S · q8（12GB 稳过）", 10.88, GREEN),
            ("llama.cpp UD-IQ2_XXS · q4（12GB 边缘）", 12.07, ORANGE),
            ("llama.cpp UD-IQ2_XXS · q8", 12.86, BLUE),
            ("Strata Compact · int8 + MTP（16GB 首选）", 14.06, HF),
            ("llama.cpp UD-IQ2_XXS · q8 + MTP", 15.32, TEAL),
            ("llama.cpp UD-IQ3_XXS · q8（24GB 档）", 17.83, PURPLE),
        ], 20.0, bw=5.4, lw=5.0, size=17, h=0.35, gap=0.18, fmt="{:.2f} GiB").move_to([0.2, 0.35, 0])
        self.P(FadeIn(t), grow(bars), rt=1.1)
        self.W(self.cue(1) - 0.15)
        foot = chip("Strata Compact + MTP 仅 14.06 GiB，比 llama.cpp + MTP (15.32 GiB) 还省 1.26 GiB", color=HF, dot=HF, size=17).move_to([0, -2.55, 0])
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()


class S5_Strata_MTP(Base):
    key = "S5_Strata_MTP"
    def construct(self):
        self.head("双引擎极限上限对决：llama.cpp vs Strata + MTP", PURPLE)
        t1 = T("Python 编码实测解码速率（tok/s）", 19, GREEN, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("llama.cpp MTP OFF", 50.06, MUTED),
            ("llama.cpp + MTP", 63.51, BLUE),
            ("Strata MTP OFF", 79.84, TEAL),
            ("Strata + MTP (极限)", 85.01, GREEN),
        ], 95.0, bw=3.4, lw=2.6, size=16, h=0.35, gap=0.18, fmt="{:.2f}").move_to([-3.65, 0.95, 0])

        t2 = T("Strata + MTP 四项任务实测（tok/s）", 19, HF, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("Python 编码 (1332t)", 85.01, GREEN),
            ("数学推理 (1141t)", 73.63, HF),
            ("工具调用 (75t)", 62.62, PURPLE),
            ("中文问答 (1324t)", 60.01, BLUE),
        ], 95.0, bw=3.4, lw=2.6, size=16, h=0.35, gap=0.18, fmt="{:.2f}").move_to([3.45, 0.95, 0])
        self.P(FadeIn(t1), grow(b1), rt=0.95)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(t2), grow(b2), rt=1.0)
        self.W(self.cue(2) - 0.15)
        c = card_rows("四项任务质量复核（max_tokens=2048 避开思考截断坑）", [
            ("工具调用 / 编码 PASS：精准命中 get_weather 与手写 O(1) LRU", GREEN),
            ("数学 / 中文问答 PASS：放宽预算至 2048 后完整输出推导与三点结论", TEAL),
            ("速度对比：Strata+MTP 工具调用 62.6 tok/s，较 llama.cpp OFF 提速 4.35×", HF),
        ], 12.6, col=PURPLE, size=16, tsize=19).move_to([0, -1.75, 0])
        self.P(FadeIn(c, shift=UP * 0.15), rt=0.7)
        self.finish()


class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        t = T("Qwen4-35B-A3B · 消费级推荐部署方案", 34, FG, weight=BOLD).to_edge(UP, buff=0.55)
        self.P(FadeIn(t, shift=DOWN * 0.15), rt=0.6)
        cards = VGroup(
            card_rows("12 GB 显卡", [
                ("引擎：llama.cpp UD-IQ1_S", BLUE),
                ("128K 窗口 + q8_0 缓存", FG),
                ("实测显存：10.88 GiB", GREEN),
            ], 4.1, col=BLUE, size=16, tsize=20),
            card_rows("16 GB 显卡极限解码（首选）", [
                ("引擎：Strata Compact + MTP", HF),
                ("128K 窗口 + int8 KV", FG),
                ("14.06 GiB · 编码 85.0 tok/s", GREEN),
            ], 4.3, col=HF, size=16, tsize=20),
            card_rows("16 GB 极速预填充", [
                ("引擎：llama.cpp UD-IQ2_XXS", TEAL),
                ("128K 窗口 + MTP Q8_0", FG),
                ("15.32 GiB · 预填充 2,440", GREEN),
            ], 4.1, col=TEAL, size=16, tsize=20),
        ).arrange(RIGHT, buff=0.22).move_to(UP * 0.55)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.15), rt=0.95)
        self.W(self.cue(1) - 0.15)
        foot = chip("宿主机建议预留 ≥24 GB 内存承载 n-gram 词表 · 实战 max_tokens 建议 ≥2048", color=HF, dot=HF, size=18).move_to(DOWN * 2.15)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()
