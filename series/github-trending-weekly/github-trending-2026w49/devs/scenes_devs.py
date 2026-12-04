"""GitHub 周热榜开发者 Top 5（2026 第 49 周）—— Manim CE 场景。
时间轴由 timing_devs.json（MiniMax 语音对齐时间戳）驱动。"""
import json, os, pathlib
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
TM = json.load(open("timing_devs.json", encoding="utf-8"))
DATA = json.load(open("data.json", encoding="utf-8"))
A = "assets/proc/"
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED = "#E6EDF3", "#8B949E"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
LANG_COLOR = {"Rust": "#DEA584", "Python": "#3572A5", "Clojure": "#DB5855", "TypeScript": "#3178C6", "Go": "#00ADD8"}
LOGIN = {k: v["login"] for k, v in DATA.items() if not k.startswith("_")}
REPO = {k: f"{v['owner']}/{v['repo']}" for k, v in DATA.items() if not k.startswith("_")}

def T(s, size=28, color=FG, font=FONT, **kw): return Text(s, font=font, font_size=size, color=color, **kw)
def M(s, size=24, color=FG, **kw): return Text(s, font=MONO, font_size=size, color=color, **kw)
def fit(m, w):
    if m.width > w: m.scale_to_fit_width(w)
    return m
def box(w, h, color=BORDER, fill=PANEL, r=0.16, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)
def node(label, w=2.2, h=0.8, color=BLUE, size=22, sub=None, subsize=15):
    b = box(w, h, color=color)
    t = T(label, size, FG)
    g = VGroup(t, T(sub, subsize, MUTED)).arrange(DOWN, buff=0.06) if sub else t
    fit(g, w - 0.24)
    if g.height > h - 0.12: g.scale_to_fit_height(h - 0.12)
    g.move_to(b)
    return VGroup(b, g)
def chip(text, color=MUTED, dot=None, size=20, font=FONT):
    t = Text(text, font=font, font_size=size, color=FG)
    inner = VGroup(Dot(radius=0.07, color=dot), t).arrange(RIGHT, buff=0.12) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.36, height=max(0.44, inner.height + 0.2), corner_radius=0.2,
                         stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)
def gh_star(r=0.13, color=YELLOW):
    return Star(5, outer_radius=r, inner_radius=r * 0.45, color=color, fill_opacity=1, stroke_width=0)
def avatar(did, h=0.5):
    im = ImageMobject(A + f"avatar_{LOGIN[did]}.png").scale_to_fit_height(h)
    return Group(im, SurroundingRectangle(im, buff=0, color=BORDER, stroke_width=1.5, corner_radius=0.06))
def picture(path, width=None, height=None, credit=None, csize=15):
    im = ImageMobject(path)
    if width: im.scale_to_fit_width(width)
    if height and im.height > height: im.scale_to_fit_height(height)
    fr = SurroundingRectangle(im, buff=0.02, color=BORDER, stroke_width=2)
    g = Group(im, fr)
    cap = T(credit, csize, MUTED).next_to(g, DOWN, buff=0.08) if credit else None
    return g, cap
def arrow(a, b, col=MUTED, sw=3, buff=0.1):
    return Arrow(a, b, buff=buff, color=col, stroke_width=sw, max_tip_length_to_length_ratio=0.18)
def card_rows(title, rows, w, col=BLUE, size=20):
    t = fit(T(title, 24, col, weight=BOLD), w - 0.6)
    rs = VGroup(*[VGroup(Dot(radius=0.06, color=c or col), fit(T(r, size, FG), w - 0.85)).arrange(RIGHT, buff=0.15) for r, c in rows])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
    b = box(w, inner.height + 0.58, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.3, LEFT)
    return VGroup(b, t, rs)


class Base(Scene):
    key = ""
    def setup(self):
        self.camera.background_color = BG
        self.tm = TM[self.key]; self.t = 0.0; self.ov = []
    def cue(self, i): return self.tm["cues"][min(i, len(self.tm["cues"]) - 1)]["start"]
    def P(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw); self.t += rt
    def W(self, until):
        if until > self.t + 1 / 30:
            self.wait(until - self.t); self.t = until
    def finish(self):
        end = self.tm["total"]
        self.W(end - 0.55)
        self.P(*[FadeOut(m) for m in self.mobjects], rt=0.45)
        self.W(end)
        pathlib.Path("build/scenes").mkdir(parents=True, exist_ok=True)
        json.dump(self.ov, open(f"build/scenes/ov_{self.key}.json", "w", encoding="utf-8"), indent=1)
    def header(self, did, section, color=BLUE):
        d = DATA[did]
        av = avatar(did, 0.48)
        rk = T(f"#{d['rank']}", 32, YELLOW, weight=BOLD)
        nm = fit(M(f"{d['display_name']} · {d['repo']}", 23, FG), 6.5)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 18, MUTED)).arrange(RIGHT, buff=0.1)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.2).to_corner(UL, buff=0.3)
        line = Line(LEFT * 7.1 + UP * 3.25, RIGHT * 7.1 + UP * 3.25, color=BORDER, stroke_width=1.5)
        return Group(g, line)
    def counter(self, label, value, color, w=2.9, with_star=True):
        b = box(w, 1.18)
        lab = T(label, 18, MUTED).move_to(b.get_top() + DOWN * 0.27)
        vt = ValueTracker(0)
        num = always_redraw(lambda: fit(M(f"{int(vt.get_value()):,}", 35, color, weight=BOLD), w - (0.75 if with_star else 0.45))
                            .move_to(b.get_center() + DOWN * 0.18 + (RIGHT * 0.18 if with_star else ORIGIN)))
        if with_star:
            st = always_redraw(lambda: gh_star(0.14, color).next_to(num, LEFT, buff=0.12))
            return VGroup(b, lab, num, st), vt.animate(rate_func=rate_functions.ease_out_cubic).set_value(value)
        return VGroup(b, lab, num), vt.animate(rate_func=rate_functions.ease_out_cubic).set_value(value)


class DevIntroScene(Base):
    did = ""
    def construct(self):
        d = DATA[self.did]
        rank = T(f"#{d['rank']}", 96, YELLOW, weight=BOLD).to_corner(UL, buff=0.45)
        rank_lab = T("周热榜开发者", 22, MUTED).next_to(rank, RIGHT, buff=0.2).align_to(rank, DOWN).shift(UP * 0.15)
        av = avatar(self.did, 0.92)
        dname = fit(T(d["display_name"], 36, FG, weight=BOLD), 4.6)
        login_t = M("@" + d["login"], 22, MUTED)
        bio_t = fit(T(d["bio"], 19, TEAL), 4.8)
        info = VGroup(dname, login_t, bio_t).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        person = Group(av, info).arrange(RIGHT, buff=0.22).next_to(rank, DOWN, buff=0.22).align_to(rank, LEFT)

        rep_lbl = T("代表项目", 17, YELLOW).next_to(person, DOWN, buff=0.24).align_to(rank, LEFT)
        rep_nm = fit(M(REPO[self.did], 26, FG, weight=BOLD), 5.0).next_to(rep_lbl, RIGHT, buff=0.14)
        rep_row = VGroup(rep_lbl, rep_nm)

        chips = VGroup(
            chip(d["language"], dot=LANG_COLOR.get(d["language"], MUTED), size=19),
            chip(d["license"], size=19),
            chip(d["latest"], color=BLUE, size=19),
        ).arrange(RIGHT, buff=0.14)
        fit(chips, 5.9)
        chips.next_to(rep_row, DOWN, buff=0.22).align_to(rank, LEFT)

        c1, a1 = self.counter("代表项目 Stars", d["total"], YELLOW, w=2.9, with_star=True)
        c2, a2 = self.counter("GitHub 关注者", d["followers"], FG, w=2.9, with_star=False)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=0.18).next_to(chips, DOWN, buff=0.28).align_to(rank, LEFT)
        what = fit(T(d["what"], 24, FG), 6.0).next_to(cards, DOWN, buff=0.32).align_to(rank, LEFT).shift(RIGHT * 0.16)
        bar = Line(what.get_corner(UL) + LEFT * 0.14, what.get_corner(DL) + LEFT * 0.14, color=BLUE, stroke_width=4)
        allg = Group(rank, rank_lab, person, rep_row, chips, cards, what, bar)
        dy = 0.28 - (allg.get_top()[1] + allg.get_bottom()[1]) / 2
        allg.shift(UP * dy)

        self.P(FadeIn(rank, shift=RIGHT * 0.25), FadeIn(rank_lab), FadeIn(person, shift=UP * 0.2), rt=0.85)
        self.P(FadeIn(rep_row), LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in chips], lag_ratio=0.16), rt=0.65)
        self.W(self.cue(1) - 0.3)
        self.P(FadeIn(c1), FadeIn(c2), rt=0.3)
        self.P(a1, a2, rt=1.4)
        self.P(FadeIn(what, shift=RIGHT * 0.2), Create(bar), rt=0.6)
        self.W(self.cue(2) if len(self.tm["cues"]) > 2 else self.t)
        self.right()
        self.finish()
    def right(self): pass


# ───────────────────────────── 片头
class S0_Intro(Base):
    key = "S0_Intro"
    def construct(self):
        grid = NumberPlane(x_range=[-8, 8, 1], y_range=[-5, 5, 1],
                           background_line_style={"stroke_color": "#1B2230", "stroke_width": 1}, axis_config={"stroke_opacity": 0})
        self.add(grid)
        star = gh_star(0.4).move_to(UP * 2.4)
        title = VGroup(T("GitHub 周热榜开发者", 56, FG, weight=BOLD), T("Top 5", 56, YELLOW, weight=BOLD)).arrange(RIGHT, buff=0.28)
        fit(title, 13.0).next_to(star, DOWN, buff=0.26)
        date = chip("2026 · 第 49 周 · 12 月 4 日", color=YELLOW, size=24).next_to(title, DOWN, buff=0.26)
        self.P(GrowFromCenter(star), FadeIn(title, shift=UP * 0.3), rt=0.9)
        self.P(Rotate(star, angle=TAU / 5), FadeIn(date, shift=UP * 0.15), rt=0.6)
        order = ["mervin", "cbcoutinho", "tiensonqin", "t8y2", "saladday"]
        avs = Group(*[
            Group(avatar(p, 0.85), fit(T(DATA[p]["display_name"], 17, FG), 2.1), fit(M(DATA[p]["repo"], 14, MUTED), 2.1)).arrange(DOWN, buff=0.06)
            for p in order
        ]).arrange(RIGHT, buff=0.36).next_to(date, DOWN, buff=0.36)
        self.P(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in avs], lag_ratio=0.16), rt=1.3)
        self.W(self.cue(1))
        tags = VGroup(
            chip("离线智能体栈", color=PURPLE, size=19), chip("私有云 MCP", color=BLUE, size=19),
            chip("知识图谱记忆", color=TEAL, size=19), chip("25MB 百库客户端", color=ORANGE, size=19),
            chip("AI 终端总控台", color=GREEN, size=19),
        ).arrange(RIGHT, buff=0.14).next_to(avs, DOWN, buff=0.32)
        fit(tags, 13.2)
        self.P(LaggedStart(*[FadeIn(c, scale=0.85) for c in tags], lag_ratio=0.14), rt=1.3)
        self.finish()


# ───────────────────────────── #5 Mervin Praison / PraisonAI
class D5a(DevIntroScene):
    key = "D5a"; did = "mervin"
    def right(self):
        g, cap = picture(A + "praison-claw.png", width=6.1, height=4.3, credit="图：PraisonAI 官方控制台界面", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class D5b(Base):
    key = "D5b"
    def construct(self):
        self.add(self.header("mervin", "五层智能体栈 × 强监管移交机制", PURPLE))
        layers = VGroup(
            node("1 · Prompt  提示词", 5.8, 0.72, BLUE, 19, "角色 · 目标 · 输出模板"),
            node("2 · Context 上下文", 5.8, 0.72, TEAL, 19, "记忆写入 · 检索 · 自动压缩 · 隔离"),
            node("3 · Harness 护栏", 5.8, 0.72, GREEN, 19, "工具 · MCP · 人工审批 · 钩子"),
            node("4 · Loop    执行循环", 5.8, 0.72, YELLOW, 19, "反思 · 自主度 · 死循环检测"),
            node("5 · Graph   编排图", 5.8, 0.72, PURPLE, 19, "路由 · 并行 · 循环 · 多代理协作"),
        ).arrange(DOWN, buff=0.16).move_to([-3.3, 0.25, 0])
        outer = SurroundingRectangle(layers, buff=0.22, color=ORANGE, stroke_width=2.5, corner_radius=0.18)
        olbl = T("外层 Managed：Docker / E2B / Modal 沙盒或托管", 16, ORANGE).next_to(outer, DOWN, buff=0.08)
        self.P(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in layers], lag_ratio=0.12), rt=1.1)
        self.P(Create(outer), FadeIn(olbl), rt=0.7)
        self.W(self.cue(2))
        rc = card_rows("Private AI（银行 / 保险 / 医院）", [
            ("逐任务验收：先过测试再移交 AI", GREEN),
            ("质量下滑自动回滚至人工或旧方案", RED),
            ("每一步调用留痕，满足监管审计", YELLOW),
        ], 5.8, ORANGE, 19).move_to([3.45, 0.35, 0])
        self.P(FadeIn(rc, shift=LEFT * 0.2), rt=0.9)
        self.finish()

class D5c(Base):
    key = "D5c"
    def construct(self):
        self.add(self.header("mervin", "完全离线运行与模块化拆包", PURPLE))
        g, cap = picture(A + "praison-bot.png", width=6.1, height=4.2, credit="图：PraisonAI Bot 跨平台网关", csize=14)
        g.move_to([-3.4, 0.3, 0]); cap.next_to(g, DOWN, buff=0.08)
        c1 = card_rows("零外网本地模型栈", [
            ("直连 Ollama / vLLM / LM Studio", GREEN),
            ("无需云端 API 密钥，数据留在本机", BLUE),
        ], 5.9, GREEN, 19).move_to([3.5, 1.5, 0])
        c2 = card_rows("按需拆包（避免重依赖）", [
            ("praisonaiagents 轻量核心 · praisonai-code 终端", PURPLE),
            ("praisonai-bot 网关 · praisonai-mcp · train 微调", TEAL),
            ("自报 200 万+ 下载 · 近一年 600+ 发版（v4.8.7）", YELLOW),
        ], 5.9, PURPLE, 18).move_to([3.5, -1.15, 0])
        self.P(FadeIn(g), FadeIn(cap), FadeIn(c1, shift=LEFT * 0.2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=UP * 0.2), rt=0.9)
        self.finish()


# ───────────────────────────── #4 Chris Coutinho / nextcloud-mcp-server
class D4a(DevIntroScene):
    key = "D4a"; did = "cbcoutinho"
    def right(self):
        rc = card_rows("作者技术脉络（荷兰数据工程师）", [
            ("早年：Fortran 数值计算（generic_rk / learn_dg）", MUTED),
            ("近两年：专注自托管私有云 Nextcloud 生态", BLUE),
            ("并行推进：nextcloud-mcp-server + astrolabe", GREEN),
            ("目标：让私有云沉淀数据安全接入外部 AI", YELLOW),
        ], 6.0, BLUE, 19).move_to([3.65, 0.35, 0])
        self.P(FadeIn(rc, shift=LEFT * 0.25), rt=0.9)

class D4b(Base):
    key = "D4b"
    def construct(self):
        self.add(self.header("cbcoutinho", "Login Flow v2 × 110+ 私有云工具", BLUE))
        n1 = node("外部 MCP 客户端", 2.9, 1.2, BLUE, 20, "Claude Code / IDE / 桌面端")
        n2 = node("nextcloud-mcp-server", 3.6, 1.4, YELLOW, 21, "Python · Login Flow v2\n透明代管每用户应用密码")
        n3 = node("15+ Nextcloud 应用", 3.4, 1.4, GREEN, 20, "Notes / Calendar / Files+OCR\nDeck / Mail / Talk / Activity")
        row = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.65).move_to([0, 1.25, 0])
        a1 = arrow(n1.get_right(), n2.get_left(), BLUE)
        a2 = arrow(n2.get_right(), n3.get_left(), GREEN)
        self.P(FadeIn(n1), Create(a1), FadeIn(n2), Create(a2), FadeIn(n3), rt=1.1)
        self.W(self.cue(1))
        c1 = card_rows("务实认证取舍", [
            ("放弃需修改上游的直连 OAuth 补丁", ORANGE),
            ("改用原生 Login Flow v2，开箱适配标准版", GREEN),
        ], 5.9, YELLOW, 19)
        c2 = card_rows("服务端防越权开关", [
            ("MCP_DISABLED_TOOLS：精准禁写 / 禁删", RED),
            ("EXCLUDED_TAGS：按系统标签隐藏敏感文件", PURPLE),
        ], 5.9, RED, 19)
        bot = VGroup(c1, c2).arrange(RIGHT, buff=0.5).move_to([0, -1.3, 0])
        self.P(FadeIn(c1, shift=UP * 0.2), rt=0.8)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.2), rt=0.8)
        self.finish()

class D4c(Base):
    key = "D4c"
    def construct(self):
        self.add(self.header("cbcoutinho", "语义检索重排 × Astrolabe 内置问答", BLUE))
        c1 = card_rows("可选语义检索管线", [
            ("Qdrant 向量库 + Ollama 本地嵌入", BLUE),
            ("支持交叉编码器重排（Infinity / vLLM / Cohere）", TEAL),
            ("覆盖笔记、网盘、邮件、Deck 卡片与新闻", GREEN),
        ], 6.0, TEAL, 19).move_to([-3.3, 0.65, 0])
        c2 = card_rows("Astrolabe（Nextcloud 内置只读问答）", [
            ("无需 AppAPI 或额外容器，直接注册为助手后端", PURPLE),
            ("按用户自身权限检索，每条结论附原文引用链接", YELLOW),
            ("12 月 4 日连发 v0.242.0 – v0.242.2，高频维护", GREEN),
        ], 6.0, PURPLE, 19).move_to([3.3, 0.65, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.9)
        self.W(self.cue(2))
        bar = chip("外部代理读写 + 内部只读引用问答，一套 MCP 服务两边复用", color=BLUE, size=20).move_to([0, -1.9, 0])
        self.P(FadeIn(bar, shift=UP * 0.15), rt=0.8)
        self.finish()


# ───────────────────────────── #3 Tienson Qin / pi-logseq
class D3a(DevIntroScene):
    key = "D3a"; did = "tiensonqin"
    def right(self):
        lg = ImageMobject(A + "logseq-avatar.png").scale_to_fit_height(1.1)
        lg_fr = Group(lg, SurroundingRectangle(lg, buff=0, color=TEAL, stroke_width=2))
        t = VGroup(T("Logseq 创始人", 28, FG, weight=BOLD), T("Clojure / OCaml · 本地优先软件", 19, TEAL)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        top = Group(lg_fr, t).arrange(RIGHT, buff=0.25).move_to([3.65, 1.75, 0])
        rc = card_rows("关于榜单代表仓的如实说明", [
            ("pi-logseq 当前快照仅 4 星、15 Forks", YELLOW),
            ("上榜体现社区对作者整体近期动态的关注", BLUE),
            ("该实验仓展示其对「知识图谱 × 智能体」的思考", GREEN),
        ], 6.0, TEAL, 19).move_to([3.65, -0.55, 0])
        self.P(FadeIn(top, shift=DOWN * 0.2), FadeIn(rc, shift=UP * 0.2), rt=0.9)

class D3b(Base):
    key = "D3b"
    def construct(self):
        self.add(self.header("tiensonqin", "ClojureScript 单包 × Logseq 图库同步", TEAL))
        n1 = node("pi 编码智能体", 2.8, 1.15, BLUE, 20, "对话 · 工具 · 任务")
        n2 = node("index.js 单扩展包", 3.6, 1.15, TEAL, 20, "ClojureScript 构建期编译\n运行时零子进程开销")
        n3 = node("Logseq DB Graph", 3.4, 1.15, GREEN, 20, "sqlite.db 本地知识图谱")
        row = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.65).move_to([0, 1.3, 0])
        a1 = arrow(n1.get_right(), n2.get_left(), TEAL)
        a2 = arrow(n2.get_right(), n3.get_left(), GREEN)
        self.P(FadeIn(n1), Create(a1), FadeIn(n2), Create(a2), FadeIn(n3), rt=1.1)
        self.W(self.cue(1))
        m1 = node("独立会话页 + 当日日记回链", 3.9, 1.1, BLUE, 19, "每次对话落盘为可检索图谱节点")
        m2 = node("原生 #Task 任务块", 3.9, 1.1, YELLOW, 19, "沿用 Todo / Doing / Done 状态")
        m3 = node("低成本启发式记忆", 3.9, 1.1, GREEN, 19, "默认零模型开销自动捕获")
        bot = VGroup(m1, m2, m3).arrange(RIGHT, buff=0.35).move_to([0, -1.05, 0])
        self.P(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in bot], lag_ratio=0.16), rt=1.0)
        self.finish()

class D3c(Base):
    key = "D3c"
    def construct(self):
        self.add(self.header("tiensonqin", "低成本长期记忆与数据所有权", TEAL))
        steps = VGroup(
            node("1. 启发式规则捕获", 3.7, 1.3, GREEN, 20, "默认完全无模型成本\n按相似度 0.9 自动去重"),
            node("2. 可选廉价校验模型", 3.7, 1.3, YELLOW, 20, "置信度不足时才触发\n严控每轮 2 次 / 每小时 30 次"),
            node("3. 瞬态 context 钩子注入", 3.7, 1.3, BLUE, 20, "每轮推理动态喂给模型\n不撑爆原始会话历史"),
        ).arrange(RIGHT, buff=0.5).move_to([0, 0.95, 0])
        a1 = arrow(steps[0].get_right(), steps[1].get_left(), YELLOW)
        a2 = arrow(steps[1].get_right(), steps[2].get_left(), BLUE)
        self.P(FadeIn(steps[0]), Create(a1), FadeIn(steps[1]), Create(a2), FadeIn(steps[2]), rt=1.2)
        self.W(self.cue(1))
        foot = card_rows("本地优先主张的延续", [
            ("会话、任务与长期记忆全部留在用户自控的本地 SQLite 图库", TEAL),
            ("不锁死在单一云端聊天框，延续 Logseq 的数据所有权与可组合性", GREEN),
        ], 11.4, TEAL, 20).move_to([0, -1.45, 0])
        self.P(FadeIn(foot, shift=UP * 0.2), rt=0.9)
        self.finish()


# ───────────────────────────── #2 t8y2 / dbx
class D2a(DevIntroScene):
    key = "D2a"; did = "t8y2"
    def right(self):
        g, cap = picture(A + "dbx-hero.png", width=6.1, height=4.3, credit="图：t8y2/dbx 官方界面（25MB 原生客户端）", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class D2b(Base):
    key = "D2b"
    def construct(self):
        self.add(self.header("t8y2", "25 MB 装下 100+ 数据库与中间件", ORANGE))
        c1 = card_rows("反臃肿单二进制架构（Rust）", [
            ("零 Java JRE · 零 Python 环境 · 零 Chromium", ORANGE),
            ("同一内核覆盖 Desktop / Docker / Web / CLI", BLUE),
            ("支持 Go / TypeScript SDK 签名沙盒插件", PURPLE),
        ], 6.0, ORANGE, 19).move_to([-3.3, 0.7, 0])
        c2 = card_rows("不止是数据库客户端", [
            ("关系型 / 国产 / 分析型 / 向量库 100+ 驱动", GREEN),
            ("一等公民控制台：Kafka · RocketMQ · RabbitMQ", YELLOW),
            ("配置注册中心：Nacos · Consul · ZooKeeper · etcd", TEAL),
            ("内置带安全预检的 AI SQL 助手（支持本地模型）", BLUE),
        ], 6.0, BLUE, 19).move_to([3.3, 0.7, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.2), rt=0.9)
        self.W(self.cue(2))
        bar = chip("作品脉络：motty（3.2k★ Go 终端）→ unihub → dbx（3.2万★ Rust）", color=YELLOW, size=20).move_to([0, -1.9, 0])
        self.P(FadeIn(bar, shift=UP * 0.15), rt=0.8)
        self.finish()

class D2c(Base):
    key = "D2c"
    def construct(self):
        self.add(self.header("t8y2", "原生预编译 MCP 与高速迭代", ORANGE))
        g1, c1 = picture(A + "dbx-dark.png", width=5.9, height=2.45, credit="暗色查询与数据网格", csize=14)
        g2, c2 = picture(A + "dbx-er.png", width=5.9, height=2.45, credit="可视化 ER 关系图", csize=14)
        g1.move_to([-3.45, 1.6, 0]); c1.next_to(g1, DOWN, buff=0.06)
        g2.move_to([-3.45, -1.35, 0]); c2.next_to(g2, DOWN, buff=0.06)
        r1 = card_rows("packages-v0.4.148（12 月 2 日）", [
            ("预编译原生 MCP Server 与 CLI 二进制", YELLOW),
            ("无需 Node.js，AI 编码助手直接复用已有连接", GREEN),
        ], 5.9, YELLOW, 19).move_to([3.45, 1.45, 0])
        r2 = card_rows("惊人的迭代速度（PR #16,192+）", [
            ("创建不到 8 个月积累 32,408 Stars", ORANGE),
            ("12 月 3 日推送 v0.6.78-beta 持续修复细节", BLUE),
        ], 5.9, ORANGE, 19).move_to([3.45, -1.25, 0])
        self.P(FadeIn(g1), FadeIn(c1), FadeIn(g2), FadeIn(c2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(r1, shift=LEFT * 0.2), rt=0.8)
        self.W(self.cue(2))
        self.P(FadeIn(r2, shift=UP * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── #1 SaladDay / cc-switch-cli
class D1a(DevIntroScene):
    key = "D1a"; did = "saladday"
    def right(self):
        g, cap = picture(A + "ccs-hero.png", width=6.1, height=4.3, credit="图：SaladDay/cc-switch-cli 官方总览", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class D1b(Base):
    key = "D1b"
    def construct(self):
        self.add(self.header("saladday", "一处总控七款 AI 终端工具（Rust）", GREEN))
        hub = node("cc-switch-cli（Rust TUI / CLI）", 5.8, 1.1, YELLOW, 22, "供应商 · 代理 · MCP 同步 · 提示词 · 用量账单").move_to([0, 1.75, 0])
        clis = VGroup(*[chip(x, color=BLUE, size=18) for x in ["Claude Code", "Codex", "Gemini", "OpenCode", "Hermes", "OpenClaw", "Pi"]]).arrange(RIGHT, buff=0.14).move_to([0, 0.25, 0])
        fit(clis, 13.0)
        self.P(FadeIn(hub, shift=DOWN * 0.2), rt=0.8)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in clis], lag_ratio=0.08), rt=0.9)
        self.W(self.cue(2))
        c1 = card_rows("分窗口隔离启动（cc-switch start）", [
            ("不强制全局切换，不同终端同时跑不同供应商", GREEN),
            ("启动参数与已保存配置分离，不污染全局环境", BLUE),
        ], 6.0, GREEN, 19)
        c2 = card_rows("Codex 跨商共享会话（--shared-sessions）", [
            ("每供应商保留独立私密目录与登录态", PURPLE),
            ("共享同一份 SQLite 会话历史与线程写入锁", YELLOW),
        ], 6.0, PURPLE, 19)
        bot = VGroup(c1, c2).arrange(RIGHT, buff=0.5).move_to([0, -1.5, 0])
        self.P(FadeIn(c1, shift=UP * 0.2), FadeIn(c2, shift=UP * 0.2), rt=0.9)
        self.finish()

class D1c(Base):
    key = "D1c"
    def construct(self):
        self.add(self.header("saladday", "上游兼容、WebDAV 同步与静态 musl", GREEN))
        g1, c1 = picture(A + "ccs-home.png", width=5.9, height=2.45, credit="TUI 主界面总览", csize=14)
        g2, c2 = picture(A + "ccs-switch.png", width=5.9, height=2.45, credit="一键切换供应商与模型", csize=14)
        g1.move_to([-3.45, 1.6, 0]); c1.next_to(g1, DOWN, buff=0.06)
        g2.move_to([-3.45, -1.35, 0]); c2.next_to(g2, DOWN, buff=0.06)
        r1 = card_rows("v5.11.4 工程打磨", [
            ("WebDAV 跨设备同步，兼容桌面端 schema 26", BLUE),
            ("新增 ChatGPT / Codex OAuth 托管账号选择", GREEN),
            ("内置流式连通性体检与本地 Token 账单统计", YELLOW),
        ], 5.9, BLUE, 19).move_to([3.45, 1.2, 0])
        r2 = card_rows("服务器与容器友好", [
            ("Linux 默认静态 musl 二进制，零依赖开箱即跑", ORANGE),
            ("作者脉络：pi-from-scratch (1.3k★) · clash-for-lab", TEAL),
        ], 5.9, GREEN, 19).move_to([3.45, -1.35, 0])
        self.P(FadeIn(g1), FadeIn(c1), FadeIn(g2), FadeIn(c2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(r1, shift=LEFT * 0.2), rt=0.8)
        self.W(self.cue(2))
        self.P(FadeIn(r2, shift=UP * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── 结尾回顾
class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        title = T("2026 第 49 周 · GitHub 开发者周热榜 Top 5", 38, FG, weight=BOLD).to_edge(UP, buff=0.45)
        self.P(FadeIn(title, shift=DOWN * 0.2), rt=0.7)
        order = ["saladday", "t8y2", "tiensonqin", "cbcoutinho", "mervin"]
        rows = Group()
        for p in order:
            d = DATA[p]
            hl = d["rank"] == 1
            rk = T(f"#{d['rank']}", 30, YELLOW if hl else FG, weight=BOLD)
            av = avatar(p, 0.54)
            dn = fit(T(d["display_name"], 21, FG, weight=BOLD), 2.35)
            rp = fit(M(f"{d['owner']}/{d['repo']}", 18, BLUE if not hl else YELLOW), 3.9)
            st_ic = gh_star(0.11, YELLOW if hl else MUTED)
            st_num = M(f"{d['total']:,}", 18, YELLOW if hl else MUTED)
            st = VGroup(st_ic, st_num).arrange(RIGHT, buff=0.1)
            short_txt = d["short"].split("·", 1)[-1].strip() if "·" in d["short"] else d["short"]
            sh = fit(T(short_txt, 18, MUTED), 2.5)
            r = Group(rk, av, dn, rp, st, sh)
            rk.move_to([-6.35, 0, 0]); av.move_to([-5.6, 0, 0]); dn.align_to([-5.05, 0, 0], LEFT)
            rp.align_to([-2.4, 0, 0], LEFT); st.align_to([1.95, 0, 0], LEFT); sh.align_to([6.5, 0, 0], RIGHT)
            rows.add(r)
        rows.arrange(DOWN, buff=0.38).move_to([0, 0.25, 0])
        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.16), rt=1.3)
        self.W(self.cue(2))
        foot = chip("少一点浮夸概念  ×  把真实工作流里的摩擦一点点磨平", color=YELLOW, size=22).move_to([0, -2.35, 0])
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.8)
        self.finish()
