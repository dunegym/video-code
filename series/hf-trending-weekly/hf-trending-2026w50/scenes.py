"""Hugging Face 本周热门 Top 5（2026 第 50 周）—— Manim CE 场景。
时间轴由 timing.json（MiniMax 语音对齐时间戳）驱动。"""
import json
import os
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

PIDS = ["ideogram", "cohere", "nanbeige", "vidu", "acemusic"]

INFO = {
    "ideogram": dict(
        chips=["image-to-image", "9.3B 单流 DiT", "原榜 #5 · 含 ComfyUI 仓"],
        what="34 层单流 Flow-Matching DiT · 12 步无 CFG 生图与编辑",
        note="受限协议 + BF16 37.98 GB（INT8 18.94 GB）· 不进入 12–16 GB 实测",
    ),
    "cohere": dict(
        chips=["ASR · Apache-2.0", "2B + 450M Nano", "原榜 #6 · 4.32 GB"],
        what="14 语 FastConformer 语音识别 · 原生 10ms 词级对齐",
        note="Open ASR 开源 #1（4.97% WER）· 进入本周本地实测队列",
    ),
    "nanbeige": dict(
        chips=["text-generation", "Apache-2.0", "原榜 #8 · 含 GGUF 仓"],
        what="3B 非词表循环 Transformer · 512K 上下文智能体模型",
        note="AA 20B 以内开源 #1 · 进入本周本地实测队列",
    ),
    "vidu": dict(
        chips=["image-to-video", "实时 1080p", "原榜 #12 · 820.61 GB"],
        what="生数 + 清华实时交互数字人（Avatar）与视频编辑（Editing）",
        note="多卡 / RTX 5090 门槛 · 不进入 12–16 GB 单卡实测队列",
    ),
    "acemusic": dict(
        chips=["text-to-audio", "循环 Transformer", "原榜 #18 · 8GB 可跑"],
        what="Qwen3.5-2B 改造 32 有效层 · 48 kHz 立体声流式整曲生成",
        note="WildSongBench 开源 #1 · 进入本周本地实测队列",
    ),
}


def T(s, size=28, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)


def M(s, size=24, color=FG, **kw):
    # Use FONT if string contains non-ASCII characters to avoid Consolas missing-glyph boxes on Windows
    f = FONT if any(ord(ch) > 127 for ch in s) else MONO
    return Text(s, font=f, font_size=size, color=color, **kw)


def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def box(w, h, color=BORDER, fill=PANEL, r=0.15, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)


def node(label, w=2.1, h=0.76, color=BLUE, size=19, sub=None, subsize=14):
    b = box(w, h, color=color, fill="#0F141B")
    t = T(label, size, FG, weight=BOLD)
    g = VGroup(t, T(sub, subsize, MUTED)).arrange(DOWN, buff=0.05) if sub else t
    fit(g, w - 0.2)
    if g.height > h - 0.12:
        g.scale_to_fit_height(h - 0.12)
    g.move_to(b)
    return VGroup(b, g)


def chip(text, color=MUTED, dot=None, size=17, fg=FG):
    t = T(text, size, fg)
    inner = VGroup(Dot(radius=0.055, color=dot), t).arrange(RIGHT, buff=0.09) if dot else VGroup(t)
    b = RoundedRectangle(
        width=inner.width + 0.30,
        height=max(0.40, inner.height + 0.16),
        corner_radius=0.16,
        stroke_color=color,
        stroke_width=1.5,
    ).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)


def avatar(pid, h=0.5):
    im = ImageMobject(A + f"av_{pid}.png").scale_to_fit_height(h)
    return Group(im, SurroundingRectangle(im, buff=0, color=BORDER, stroke_width=1.5, corner_radius=0.06))


def hbars(rows, maxv, bw=3.6, lw=2.3, size=17, h=0.30, gap=0.15, fmt="{:g}", base=0.0):
    g = VGroup()
    for i, (lab, v, c) in enumerate(rows):
        y = -i * (h + gap)
        lt = fit(T(lab, size, FG if c not in (DIM, MUTED) else MUTED), lw - 0.12).move_to([-0.14, y, 0], aligned_edge=RIGHT)
        wv = 0.04 if v is None else max((v - base) / max(maxv - base, 1e-6) * bw, 0.04)
        bar = Rectangle(width=wv, height=h, stroke_width=0).set_fill(c, 1).move_to([0, y, 0], aligned_edge=LEFT)
        vt = M("-" if v is None else fmt.format(v), size - 1, FG).next_to(bar, RIGHT, buff=0.1)
        g.add(VGroup(lt, bar, vt))
    return g


def stat_card(big, lab, w=2.05, h=1.18, col=BLUE, bsize=30, lsize=15, note=None):
    b = box(w, h, color=col, fill="#0F141B")
    bt = fit(M(big, bsize, col, weight=BOLD), w - 0.24)
    lt = fit(T(lab, lsize, FG), w - 0.22)
    g = VGroup(bt, lt)
    if note:
        g.add(fit(T(note, 13, MUTED), w - 0.22))
    g.arrange(DOWN, buff=0.06).move_to(b)
    return VGroup(b, g)


def card_rows(title, rows, w=6.35, col=BLUE, size=17, tsize=20):
    t = fit(T(title, tsize, col, weight=BOLD), w - 0.44)
    rs = VGroup(*[
        VGroup(Dot(radius=0.05, color=c or col), fit(T(r, size, FG), w - 0.72)).arrange(RIGHT, buff=0.14)
        for r, c in rows
    ])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    b = box(w, inner.height + 0.44, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.24, LEFT)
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

    def P(self, *anims, rt=0.8, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def W(self, until):
        if until > self.t + 1 / 30:
            self.wait(until - self.t)
            self.t = until

    def finish(self):
        end = self.tm["total"]
        self.W(end - 0.50)
        if self.mobjects:
            self.P(*[FadeOut(m) for m in self.mobjects], rt=0.40)
        self.W(end)
        os.makedirs("build", exist_ok=True)
        json.dump(self.ov, open(f"build/ov_{self.key}.json", "w", encoding="utf-8"), indent=1)

    def make_header(self, pid, section, color=BLUE):
        d = DATA[pid]
        av = avatar(pid, 0.46)
        rk = T(f"#{d['rank']}", 32, YELLOW, weight=BOLD)
        nm = fit(M(d["repo"], 23, FG), 7.6)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 18, MUTED)).arrange(RIGHT, buff=0.1)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.2).to_corner(UL, buff=0.28)
        line = Line(LEFT * 7.1 + UP * 3.22, RIGHT * 7.1 + UP * 3.22, color=BORDER, stroke_width=1.5)
        return Group(g, line)

    def make_left_profile(self, pid, accent=BLUE):
        d = DATA[pid]
        info = INFO[pid]
        av = avatar(pid, 0.72)
        rk = T(f"#{d['rank']}", 64, YELLOW, weight=BOLD)
        raw_lab = T(f"顺延 · 原榜 #{d['raw_rank']}", 19, MUTED)
        top_row = Group(rk, av, raw_lab).arrange(RIGHT, buff=0.24)
        owner = M(d["owner"] + " /", 21, MUTED)
        name = fit(M(d["name"], 32, FG, weight=BOLD), 5.8)
        name_blk = VGroup(owner, name).arrange(DOWN, aligned_edge=LEFT, buff=0.06)

        chips = VGroup(*[chip(c, color=BORDER, size=16) for c in info["chips"]]).arrange(RIGHT, buff=0.1)
        fit(chips, 5.95)

        c1 = stat_card(f"{d['likes']:,}", "点赞", w=1.88, h=1.08, col=RED, bsize=26)
        c2 = stat_card(f"{d['downloads']:,}", "30 天下载", w=1.88, h=1.08, col=BLUE, bsize=26)
        c3 = stat_card(f"{d['trendingScore']:g}", "热度分", w=1.88, h=1.08, col=HF, bsize=26)
        stats = VGroup(c1, c2, c3).arrange(RIGHT, buff=0.14)

        what = fit(T(info["what"], 20, FG), 5.65)
        bar = Line(what.get_corner(UL) + LEFT * 0.14, what.get_corner(DL) + LEFT * 0.14, color=accent, stroke_width=4)
        what_blk = VGroup(bar, what)
        note = fit(T(info["note"], 16, MUTED), 5.9)

        grp = Group(top_row, name_blk, chips, stats, what_blk, note).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        grp.move_to([-3.75, 0.30, 0])
        return grp


# ───────────────────────────── S01 开场
class S01_Intro(Base):
    key = "S01_Intro"

    def construct(self):
        face = Circle(radius=0.54).set_fill(HF, 1).set_stroke(width=0)
        eyes = VGroup(*[
            Ellipse(width=0.10, height=0.18).set_fill("#3A2A00", 1).set_stroke(width=0).move_to(face.get_center() + [dx, 0.13, 0])
            for dx in (-0.19, 0.19)
        ])
        mouth = Arc(radius=0.26, start_angle=PI * 1.15, angle=PI * 0.7, color="#3A2A00", stroke_width=5).move_to(face.get_center() + DOWN * 0.16)
        hands = VGroup(*[
            Circle(radius=0.15).set_fill("#F4B400", 1).set_stroke(width=0).move_to(face.get_center() + [dx, -0.37, 0])
            for dx in (-0.39, 0.39)
        ])
        emo = VGroup(face, eyes, mouth, hands)
        t1 = T("Hugging Face", 56, FG, weight=BOLD)
        t2 = T("本周热门模型 Top 5", 46, HF, weight=BOLD)
        tt = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.10)
        title = VGroup(emo, tt).arrange(RIGHT, buff=0.40).move_to(UP * 2.25)
        date = chip("2026 年第 50 周 · 12 月 12 日", color=HF, size=21).next_to(title, DOWN, buff=0.26)

        self.P(FadeIn(emo, scale=0.6), FadeIn(tt, shift=RIGHT * 0.25), rt=0.75)
        self.P(FadeIn(date, shift=UP * 0.10), rt=0.4)

        self.W(self.cue(1) - 0.1)
        skip1 = chip("Qwen4-35B-A3B 及其 14 个衍生仓占 Top 40 中 15 席", color=ORANGE, dot=ORANGE, size=17, fg=FG).next_to(date, DOWN, buff=0.22)
        self.P(FadeIn(skip1, shift=UP * 0.1), rt=0.5)

        self.W(self.cue(2) - 0.1)
        skip2 = chip("已讲一笔带过：Qwen4-35B-A3B · Unlimited-SVG · Ergo · LTX-2.5", color=BORDER, dot=MUTED, size=16, fg=MUTED).next_to(skip1, DOWN, buff=0.14)
        self.P(FadeIn(skip2, shift=UP * 0.08), rt=0.45)

        self.W(self.cue(3) - 0.1)
        cards = Group()
        for pid in PIDS:
            d = DATA[pid]
            b = box(2.50, 1.88)
            av = avatar(pid, 0.62)
            rk = T(f"#{d['rank']}", 26, YELLOW, weight=BOLD)
            nm = fit(T(d["name"], 16, FG), 2.24)
            tag = fit(T(d["pipeline_tag"], 13, MUTED), 2.24)
            Group(av, rk, nm, tag).arrange(DOWN, buff=0.08).move_to(b)
            cards.add(Group(b, av, rk, nm, tag))
        cards.arrange(RIGHT, buff=0.16).move_to(DOWN * 1.48)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.12), rt=1.0)
        self.P(cards[0][0].animate.set_stroke(YELLOW, 3), rt=0.35)
        self.finish()


# ───────────────────────────── S02 #5 ACE-Music-V1-Flash
class S02_M5(Base):
    key = "S02_M5"

    def construct(self):
        h = self.make_header("acemusic", "架构设计与实测评测", PURPLE)
        left = self.make_left_profile("acemusic", PURPLE)
        self.P(FadeIn(h), FadeIn(left, shift=RIGHT * 0.15), rt=0.7)

        # Phase 1: Looped Transformer + 3-stage streaming pipeline
        p1_title = T("循环 Transformer + 三段流式音乐链路", 22, PURPLE, weight=BOLD).move_to([3.55, 2.68, 0])
        l1 = node("8 层 Prelude", 1.75, 0.72, BLUE, 16, "输入编码")
        l2 = node("8 层 Recurrent ×2", 2.15, 0.72, PURPLE, 16, "权重复用 · 有效 32 层")
        l3 = node("8 层 Coda", 1.75, 0.72, BLUE, 16, "音乐 Token 输出")
        loop_row = VGroup(l1, Arrow(LEFT * 0.2, RIGHT * 0.2, color=MUTED, buff=0), l2, Arrow(LEFT * 0.2, RIGHT * 0.2, color=MUTED, buff=0), l3).arrange(RIGHT, buff=0.10)
        fit(loop_row, 6.25).move_to([3.55, 1.72, 0])

        s1 = node("Looped LM (2B)", 1.9, 0.78, PURPLE, 16, "编曲/ABC谱/25 tok/s")
        s2 = node("DSpark 5 层草稿", 1.9, 0.78, TEAL, 16, "投机加速解码")
        s3 = node("2B DiT + 卷积解码", 2.1, 0.78, GREEN, 16, "30.72s 窗口 · 48kHz")
        pipe_row = VGroup(s1, Arrow(LEFT * 0.18, RIGHT * 0.18, color=MUTED, buff=0), s2, Arrow(LEFT * 0.18, RIGHT * 0.18, color=MUTED, buff=0), s3).arrange(RIGHT, buff=0.08)
        fit(pipe_row, 6.25).move_to([3.55, 0.52, 0])

        specs = card_rows("关键规格（官方模型卡）", [
            ("支持 30 种语言与纯器乐，最长单曲 10 分钟 48 kHz 立体声", PURPLE),
            ("支持先写 ABC 乐谱再编辑旋律与和弦，或按参考曲翻唱", TEAL),
            ("提供 BF16 / INT8 / INT4 / FP8 / MXFP8，最低 8 GB 显卡可跑", GREEN),
        ], w=6.25, col=PURPLE, size=16, tsize=18).move_to([3.55, -1.18, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(p1_title), FadeIn(loop_row, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(pipe_row, shift=UP * 0.12), FadeIn(specs, shift=UP * 0.12), rt=0.75)

        # Phase 2: Benchmarks & Caveats
        self.W(self.cue(4) - 0.1)
        p1_grp = VGroup(p1_title, loop_row, pipe_row, specs)
        p2_title = T("WildSongBench 与评测口径分层", 22, YELLOW, weight=BOLD).move_to([3.55, 2.68, 0])
        bars = hbars([
            ("Mureka 9 (闭源 · 首音16s)", 83.94, MUTED),
            ("ACE-Music-V1-Flash (开源#1)", 83.28, PURPLE),
            ("SongBench 均分 · Flash", 65.82, GREEN),
            ("SongBench 均分 · YuE2", 64.94, BLUE),
            ("Q3O 提示词遵循 · Flash", 47.91, YELLOW),
            ("Q3O 提示词遵循 · YuE2", 46.82, DIM),
        ], maxv=95, bw=3.1, lw=2.5, size=15, h=0.28, gap=0.14, fmt="{:.2f}").move_to([3.55, 1.15, 0])
        bar_note = T("注：SongBench(×10)与 Q3O(×10) 按比例展示 · 来源：官方 WildSongBench (192题)", 13, MUTED).move_to([3.55, -0.25, 0])

        caveat = card_rows("外部口径与社区反馈", [
            ("AA 音乐人声榜第一 (1158 Elo) 为云端版 ACE Music v1，非本地 Flash", ORANGE),
            ("RTX 5090 首音延迟 4.4s，3 分 40 秒整曲耗时 55s（官方自报）", GREEN),
            ("权重为社区许可（非 OSI），audio.cpp 已有 <6 GB 社区实现", BLUE),
            ("本周纳入本地实测队列：bench/ace-music-v1-flash/", HF),
        ], w=6.25, col=YELLOW, size=16, tsize=18).move_to([3.55, -1.55, 0])

        self.P(FadeOut(p1_grp), FadeIn(p2_title), FadeIn(bars, shift=UP * 0.1), FadeIn(bar_note), rt=0.7)
        self.W(self.cue(5) - 0.1)
        self.P(FadeIn(caveat, shift=UP * 0.12), rt=0.65)
        self.finish()


# ───────────────────────────── S03 #4 GensPI/Vidu-S3
class S03_M4(Base):
    key = "S03_M4"

    def construct(self):
        h = self.make_header("vidu", "实时流式架构与权重规模", TEAL)
        left = self.make_left_profile("vidu", TEAL)
        self.P(FadeIn(h), FadeIn(left, shift=RIGHT * 0.15), rt=0.7)

        # Phase 1: Two tracks + 4 checkpoints
        p1_title = T("双任务实时流式体系 + 四套开源权重", 22, TEAL, weight=BOLD).move_to([3.55, 2.68, 0])
        t_av = node("Avatar 实时数字人", 2.95, 0.82, TEAL, 18, "口型动作同步 · 语音/指令实时驱动")
        t_ed = node("Editing 实时编辑", 2.95, 0.82, BLUE, 18, "摄像头/视频流换装 · 参考图与特效")
        tracks = VGroup(t_av, t_ed).arrange(RIGHT, buff=0.28).move_to([3.55, 1.72, 0])

        srf = chip("核心训练：Self-Replay Forcing（抑制自回归长视频漂移与糊化）", color=TEAL, dot=TEAL, size=16).move_to([3.55, 0.86, 0])

        ck1 = stat_card("133B-A24B", "Avatar Pro (W4A8)", w=2.95, h=1.08, col=TEAL, bsize=26, note="+ 13B INT8 共享精修器")
        ck2 = stat_card("19B INT8", "Avatar Mini (Dense)", w=2.95, h=1.08, col=GREEN, bsize=26, note="+ 13B INT8 共享精修器")
        ck3 = stat_card("125B-A16B", "Editing Pro (W4A8)", w=2.95, h=1.08, col=BLUE, bsize=26, note="+ 6B INT8 共享精修器")
        ck4 = stat_card("12.8B INT8", "Editing Mini (Dense)", w=2.95, h=1.08, col=PURPLE, bsize=26, note="+ 6B INT8 共享精修器")
        grid = VGroup(VGroup(ck1, ck2).arrange(RIGHT, buff=0.25), VGroup(ck3, ck4).arrange(RIGHT, buff=0.25)).arrange(DOWN, buff=0.18).move_to([3.55, -0.78, 0])

        dep = T("共用组件：LightVAE 解码器 · Wan 视频编码器 · 受限协议 T5Gemma-9B", 15, MUTED).move_to([3.55, -2.22, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(p1_title), FadeIn(tracks, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2) - 0.1)
        self.P(FadeIn(srf, shift=UP * 0.08), rt=0.5)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(grid, shift=UP * 0.12), FadeIn(dep), rt=0.75)

        # Phase 2: Report & Hardware Reality
        self.W(self.cue(4) - 0.1)
        p1_grp = VGroup(p1_title, tracks, srf, grid, dep)
        p2_title = T("官方自报评测与硬件门槛现实", 22, ORANGE, weight=BOLD).move_to([3.55, 2.68, 0])
        big_s = VGroup(
            stat_card("820.61 GB", "完整仓库总体积", w=2.95, h=1.22, col=ORANGE, bsize=28, note="218 个权重分片文件"),
            stat_card("多卡 GPU", "实时 1080p 门槛", w=2.95, h=1.22, col=RED, bsize=28, note="官方注明需多张消费级显卡"),
        ).arrange(RIGHT, buff=0.25).move_to([3.55, 1.55, 0])

        notes = card_rows("评测分层与社区讨论", [
            ("官方技术报告 (arXiv:2612.05429)：Avatar 七项全第一，Editing 领跑 RefVIE-Bench", TEAL),
            ("讨论区肯定开源诚意，但对“消费级显卡实时”定位提出质疑", ORANGE),
            ("社区探索 1–2× RTX 5090 跑 Mini 版需 SM120 NVFP4 与磁盘缓存", BLUE),
            ("远超 12–16 GB 单卡基准且依赖受限 T5Gemma，不进入本周实测", RED),
        ], w=6.25, col=ORANGE, size=16, tsize=18).move_to([3.55, -0.82, 0])

        self.P(FadeOut(p1_grp), FadeIn(p2_title), FadeIn(big_s, shift=UP * 0.12), FadeIn(notes, shift=UP * 0.12), rt=0.75)
        self.finish()


# ───────────────────────────── S04 #3 Nanbeige4.3-3B
class S04_M3(Base):
    key = "S04_M3"

    def construct(self):
        h = self.make_header("nanbeige", "循环架构 · 在线蒸馏与智能体评测", GREEN)
        left = self.make_left_profile("nanbeige", GREEN)
        self.P(FadeIn(h), FadeIn(left, shift=RIGHT * 0.15), rt=0.7)

        # Phase 1: Looped Transformer + OPD
        p1_title = T("3B 循环 Transformer + 在线策略蒸馏 (OPD)", 22, GREEN, weight=BOLD).move_to([3.55, 2.68, 0])
        st1 = node("SFT 监督微调", 1.75, 0.78, BLUE, 16, "冷启动基础能力")
        st2 = node("OPD 在线蒸馏", 2.25, 0.78, GREEN, 16, "33B 教师 · 反向KL+奖励")
        st3 = node("RL 强化学习", 1.75, 0.78, PURPLE, 16, "长程智能体精调")
        opd_row = VGroup(st1, Arrow(LEFT * 0.18, RIGHT * 0.18, color=MUTED, buff=0), st2, Arrow(LEFT * 0.18, RIGHT * 0.18, color=MUTED, buff=0), st3).arrange(RIGHT, buff=0.08)
        fit(opd_row, 6.25).move_to([3.55, 1.68, 0])

        opd_card = card_rows("OPD 核心取舍（官方技术报告）", [
            ("按助手回合切分多轮轨迹，混合思考与非思考上下文格式", GREEN),
            ("上采样工具报错、死循环恢复及规划/总结等关键结构回合", TEAL),
            ("冻结 33B 教师提供 token 级反向 KL，并叠加整句判别奖励权重", BLUE),
            ("原生支持 512K 上下文 + 快速 Non-Thinking 模式（enable_thinking=False）", YELLOW),
        ], w=6.25, col=GREEN, size=16, tsize=18).move_to([3.55, -0.55, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(p1_title), FadeIn(opd_row, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2) - 0.1)
        self.P(FadeIn(opd_card, shift=UP * 0.12), rt=0.7)

        # Phase 2: Benchmarks + AA + Community
        self.W(self.cue(3) - 0.1)
        p1_grp = VGroup(p1_title, opd_row, opd_card)
        p2_title = T("41 项基准均值（官方自报）与独立验证", 22, YELLOW, weight=BOLD).move_to([3.55, 2.68, 0])
        bars = hbars([
            ("Nanbeige4.3-3B", 50.67, GREEN),
            ("Spark-X2.6-4B", 39.25, BLUE),
            ("MiniCPM5-15B-A2.5B", 39.19, TEAL),
            ("Ornith-1.5-9B", 31.61, MUTED),
            ("Qwen3.5-9B", 30.72, DIM),
        ], maxv=60, bw=3.1, lw=2.3, size=15, h=0.28, gap=0.14, fmt="{:.2f}").move_to([3.55, 1.30, 0])
        sub_b = T("官方单项：Terminal-Bench 2.1 68.57 · SWE-bench Pro 67.85 · DeepSWE 21.24", 14, MUTED).move_to([3.55, 0.02, 0])

        ext = card_rows("第三方评测与社区反馈", [
            ("Artificial Analysis：智能指数 15（<20B 开源 #1），但输出偏长（约 121k tok）", YELLOW),
            ("社区 PR 已修复跨循环 KV 缓存与冗余 RoPE 缓冲，省掉 5.5 GB BF16 显存", GREEN),
            ("也有实测反馈长工具返回偶发漏看，且 Windows PowerShell 知识偏弱", ORANGE),
            ("本周纳入本地实测队列：bench/nanbeige4.3-3b/", HF),
        ], w=6.25, col=YELLOW, size=16, tsize=18).move_to([3.55, -1.42, 0])

        self.P(FadeOut(p1_grp), FadeIn(p2_title), FadeIn(bars, shift=UP * 0.1), FadeIn(sub_b), rt=0.7)
        self.W(self.cue(4) - 0.1)
        self.P(FadeIn(ext, shift=UP * 0.12), rt=0.65)
        self.finish()


# ───────────────────────────── S05 #2 Cohere Transcribe 2
class S05_M2(Base):
    key = "S05_M2"

    def construct(self):
        h = self.make_header("cohere", "单次前向对齐 · 公开榜与限制", BLUE)
        left = self.make_left_profile("cohere", BLUE)
        self.P(FadeIn(h), FadeIn(left, shift=RIGHT * 0.15), rt=0.7)

        # Phase 1: Architecture & HushBench
        p1_title = T("FastConformer + 编码器双时间头设计", 22, BLUE, weight=BOLD).move_to([3.55, 2.68, 0])
        e1 = node("16 kHz Log-Mel", 1.7, 0.76, MUTED, 15, "自动切分 >35s")
        e2 = node("FastConformer 编码器", 2.3, 0.76, BLUE, 16, "RoPE · QK Norm · SwiGLU")
        e3 = node("GQA 解码 + 双时间头", 2.1, 0.76, GREEN, 15, "10ms 边界 / 80ms CTC")
        arch = VGroup(e1, Arrow(LEFT * 0.16, RIGHT * 0.16, color=MUTED, buff=0), e2, Arrow(LEFT * 0.16, RIGHT * 0.16, color=MUTED, buff=0), e3).arrange(RIGHT, buff=0.06)
        fit(arch, 6.25).move_to([3.55, 1.72, 0])

        c_row = VGroup(
            stat_card("0.00%", "HushBench 静音幻觉", w=2.0, h=1.18, col=GREEN, bsize=28, note="上代为 48.71%"),
            stat_card("10 ms", "原生词级时间戳", w=2.0, h=1.18, col=BLUE, bsize=28, note="单次前向/强制对齐"),
            stat_card("4,310×", "H100 vLLM 吞吐", w=2.0, h=1.18, col=HF, bsize=28, note="Nano 可达 8,120×"),
        ).arrange(RIGHT, buff=0.14).move_to([3.55, 0.35, 0])

        modes = card_rows("实用特性与 450M Nano 兄弟版", [
            ("支持 14 语种自动识别，原生切换逐字（verbatim）与干净（clean）模式", BLUE),
            ("跳过解码器即可直接对已有文稿做强制对齐，省掉独立对齐模型", TEAL),
            ("同日发布 450M Nano 版（0.93 GB），全面超越上一代 2B 模型", GREEN),
        ], w=6.25, col=BLUE, size=16, tsize=18).move_to([3.55, -1.35, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(p1_title), FadeIn(arch, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(3) - 0.1)
        self.P(FadeIn(c_row, shift=UP * 0.12), FadeIn(modes, shift=UP * 0.12), rt=0.7)

        # Phase 2: Open ASR Leaderboard & Limitations
        self.W(self.cue(4) - 0.1)
        p1_grp = VGroup(p1_title, arch, c_row, modes)
        p2_title = T("Open ASR Leaderboard 9 集均分 WER（越低越好）", 20, YELLOW, weight=BOLD).move_to([3.55, 2.68, 0])
        bars = hbars([
            ("cohere-transcribe-2.0 (2B)", 4.97, GREEN),
            ("ishiki-asr-1.0", 5.02, BLUE),
            ("cohere-transcribe-2.0-nano", 5.77, TEAL),
            ("Qwen3-ASR-1.7B", 6.15, MUTED),
            ("cohere-03-2026 (上代)", 6.72, DIM),
            ("whisper-large-v3", 8.24, RED),
        ], maxv=9.5, bw=3.1, lw=2.55, size=15, h=0.28, gap=0.14, fmt="{:.2f}%").move_to([3.55, 1.15, 0])
        src_note = T("来源：Open ASR Leaderboard v1.18.0 (2026-12-04) · FA-Bench 强制对齐包揽前二", 13, MUTED).move_to([3.55, -0.22, 0])

        lim = card_rows("已知限制与社区反馈", [
            ("不支持原生流式、自由提示词或说话人分离，需配外部 VAD / Diarization", ORANGE),
            ("4 秒以内短音频自动语种识别掉点，建议短句显式传入 language 参数", YELLOW),
            ("讨论区报告中日文词级时间戳偶发漏字，并附临时修复补丁", RED),
            ("本周纳入本地实测队列（2B + 450M Nano）：bench/cohere-transcribe-2.0/", HF),
        ], w=6.25, col=YELLOW, size=16, tsize=18).move_to([3.55, -1.55, 0])

        self.P(FadeOut(p1_grp), FadeIn(p2_title), FadeIn(bars, shift=UP * 0.1), FadeIn(src_note), rt=0.7)
        self.W(self.cue(5) - 0.1)
        self.P(FadeIn(lim, shift=UP * 0.12), rt=0.65)
        self.finish()


# ───────────────────────────── S06 #1 Ideogram-4.6-dev
class S06_M1(Base):
    key = "S06_M1"

    def construct(self):
        h = self.make_header("ideogram", "单流 DiT 架构 · 协议与显存边界", HF)
        left = self.make_left_profile("ideogram", HF)
        self.P(FadeIn(h), FadeIn(left, shift=RIGHT * 0.15), rt=0.7)

        # Phase 1: Architecture
        p1_title = T("9.3B 全单流 DiT + 13 层多尺度视觉语言条件", 21, HF, weight=BOLD).move_to([3.55, 2.68, 0])
        n1 = node("Qwen3-VL-8B", 1.95, 0.80, BLUE, 16, "抽 13 个中间隐藏层")
        n2 = node("34 层单流 DiT", 2.05, 0.80, HF, 16, "Flow-Matching · 12 步无 CFG")
        n3 = node("FLUX.2 VAE", 1.85, 0.80, GREEN, 16, "最高 4096² · 6:1")
        arch = VGroup(n1, Arrow(LEFT * 0.16, RIGHT * 0.16, color=MUTED, buff=0), n2, Arrow(LEFT * 0.16, RIGHT * 0.16, color=MUTED, buff=0), n3).arrange(RIGHT, buff=0.06)
        fit(arch, 6.25).move_to([3.55, 1.68, 0])

        mp = chip("内置 Magic-Prompt LoRA：自动将简短提示改写为结构化 JSON", color=PURPLE, dot=PURPLE, size=16).move_to([3.55, 0.78, 0])

        feats = card_rows("设计亮点与能力边界", [
            ("放弃传统双编码器，直接用多模态大模型多中间层语义驱动文字与构图", BLUE),
            ("12 步单次采样（CFG = 1.0），省去双倍前向计算开销", GREEN),
            ("支持文生图、多轮局部编辑与参考图条件，原生对接 ComfyUI 仓", HF),
        ], w=6.25, col=HF, size=16, tsize=18).move_to([3.55, -0.95, 0])

        self.W(self.cue(1) - 0.1)
        self.P(FadeIn(p1_title), FadeIn(arch, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2) - 0.1)
        self.P(FadeIn(mp, shift=UP * 0.08), FadeIn(feats, shift=UP * 0.12), rt=0.7)

        # Phase 2: Rapidata + License + VRAM
        self.W(self.cue(4) - 0.1)
        p1_grp = VGroup(p1_title, arch, mp, feats)
        p2_title = T("外部榜单区分 · 显存规格与授权条款", 22, ORANGE, weight=BOLD).move_to([3.55, 2.68, 0])
        cards = VGroup(
            stat_card("1,818 Elo", "Rapidata 多步编辑 #1", w=2.0, h=1.22, col=HF, bsize=26, note="对应云端 Precise Edit"),
            stat_card("37.98 GB", "官方 BF16 完整权重", w=2.0, h=1.22, col=ORANGE, bsize=26, note="DiT 18.6 + Qwen3-VL 16.3"),
            stat_card("18.94 GB", "ComfyUI INT8 组合", w=2.0, h=1.22, col=BLUE, bsize=26, note="INT8 ConvRot 仍超 16GB"),
        ).arrange(RIGHT, buff=0.14).move_to([3.55, 1.50, 0])

        lic = card_rows("协议与社区观察", [
            ("开源 Dev 版侧重本地微调与工作流集成，与云端商业 Precise Edit 管线有别", ORANGE),
            ("代码 Apache-2.0；权重为非商业协议，年营收 < 100 万美元企业可免费商用", YELLOW),
            ("讨论区既惊喜于官方放 BF16，也在排查工作流参数与画质复现细节", BLUE),
            ("因 gated 协议且 INT8 组合仍超 16 GB，不纳入本周自动实测队列", RED),
        ], w=6.25, col=ORANGE, size=16, tsize=18).move_to([3.55, -0.92, 0])

        self.P(FadeOut(p1_grp), FadeIn(p2_title), FadeIn(cards, shift=UP * 0.12), FadeIn(lic, shift=UP * 0.12), rt=0.75)
        self.finish()


# ───────────────────────────── S07 总结与实测预告
class S07_Outro(Base):
    key = "S07_Outro"

    def construct(self):
        title = T("2026 第 50 周 Top 5 总结与本周实测队列", 34, HF, weight=BOLD).move_to(UP * 3.15)
        self.P(FadeIn(title, shift=DOWN * 0.15), rt=0.55)

        rows = Group()
        summaries = [
            ("ideogram", "#1 Ideogram-4.6-dev", "9.3B 单流 DiT · 12 步无 CFG 编辑", "不纳入（gated / 19–38 GB）", RED),
            ("cohere", "#2 Cohere Transcribe 2", "2B 14 语 ASR · 10ms 对齐 · 开源 #1", "纳入实测（4.32 GB）", GREEN),
            ("nanbeige", "#3 Nanbeige4.3-3B", "3B 循环 Transformer · OPD · 512K", "纳入实测（8.36 GB + GGUF）", GREEN),
            ("vidu", "#4 Vidu-S3", "实时 1080p Avatar / Editing", "不纳入（多卡 / 820.61 GB）", RED),
            ("acemusic", "#5 ACE-Music-V1-Flash", "循环 LM + DiT · 48kHz 流式整曲", "纳入实测（8 GB+ 可跑）", GREEN),
        ]
        for pid, name, desc, status, scol in summaries:
            b = box(13.2, 0.86, color=BORDER, fill=PANEL, r=0.12)
            av = avatar(pid, 0.56).move_to(b.get_left() + RIGHT * 0.50)
            nt = fit(T(name, 21, FG, weight=BOLD), 3.6).move_to(b.get_left() + RIGHT * 1.00, aligned_edge=LEFT)
            dt = fit(T(desc, 18, MUTED), 4.8).move_to(b.get_left() + RIGHT * 4.80, aligned_edge=LEFT)
            st = chip(status, color=scol, dot=scol, size=15, fg=FG).move_to(b.get_right() + LEFT * 0.22, aligned_edge=RIGHT)
            rows.add(Group(b, av, nt, dt, st))
        rows.arrange(DOWN, buff=0.14).move_to(UP * 0.45)

        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.12), rt=1.0)

        self.W(self.cue(1) - 0.1)
        foot1 = chip("榜外顺延：google/magenta-realtime-3 (#20) · openbmb/MiniCPM5-15B-A2.5B (#23)", color=BORDER, dot=BLUE, size=16, fg=MUTED).move_to(DOWN * 2.25)
        self.P(FadeIn(foot1, shift=UP * 0.1), rt=0.5)

        self.W(self.cue(2) - 0.1)
        foot2 = chip("接下来逐期上机实测：Cohere Transcribe 2  →  Nanbeige4.3-3B  →  ACE-Music-V1-Flash", color=HF, dot=HF, size=18, fg=FG).move_to(DOWN * 2.88)
        self.P(FadeIn(foot2, shift=UP * 0.1), rt=0.55)
        self.finish()
