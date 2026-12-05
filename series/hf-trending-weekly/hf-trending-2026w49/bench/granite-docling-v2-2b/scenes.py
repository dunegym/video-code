"""ibm-granite/granite-docling-v2-2b 实测 —— Manim CE 场景。"""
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
AV_PATH = "../../assets/proc/av_docling.png"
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
        nm = M("ibm-granite/granite-docling-v2-2b", 22, FG, weight=BOLD)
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
        t1 = T("Granite Docling V2 2B", 54, FG, weight=BOLD)
        t2 = T("6 GB 消费级显卡端到端文档解析实测", 38, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        top = Group(av, tt).arrange(RIGHT, buff=0.42).move_to(UP * 1.95)
        date = chip("2026-12-05 · 第 49 周热榜 #5 压轴实测 · 5.38 GB Apache-2.0", color=BLUE, size=20).next_to(top, DOWN, buff=0.32)
        self.P(FadeIn(top, shift=UP * 0.2), FadeIn(date), rt=0.8)
        self.W(self.cue(1) - 0.15)
        cards = VGroup(
            stat_card("5.15 GiB", "BF16 单页实测显存", 3.0, 1.55, GREEN, 34, 16, "6 GB / 8 GB 卡稳跑"),
            stat_card("3.47×", "Batch=4 并发提速", 3.0, 1.55, HF, 38, 16, "102.8 tok/s · 仅 5.31G"),
            stat_card("2.59×", "[<table>] 按需抽表", 3.0, 1.55, BLUE, 38, 16, "3.90s · 省 66% token"),
            stat_card("6 / 6", "DocLang 严格通过", 3.0, 1.55, TEAL, 38, 16, "表格零误差转 Markdown"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 1.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.0)
        self.finish()


class S1_Hardware(Base):
    key = "S1_Hardware"
    def construct(self):
        self.head("硬件画像 · 依赖要求与关键解码坑", BLUE)
        c1 = card_rows("测试硬件与系统环境", [
            ("GPU：NVIDIA L4（23,034 MiB，Ada sm_89，72W TDP）", HF),
            ("CPU / 内存：12 核 Intel Xeon @ 2.20GHz · 52 GiB RAM", BLUE),
            ("系统：Ubuntu 24.04.4 LTS · CUDA 13.0 · PyTorch 2.14.1", TEAL),
            ("空载显存：5.13 GiB（5,248 MiB，BF16 37.4s 冷加载）", GREEN),
        ], 6.4, col=BLUE, size=16, tsize=20).move_to([-3.45, 0.8, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)
        self.W(self.cue(2) - 0.15)
        c2 = card_rows("实操核心避坑（必看）", [
            ("必须升级 transformers>=5.23.0 + docling-core", BLUE),
            ("解码务必设 skip_special_tokens=False", RED),
            ("否则 DocLang 标签与 512 坐标 token 会被全部洗掉", ORANGE),
            ("PDF 推荐 144 DPI 渲染为图像后直接送入模型", GREEN),
        ], 6.2, col=RED, size=16, tsize=20).move_to([3.55, 0.8, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S2_Prompts_Pages(Base):
    key = "S2_Prompts_Pages"
    def construct(self):
        self.head("三类文档耗时与 DocLang 按需提示词提速", TEAL)
        t1 = T("全页解析耗时（秒，BF16 ~28.5 tok/s）", 19, BLUE, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("代码片段页 (116 tok)", 4.09, GREEN),
            ("财务表格页 (199 tok)", 6.86, TEAL),
            ("综合报告页 (288 tok)", 10.09, BLUE),
        ], 12.0, bw=3.3, lw=2.6, size=16, h=0.38, gap=0.22, fmt="{:.2f}s").move_to([-3.65, 1.05, 0])

        t2 = T("同一报告页：四档提示词输出与耗时", 19, HF, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("<doclang> 全页 (288t)", 10.09, MUTED),
            ("[<ocr>,<layout>] (195t)", 7.08, BLUE),
            ("[<ocr>] 纯文本 (147t)", 5.44, TEAL),
            ("[<table>] 仅表格 (98t)", 3.90, GREEN),
        ], 12.0, bw=3.1, lw=2.8, size=16, h=0.34, gap=0.18, fmt="{:.2f}s").move_to([3.45, 0.85, 0])
        self.P(FadeIn(t1), grow(b1), rt=0.95)
        self.W(self.cue(1) - 0.15)
        self.P(FadeIn(t2), grow(b2), rt=1.0)
        foot = chip("按需抽表 [<table>] 直接省掉 66% 无效 token，单页耗时从 10.09s 砍至 3.90s（提速 2.59×）", color=GREEN, dot=GREEN, size=17).move_to([0, -2.35, 0])
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()


class S3_Batch_VRAM(Base):
    key = "S3_Batch_VRAM"
    def construct(self):
        self.head("Batch=1 vs Batch=4 吞吐扩展与 6 GB 显存红线", HF)
        t1 = T("财务表格页并发吞吐对比（tok/s）", 19, HF, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("Batch=1 (0.15 页/s)", 28.96, BLUE),
            ("Batch=4 (0.52 页/s)", 102.82, GREEN),
        ], 115.0, bw=3.5, lw=2.5, size=17, h=0.45, gap=0.32, fmt="{:.1f}").move_to([-3.65, 1.15, 0])

        t2 = T("对应 nvidia-smi 总显存（GiB）", 19, TEAL, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("BF16 空载加载", 5.13, MUTED),
            ("Batch=1 单页推理", 5.15, BLUE),
            ("Batch=4 四页并发", 5.31, GREEN),
        ], 8.0, bw=3.5, lw=2.4, size=17, h=0.38, gap=0.22, fmt="{:.2f} GiB").move_to([3.45, 0.95, 0])
        self.P(FadeIn(t1), grow(b1), FadeIn(t2), grow(b2), rt=1.0)
        self.W(self.cue(1) - 0.15)
        c = card_rows("高性价比并发扩展 + 生产级进阶", [
            ("Batch 1 → 4：吞吐暴涨 3.47×，显存仅增加 0.16 GiB（5.15 → 5.31 GiB）", GREEN),
            ("6 GB / 8 GB 消费级显卡即可直接跑满 BF16 批量文档转换", HF),
            ("更高并发建议切 vLLM + 3 层 MTP 投机解码（官方 H100 可达 10.1 页/秒）", BLUE),
        ], 12.6, col=HF, size=17, tsize=20).move_to([0, -1.65, 0])
        self.P(FadeIn(c, shift=UP * 0.15), rt=0.7)
        self.finish()


class S4_Quality_Outro(Base):
    key = "S4_Quality_Outro"
    def construct(self):
        self.head("真实解析抽检（通过项与瑕疵）· 本周四期收官", GREEN)
        c1 = card_rows("通过项（6/6 严格反序列化为 Markdown）", [
            ("财务表格：Q1–Q4 营收/利润/同比增长率 100% 零误差", GREEN),
            ("综合报告：多级标题、列表、表格与 512 坐标全部完整", GREEN),
            ("仅抽表 [<table>]：干净输出纯 Markdown 表格，无冗余正文", TEAL),
        ], 6.2, col=GREEN, size=16, tsize=19).move_to([-3.55, 0.95, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)

        self.W(self.cue(1) - 0.15)
        c2 = card_rows("客观记录的两处真实小瑕疵", [
            ("代码页：doc.export_to_markdown() 漏掉小数点变粘连", ORANGE),
            ("纯文本模式：Always set 被多补了一个 s（Always sets）", ORANGE),
            ("建议：严谨代码或财务合同归档建议配合规则校验复核", RED),
        ], 6.2, col=ORANGE, size=16, tsize=19).move_to([3.55, 0.95, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.7)

        self.W(self.cue(2) - 0.15)
        foot = chip("2026 第 49 周（1 期热榜 + 4 期本地实测）全部交付完成 · 下周见", color=HF, dot=HF, size=18).move_to([0, -2.35, 0])
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()
