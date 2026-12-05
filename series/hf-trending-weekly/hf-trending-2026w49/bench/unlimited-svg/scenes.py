"""baidu/Unlimited-SVG 实测 —— Manim CE 场景。"""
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
AV_PATH = "../../assets/proc/av_svg.png"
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
    def head(self, section, color=TEAL):
        av = ImageMobject(AV_PATH).scale_to_fit_height(0.46)
        nm = M("baidu/Unlimited-SVG", 23, FG, weight=BOLD)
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
        t1 = T("Unlimited-SVG", 58, FG, weight=BOLD)
        t2 = T("8–16 GB 消费级显卡图转矢量全实测", 38, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        top = Group(av, tt).arrange(RIGHT, buff=0.42).move_to(UP * 1.95)
        date = chip("2026-12-05 · 第 49 周热榜 #3 实测 · 6.69 GB MIT", color=TEAL, size=20).next_to(top, DOWN, buff=0.32)
        self.P(FadeIn(top, shift=UP * 0.2), FadeIn(date), rt=0.8)
        self.W(self.cue(1) - 0.15)
        cards = VGroup(
            stat_card("7.20 GiB", "1024² 实测显存峰值", 3.0, 1.55, GREEN, 34, 16, "8 GB 消费卡稳跑"),
            stat_card("13.38 GiB", "2048² 实测显存峰值", 3.0, 1.55, HF, 34, 16, "越过 12GB · 需 16GB"),
            stat_card("24.3", "BF16 解码 tok/s", 3.0, 1.55, TEAL, 38, 16, "图表/风景 ~10 秒出图"),
            stat_card("100%", "XML 严格校验通过", 3.0, 1.55, BLUE, 38, 16, "6/6 组可直接编辑"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 1.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.0)
        self.finish()


class S1_Hardware(Base):
    key = "S1_Hardware"
    def construct(self):
        self.head("硬件画像 · 依赖锁版本与静默显存", BLUE)
        c1 = card_rows("测试硬件与系统环境", [
            ("GPU：NVIDIA L4（23,034 MiB，Ada sm_89，72W TDP）", HF),
            ("CPU / 内存：12 核 Intel Xeon @ 2.20GHz · 52 GiB RAM", BLUE),
            ("系统：Ubuntu 24.04.4 LTS · CUDA 13.0 · PyTorch 2.14.1", TEAL),
            ("静默显存：6.53 GiB（6,684 MiB，BF16 完整权重）", GREEN),
        ], 6.4, col=BLUE, size=16, tsize=20).move_to([-3.45, 0.8, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)
        self.W(self.cue(1) - 0.15)
        c2 = card_rows("实操第一坑：必须锁死依赖版本", [
            ("自定义 modeling_unlimitedsvg.py 依赖旧版接口", ORANGE),
            ("必须锁定：transformers==4.46.3 + tokenizers==0.20.3", RED),
            ("必须锁定：huggingface_hub==0.36.0（新版 5.x 报错）", RED),
            ("强烈建议用 uv venv 建独立虚拟环境隔离", GREEN),
        ], 6.2, col=ORANGE, size=16, tsize=20).move_to([3.55, 0.8, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S2_Resolution_VRAM(Base):
    key = "S2_Resolution_VRAM"
    def construct(self):
        self.head("1024² vs 2048²：显存红线与速度反转", HF)
        t1 = T("实测总显存占用（nvidia-smi，GiB）", 19, HF, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("BF16 空载加载", 6.53, MUTED),
            ("1024×1024 推理峰值", 7.20, GREEN),
            ("2048×2048 推理峰值", 13.38, ORANGE),
        ], 16.0, bw=3.4, lw=2.6, size=16, h=0.38, gap=0.22, fmt="{:.2f} GiB").move_to([-3.65, 1.05, 0])

        t2 = T("同一张架构图耗时与输出量对比", 19, TEAL, weight=BOLD).move_to([3.55, 2.45, 0])
        b2 = hbars([
            ("1024² 耗时 (730 tok)", 36.56, ORANGE),
            ("2048² 耗时 (498 tok)", 20.47, GREEN),
        ], 42.0, bw=3.4, lw=2.6, size=16, h=0.42, gap=0.28, fmt="{:.2f}s").move_to([3.45, 1.15, 0])
        self.P(FadeIn(t1), grow(b1), FadeIn(t2), grow(b2), rt=1.0)

        self.W(self.cue(2) - 0.15)
        box_sum = card_rows("关键工程结论：分辨率决定显存档位", [
            ("1024² 视觉激活开销仅 +0.67 GiB → 总占 7.20 GiB（8 GB 消费卡稳跑）", GREEN),
            ("2048² 无切片激活暴涨 +6.85 GiB → 总占 13.38 GiB（越过 12 GB，需 16 GB 卡）", ORANGE),
            ("但 2048² 看清细线后冗余路径大减（730→498 tok），耗时反降 44%", BLUE),
        ], 12.6, col=HF, size=17, tsize=20).move_to([0, -1.65, 0])
        self.P(FadeIn(box_sum, shift=UP * 0.15), rt=0.7)
        self.finish()


class S3_Throughput_Temp(Base):
    key = "S3_Throughput_Temp"
    def construct(self):
        self.head("三类图像 × 多温度吞吐与 XML 校验（2048²）", TEAL)
        t1 = T("Transformers BF16 解码速率（tok/s）", 19, TEAL, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("架构图 1024² T=0.0", 19.97, MUTED),
            ("架构图 2048² T=0.0", 24.33, GREEN),
            ("柱状图 2048² T=0.0", 23.73, BLUE),
            ("柱状图 2048² T=0.2", 23.42, BLUE),
            ("风景图 2048² T=0.0", 23.70, TEAL),
            ("风景图 2048² T=0.6", 23.02, TEAL),
        ], 28.0, bw=3.2, lw=2.6, size=16, h=0.30, gap=0.14, fmt="{:.2f}").move_to([-3.65, 0.55, 0])
        self.P(FadeIn(t1), grow(b1), rt=1.0)

        self.W(self.cue(1) - 0.15)
        c1 = card_rows("出图耗时与结构校验（全部 6/6 PASS）", [
            ("柱状图（T=0.0 / 0.2）：9.99s / 9.95s · 11 个矢量元素", GREEN),
            ("风景图（T=0.0 / 0.6）：9.87s / 10.16s · 13 个矢量元素", TEAL),
            ("架构图（2048² T=0.0）：20.47s · 16 个元素 · 1,328 字符", BLUE),
            ("ElementTree 严格 XML 解析 100% 通过，无截断/脏标签", HF),
        ], 6.3, col=GREEN, size=16, tsize=19).move_to([3.55, 0.85, 0])
        self.P(FadeIn(c1, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S4_Tradeoffs(Base):
    key = "S4_Tradeoffs"
    def construct(self):
        self.head("适用边界 · 引擎取舍与安全提醒", ORANGE)
        c1 = card_rows("擅长场景 vs 速度瓶颈", [
            ("强项：图标、流程图、柱状图、扁平 2D 场景（10–20s 产出干净源码）", GREEN),
            ("瓶颈：Transformers ~24 tok/s，遇 10,000+ token 复杂画作需 >7 分钟", ORANGE),
            ("批量提速：生产/批量转图请切官方 vLLM 服务（32K 上下文）", BLUE),
        ], 12.6, col=BLUE, size=17, tsize=20).move_to([0, 1.15, 0])
        self.P(FadeIn(c1, shift=UP * 0.15), rt=0.7)
        self.W(self.cue(2) - 0.15)
        c2 = card_rows("安全与工程提醒", [
            ("模型需开启 trust_remote_code=True，且社区指出源码含 eval 函数", RED),
            ("建议：仅在无敏感凭证的隔离容器 / 沙盒环境运行推理服务", ORANGE),
        ], 12.6, col=RED, size=17, tsize=20).move_to([0, -1.55, 0])
        self.P(FadeIn(c2, shift=UP * 0.15), rt=0.65)
        self.finish()


class S5_Outro(Base):
    key = "S5_Outro"
    def construct(self):
        t = T("Unlimited-SVG · 消费级显卡推荐配置", 34, FG, weight=BOLD).to_edge(UP, buff=0.55)
        self.P(FadeIn(t, shift=DOWN * 0.15), rt=0.6)
        cards = VGroup(
            card_rows("8 GB / 12 GB 消费卡", [
                ("分辨率：base_size=1024", GREEN),
                ("实测显存峰值：7.20 GiB", HF),
                ("适合：图标、Logo 与中等复杂度图表", FG),
            ], 6.0, col=GREEN, size=17, tsize=21),
            card_rows("16 GB+ 消费卡（推荐）", [
                ("分辨率：官方默认 2048×2048", BLUE),
                ("实测显存峰值：13.38 GiB", HF),
                ("结构更精简、出图反而更快（~10–20s）", FG),
            ], 6.0, col=BLUE, size=17, tsize=21),
        ).arrange(RIGHT, buff=0.4).move_to(UP * 0.55)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.18), rt=0.9)
        self.W(self.cue(1) - 0.15)
        foot = chip("环境口诀：独立 venv 锁死 transformers==4.46.3 + huggingface_hub==0.36.0 · 下期实测 Kandinsky ImageSR 2.0", color=HF, dot=HF, size=17).move_to(DOWN * 2.15)
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()
