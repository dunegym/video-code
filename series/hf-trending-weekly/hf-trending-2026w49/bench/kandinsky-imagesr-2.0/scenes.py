"""kandinskylab/Kandinsky-ImageSR-2.0 实测 —— Manim CE 场景。"""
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
AV_PATH = "../../assets/proc/av_kandinsky.png"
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
    def head(self, section, color=PURPLE):
        av = ImageMobject(AV_PATH).scale_to_fit_height(0.46)
        nm = M("kandinskylab/Kandinsky-ImageSR-2.0", 22, FG, weight=BOLD)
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
        t1 = T("Kandinsky ImageSR 2.0", 54, FG, weight=BOLD)
        t2 = T("无提示词 4K 扩散超分实机压测", 38, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        top = Group(av, tt).arrange(RIGHT, buff=0.42).move_to(UP * 1.95)
        date = chip("2026-12-05 · 第 49 周热榜 #4 实测 · 8.13 GB MIT", color=PURPLE, size=20).next_to(top, DOWN, buff=0.32)
        self.P(FadeIn(top, shift=UP * 0.2), FadeIn(date), rt=0.8)
        self.W(self.cue(1) - 0.15)
        cards = VGroup(
            stat_card("1.76s", "1024² ×1 编译耗时", 3.0, 1.55, GREEN, 38, 16, "torch.compile -18%"),
            stat_card("15.61s", "2048² ×2 编译耗时", 3.0, 1.55, BLUE, 36, 16, "较 Eager 提速 18.7%"),
            stat_card("12.40 GiB", "512 → 4K 恒定显存", 3.0, 1.55, HF, 34, 16, "单瓦片滑窗不爆卡"),
            stat_card("0 开销", "Creativity 0/4/8", 3.0, 1.55, PURPLE, 36, 16, "改档位不降速"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 1.15)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.14), rt=1.0)
        self.finish()


class S1_Hardware(Base):
    key = "S1_Hardware"
    def construct(self):
        self.head("硬件画像 · 零文本烘焙与开箱运行时", BLUE)
        c1 = card_rows("测试硬件与系统环境", [
            ("GPU：NVIDIA L4（23,034 MiB，Ada sm_89，72W TDP）", HF),
            ("CPU / 内存：12 核 Intel Xeon @ 2.20GHz · 52 GiB RAM", BLUE),
            ("系统：Ubuntu 24.04.4 LTS · CUDA 13.0 · PyTorch 2.14.1", TEAL),
            ("运行时：kandinsky-image-sr 1.1.1（开箱即用）", GREEN),
        ], 6.4, col=BLUE, size=16, tsize=20).move_to([-3.45, 0.8, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.18), rt=0.7)
        self.W(self.cue(1) - 0.15)
        c2 = card_rows("无提示词架构带来的显存红利", [
            ("DiT 主干 7.39 GiB + FLUX.1 schnell VAE = 8.04 GiB 空载", PURPLE),
            ("零文本条件与 26 步视觉调制全部预烘焙进权重", HF),
            ("无需加载 T5 / CLIP 文本编码器，28.8 秒完成冷加载", GREEN),
        ], 6.2, col=PURPLE, size=16, tsize=20).move_to([3.55, 0.8, 0])
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S2_Scale_Latency(Base):
    key = "S2_Scale_Latency"
    def construct(self):
        self.head("六组分辨率实测 · 单瓦片滑窗决定耗时", PURPLE)
        t = T("BF16 Eager 中位耗时（秒，Creativity=4）", 20, HF, weight=BOLD).move_to([0, 2.55, 0])
        bars = hbars([
            ("512 → 512 (×1 · 1 瓦片)", 2.10, GREEN),
            ("512 → 1024 (×2 · 1 瓦片)", 2.12, GREEN),
            ("1024 → 1024 (×1 · 1 瓦片)", 2.15, TEAL),
            ("512 → 2048 (×4 · 2K 滑窗)", 19.00, BLUE),
            ("1024 → 2048 (×2 · 2K 滑窗)", 19.19, BLUE),
            ("1024 → 4096 (×4 · 4K 滑窗)", 53.99, PURPLE),
        ], 60.0, bw=6.0, lw=4.2, size=17, h=0.33, gap=0.16, fmt="{:.2f}s").move_to([0.2, 0.45, 0])
        self.P(FadeIn(t), grow(bars), rt=1.1)
        self.W(self.cue(2) - 0.15)
        foot = chip("规律：以 1024² + 25% 重叠逐块推理 → 耗时完全由目标输出分辨率的瓦片数决定", color=HF, dot=HF, size=17).move_to([0, -2.55, 0])
        fit(foot, 13.0)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()


class S3_VRAM_Compile(Base):
    key = "S3_VRAM_Compile"
    def construct(self):
        self.head("4K 恒定显存红线 · Creativity 与编译提速", HF)
        t1 = T("torch.compile 加速实测（1024² 输入，秒）", 19, GREEN, weight=BOLD).move_to([-3.55, 2.45, 0])
        b1 = hbars([
            ("×1 Eager", 2.15, MUTED),
            ("×1 Compiled (-18.0%)", 1.76, GREEN),
            ("×2 Eager (2048²)", 19.19, MUTED),
            ("×2 Compiled (-18.7%)", 15.61, HF),
        ], 22.0, bw=3.3, lw=2.6, size=16, h=0.34, gap=0.18, fmt="{:.2f}s").move_to([-3.65, 0.85, 0])
        c_cr = card_rows("Creativity 滑块耗时实测（512→1024）", [
            ("c=0: 2.18s  |  c=4: 2.12s  |  c=8: 2.18s", PURPLE),
            ("仅调整起始时间步 t，零额外计算开销", GREEN),
        ], 6.3, col=PURPLE, size=16, tsize=19).move_to([-3.55, -1.75, 0])
        self.P(FadeIn(t1), grow(b1), rt=0.95)
        self.W(self.cue(2) - 0.15)
        self.P(FadeIn(c_cr, shift=UP * 0.15), rt=0.6)

        c_vram = card_rows("消费级显存红线（全程恒定不随 4K 暴涨）", [
            ("512² / 1024² / 2048² / 4096²：PyTorch 峰值均 11.0–11.2 GiB", GREEN),
            ("nvidia-smi 总显存：Eager 12.40 GiB / Compiled 12.79 GiB", HF),
            ("16 GB 消费卡：满血 BF16 + torch.compile 稳出 4K", BLUE),
            ("8–12 GB 消费卡：切官方 GGUF Q8_0 / INT8 / W4A8 ConvRot", ORANGE),
        ], 6.2, col=HF, size=16, tsize=19).move_to([3.55, 0.45, 0])
        self.P(FadeIn(c_vram, shift=LEFT * 0.2), rt=0.7)
        self.finish()


class S4_Outro(Base):
    key = "S4_Outro"
    def construct(self):
        t = T("Kandinsky ImageSR 2.0 · 落地与参数口诀", 34, FG, weight=BOLD).to_edge(UP, buff=0.55)
        self.P(FadeIn(t, shift=DOWN * 0.15), rt=0.6)
        cards = VGroup(
            card_rows("显存选型建议", [
                ("16 GB+ 卡：BF16 + torch.compile（12.79 GiB）", GREEN),
                ("8–12 GB 卡：官方 GGUF Q8_0 / INT8 / W4A8", BLUE),
                ("ComfyUI：comfy node registry-install kandinsky-imagesr", TEAL),
            ], 6.1, col=GREEN, size=16, tsize=20),
            card_rows("Creativity 0–8 实用口诀", [
                ("0–2 档：文字、序列号、证件、UI 截图（保真不改字）", HF),
                ("4–6 档：人像发丝、皮肤质感与风景纹理增强", PURPLE),
                ("7–8 档：强脑补重绘，慎用于需忠实原图的场景", ORANGE),
            ], 6.1, col=PURPLE, size=16, tsize=20),
        ).arrange(RIGHT, buff=0.35).move_to(UP * 0.45)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.18), rt=0.9)
        self.W(self.cue(1) - 0.15)
        foot = chip("16 GB 卡 BF16 + torch.compile 稳出 4K（12.79 GiB）· 8–12 GB 卡选官方量化", color=HF, dot=HF, size=18).move_to(DOWN * 2.2)
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.6)
        self.finish()
