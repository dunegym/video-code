"""ACE-Music-V1-Flash 实测场景——Manim CE 1080p30。"""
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

    def top_bar(self, sec, col=PURPLE):
        l = T("ACE-Music-V1-Flash 实测", 24, HF, weight=BOLD)
        r = VGroup(Dot(radius=0.05, color=col), T(sec, 19, MUTED)).arrange(RIGHT, buff=0.1)
        g = VGroup(l, r).arrange(RIGHT, buff=0.4).to_corner(UL, buff=0.28)
        ln = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        return VGroup(g, ln)


class S01_Intro(Base):
    key = "S01_Intro"

    def construct(self):
        badge = chip("2026 第 50 周本地部署实测 #3 · 流式音乐生成", color=PURPLE, dot=PURPLE, size=20).move_to(UP * 2.85)
        t1 = T("ACE-Music-V1-Flash", 50, FG, weight=BOLD).move_to(UP * 1.95)
        t2 = T("循环深度 · 分段卸载与 48 kHz 整曲实机压测", 30, HF, weight=BOLD).move_to(UP * 1.18)
        self.P(FadeIn(badge, shift=DOWN * 0.1), FadeIn(t1, shift=UP * 0.12), FadeIn(t2, shift=UP * 0.1), rt=0.8)

        self.W(self.cue(3) - 0.1)
        hw_title = T("实测硬件与运行时环境", 22, YELLOW, weight=BOLD).move_to(UP * 0.25)
        hw = VGroup(
            stat_card("NVIDIA L4", "Ada Lovelace · 24 GB", w=3.15, h=1.35, col=GREEN, bsize=28, note="300 GB/s 带宽 · 72W TDP"),
            stat_card("acemusic 0.1", "vLLM + 2B DiT 管线", w=3.15, h=1.35, col=PURPLE, bsize=26, note="Loop 2/3 · --staged 对照"),
            stat_card("Ubuntu 24.04", "CUDA 13.0 · 驱动 580.82", w=3.15, h=1.35, col=BLUE, bsize=26, note="12 核 Xeon · 53 GB RAM"),
            stat_card("48 kHz 立体声", "英 / 中 / 纯器乐实测", w=3.15, h=1.35, col=HF, bsize=26, note="实测生成耗时、RTFx 与净显存"),
        ).arrange(RIGHT, buff=0.22).move_to(DOWN * 0.98)
        self.P(FadeIn(hw_title), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in hw], lag_ratio=0.12), rt=0.95)
        self.finish()


class S02_WeightsSetup(Base):
    key = "S02_WeightsSetup"

    def construct(self):
        tb = self.top_bar("模块权重分布与 vLLM 冷启动调优", PURPLE)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("各子模块磁盘体积（实测 GB）", 21, PURPLE, weight=BOLD).move_to([-3.45, 2.52, 0])
        b_l = hbars([
            ("2B DiT (共享必装)", 5.90, RED),
            ("LM · BF16", 3.93, ORANGE),
            ("DSpark 草稿 (可选)", 3.11, MUTED),
            ("LM · INT8", 2.64, BLUE),
            ("LM · FP8 (推荐)", 2.56, GREEN),
            ("LM · INT4", 1.98, TEAL),
            ("音频解码器 (必装)", 0.72, HF),
        ], maxv=6.8, bw=3.1, lw=2.3, size=15, h=0.29, gap=0.14, fmt="{:.2f} GB").move_to([-3.45, 0.35, 0])

        notes = card_rows("冷启动与显存分配实操要点", [
            ("DiT (5.90 GB) + 解码器 (0.72 GB) = 6.62 GB 刚性底盘", RED),
            ("冷启动含 vLLM 与 DiT 预热编译，L4 耗时 250–315 秒", ORANGE),
            ("适合作为后台常驻服务，不适合每次写歌临时冷启", BLUE),
            ("必加 --gpu-memory-utilization 0.30 防 vLLM 抢光显存", HF),
        ], w=6.15, col=PURPLE, size=16, tsize=18).move_to([3.50, 0.35, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(notes, shift=UP * 0.12), rt=0.75)
        self.finish()


class S03_LoopStaged(Base):
    key = "S03_LoopStaged"

    def construct(self):
        tb = self.top_bar("循环深度（Loop 2 vs 3）与分段卸载（--staged）实测", BLUE)
        self.P(FadeIn(tb), rt=0.45)

        t_l = T("英文流行曲生成实时倍率（RTFx · 越高越快）", 20, GREEN, weight=BOLD).move_to([-3.45, 2.52, 0])
        b_l = hbars([
            ("FP8 · Loop 2 (流式)", 1.44, GREEN),
            ("FP8 · Loop 3 (流式)", 1.29, HF),
            ("INT4 · --staged (分段)", 0.47, RED),
        ], maxv=1.8, bw=3.1, lw=2.4, size=16, h=0.42, gap=0.28, fmt="{:.2f}×").move_to([-3.45, 0.95, 0])

        t_r = T("净显存占用对照（GB · 扣除环境基线）", 20, PURPLE, weight=BOLD).move_to([3.45, 2.52, 0])
        b_r = hbars([
            ("INT4 · --staged 待机", 6.52, TEAL),
            ("FP8 · Loop 2 峰值", 13.49, GREEN),
            ("FP8 · Loop 3 峰值", 13.49, HF),
        ], maxv=16.5, bw=3.1, lw=2.4, size=16, h=0.42, gap=0.28, fmt="{:.2f} GB").move_to([3.45, 0.95, 0])

        take = card_rows("架构与调度实测启示", [
            ("Loop 2 → Loop 3（等效 32 → 40 层）：速度仅降 10%，显存 0 增加！", HF),
            ("--staged 待机压到 6.52 GB，但取消 LM/DiT 并行重叠，速度骤降 3 倍（0.47×）", RED),
            ("16 GB 显卡首选 FP8 流式并行；8–12 GB 显卡才用 --staged 换显存", GREEN),
        ], w=12.8, col=BLUE, size=16, tsize=18).move_to(DOWN * 1.45)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(t_l), FadeIn(b_l, shift=RIGHT * 0.12), FadeIn(t_r), FadeIn(b_r, shift=RIGHT * 0.12), rt=0.85)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(take, shift=UP * 0.12), rt=0.7)
        self.finish()


class S04_SongsVRAM(Base):
    key = "S04_SongsVRAM"

    def construct(self):
        tb = self.top_bar("三类风格 48 kHz 整曲实测与 16 GB 显存红线（FP8 · Loop 2）", GREEN)
        self.P(FadeIn(tb), rt=0.45)

        cards = VGroup(
            stat_card("1.44×", "英文合成器流行", w=3.9, h=1.55, col=BLUE, bsize=38, note="27.39s 生成 39.44s 48kHz 立体声"),
            stat_card("1.56×", "中文民谣吉他弹唱", w=3.9, h=1.55, col=GREEN, bsize=38, note="26.93s 生成 42.00s 带中文人声"),
            stat_card("1.59×", "Lo-fi 纯器乐长曲", w=3.9, h=1.55, col=HF, bsize=38, note="76.95s 生成 122.32s（超 2 分钟）"),
        ).arrange(RIGHT, buff=0.35).move_to(UP * 1.35)

        vram_bar = card_rows("消费级显存红线验证（净峰值 13.49 GB）", [
            ("三首不同语言与时长曲目全程净峰值显存稳定锁定在 13.49 GB", GREEN),
            ("越长曲目越能摊薄初始编曲规划耗时，实时倍率从 1.44× 升至 1.59×", HF),
            ("16 GB 显卡（RTX 4060 Ti / 5060 Ti 16G）可直接跑满 FP8 流式并行", BLUE),
        ], w=12.4, col=GREEN, size=17, tsize=19).move_to(DOWN * 1.15)

        self.W(self.cue(1) - 0.1)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.18), rt=0.9)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(vram_bar, shift=UP * 0.12), rt=0.75)
        self.finish()


class S05_PitfallsCmd(Base):
    key = "S05_PitfallsCmd"

    def construct(self):
        tb = self.top_bar("实操踩坑总结与推荐部署命令", HF)
        self.P(FadeIn(tb), rt=0.45)

        pits = card_rows("L4 实机踩坑与避坑清单", [
            ("坑 1：vLLM 默认抢占显存致 DiT 崩溃 → 必加 --gpu-memory-utilization 0.30", ORANGE),
            ("坑 2：transformers 后端冷启超 360s 超时 → NVIDIA 卡首选 vLLM 后端", RED),
            ("坑 3：Loop 1 预热偶发显存碎片 OOM → 配 expandable_segments:True", YELLOW),
            ("取舍：16GB+ 选 FP8 流式（1.5×+）；8–12GB 选 --staged 或 audio.cpp", GREEN),
        ], w=6.55, col=ORANGE, size=16, tsize=18).move_to([-3.30, 0.35, 0])

        cmd_box = box(6.05, 4.25, color=HF, fill="#0F141B").move_to([3.55, 0.35, 0])
        ct = T("16 GB+ 显卡实测通过启动命令（FP8）", 19, HF, weight=BOLD).move_to(cmd_box.get_top() + DOWN * 0.38)
        code_lines = [
            "acemusic service start \\",
            "  --models ./models \\",
            "  --lm-backend vllm --precision fp8 \\",
            "  --loop-depth 2 \\",
            "  --gpu-memory-utilization 0.30 \\",
            "  --draft-text 0 --draft-music 0",
            "# 写歌：acemusic run \"prompt\" -o song.flac",
            "# 追求更深编曲换 --loop-depth 3（显存 0 增加）",
        ]
        cl = VGroup(*[fit(M(line, 15, GREEN if line.startswith("#") else FG), 5.55) for line in code_lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        cl.move_to(cmd_box.get_center() + DOWN * 0.24).align_to(cmd_box.get_left() + RIGHT * 0.25, LEFT)

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(pits, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(cmd_box), FadeIn(ct), FadeIn(cl, shift=UP * 0.1), rt=0.8)
        self.finish()
