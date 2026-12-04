"""GitHub 周热榜项目 Top 5（2026 第 49 周）—— Manim CE 场景。
时间轴由 timing_repos.json（MiniMax 语音对齐时间戳）驱动。"""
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
TM = json.load(open("timing_repos.json", encoding="utf-8"))
DATA = json.load(open("data.json", encoding="utf-8"))
A = "assets/proc/"
FONT = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
MONO = "Consolas" if os.name == "nt" else "Noto Sans Mono CJK SC"
BG, PANEL, BORDER = "#0D1117", "#161B22", "#30363D"
FG, MUTED = "#E6EDF3", "#8B949E"
BLUE, GREEN, YELLOW, PURPLE, ORANGE, RED, TEAL = "#2F81F7", "#3FB950", "#E3B341", "#A371F7", "#F0883E", "#F85149", "#39C5CF"
LANG_COLOR = {"JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Python": "#3572A5", "Go": "#00ADD8", "Rust": "#DEA584"}
REPO = {k: f"{v['owner']}/{v['repo']}" for k, v in DATA.items() if not k.startswith("_")}
OWNER_AV = {k: v["owner"] for k, v in DATA.items() if not k.startswith("_")}

def T(s, size=28, color=FG, font=FONT, **kw): return Text(s, font=font, font_size=size, color=color, **kw)
def M(s, size=24, color=FG, **kw): return Text(s, font=MONO, font_size=size, color=color, **kw)
def fit(m, w):
    if m.width > w: m.scale_to_fit_width(w)
    return m
def box(w, h, color=BORDER, fill=PANEL, r=0.16, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)
def node(label, w=2.1, h=0.78, color=BLUE, size=22, sub=None, subsize=15):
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
def avatar(pid, h=0.5):
    im = ImageMobject(A + f"avatar_{OWNER_AV[pid]}.png").scale_to_fit_height(h)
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
    def header(self, pid, section, color=BLUE):
        d = DATA[pid]
        av = avatar(pid, 0.48)
        rk = T(f"#{d['rank']}", 32, YELLOW, weight=BOLD)
        nm = fit(M(REPO[pid], 23, FG), 6.2)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 18, MUTED)).arrange(RIGHT, buff=0.1)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.2).to_corner(UL, buff=0.3)
        line = Line(LEFT * 7.1 + UP * 3.25, RIGHT * 7.1 + UP * 3.25, color=BORDER, stroke_width=1.5)
        return Group(g, line)
    def counter(self, label, value, color, w=2.9):
        b = box(w, 1.2)
        lab = T(label, 19, MUTED).move_to(b.get_top() + DOWN * 0.28)
        vt = ValueTracker(0)
        num = always_redraw(lambda: fit(M(f"{int(vt.get_value()):,}", 36, color, weight=BOLD), w - 0.75)
                            .move_to(b.get_center() + DOWN * 0.18 + RIGHT * 0.2))
        st = always_redraw(lambda: gh_star(0.14, color).next_to(num, LEFT, buff=0.12))
        return VGroup(b, lab, num, st), vt.animate(rate_func=rate_functions.ease_out_cubic).set_value(value)


class IntroScene(Base):
    pid = ""
    def construct(self):
        d = DATA[self.pid]
        rank = T(f"#{d['rank']}", 100, YELLOW, weight=BOLD).to_corner(UL, buff=0.45)
        rank_lab = T("周热榜项目", 23, MUTED).next_to(rank, RIGHT, buff=0.22).align_to(rank, DOWN).shift(UP * 0.16)
        av = avatar(self.pid, 0.46)
        owner = M(d["owner"] + " /", 26, MUTED)
        og = Group(av, owner).arrange(RIGHT, buff=0.14).next_to(rank, DOWN, buff=0.22).align_to(rank, LEFT)
        repo = fit(M(d["repo"], 42, FG, weight=BOLD), 6.0).next_to(og, DOWN, buff=0.1).align_to(rank, LEFT)
        chips = VGroup(
            chip(d["language"], dot=LANG_COLOR.get(d["language"], MUTED), size=20),
            chip(d["license"], size=20),
            chip(d["latest"], color=BLUE, size=20),
        ).arrange(RIGHT, buff=0.14)
        fit(chips, 5.9)
        chips.next_to(repo, DOWN, buff=0.28).align_to(rank, LEFT)
        c1, a1 = self.counter("本周新增 Stars", d["week"], YELLOW, w=2.9)
        c2, a2 = self.counter("总 Stars", d["total"], FG, w=2.9)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=0.18).next_to(chips, DOWN, buff=0.35).align_to(rank, LEFT)
        what = fit(T(d["what"], 26, FG), 6.0).next_to(cards, DOWN, buff=0.38).align_to(rank, LEFT).shift(RIGHT * 0.18)
        bar = Line(what.get_corner(UL) + LEFT * 0.14, what.get_corner(DL) + LEFT * 0.14, color=BLUE, stroke_width=4)
        allg = Group(rank, rank_lab, og, repo, chips, cards, what, bar)
        dy = 0.25 - (allg.get_top()[1] + allg.get_bottom()[1]) / 2
        allg.shift(UP * dy)
        self.P(FadeIn(rank, shift=RIGHT * 0.3), FadeIn(rank_lab), FadeIn(og), FadeIn(repo, shift=UP * 0.2), rt=0.8)
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in chips], lag_ratio=0.18), rt=0.6)
        self.W(self.cue(1) - 0.3)
        self.P(FadeIn(c1), FadeIn(c2), rt=0.3)
        self.P(a1, a2, rt=1.5)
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
        title = VGroup(T("GitHub 周热榜项目", 58, FG, weight=BOLD), T("Top 5", 58, YELLOW, weight=BOLD)).arrange(RIGHT, buff=0.28)
        fit(title, 13.0).next_to(star, DOWN, buff=0.26)
        date = chip("2026 · 第 49 周 · 12 月 4 日", color=YELLOW, size=24).next_to(title, DOWN, buff=0.26)
        self.P(GrowFromCenter(star), FadeIn(title, shift=UP * 0.3), rt=0.9)
        self.P(Rotate(star, angle=TAU / 5), FadeIn(date, shift=UP * 0.15), rt=0.6)
        order = ["ocr", "nod", "mw", "st", "pn"]
        short = {"ocr": "open-code-review", "nod": "n8n-io/nod", "mw": "web-guidance", "st": "stitch-skills", "pn": "plannotator"}
        avs = Group(*[Group(avatar(p, 0.8), M(short[p], 16, MUTED)).arrange(DOWN, buff=0.08) for p in order]).arrange(RIGHT, buff=0.4)
        avs.next_to(date, DOWN, buff=0.38)
        self.P(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in avs], lag_ratio=0.16), rt=1.2)
        self.W(self.cue(1))
        tags = VGroup(
            chip("混合代码审查", color=RED, size=20), chip("自带沙盒代理", color=ORANGE, size=20),
            chip("评测网页指南", color=BLUE, size=20), chip("开放设计技能", color=PURPLE, size=20),
            chip("本地评审台", color=GREEN, size=20),
        ).arrange(RIGHT, buff=0.15).next_to(avs, DOWN, buff=0.34)
        fit(tags, 13.2)
        self.P(LaggedStart(*[FadeIn(c, scale=0.85) for c in tags], lag_ratio=0.14), rt=1.4)
        self.finish()


# ───────────────────────────── #5 alibaba/open-code-review
class P5a(IntroScene):
    key = "P5a"; pid = "ocr"
    def right(self):
        g, cap = picture(A + "ocr-home.png", width=6.1, height=4.3, credit="图：open-codereview.ai 官网", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class P5b(Base):
    key = "P5b"
    def construct(self):
        self.add(self.header("ocr", "确定性工程 × 隔离模型代理", RED))
        left = card_rows("确定性流水线（Go）", [
            ("筛选改动文件与敏感路径", BLUE),
            ("关联文件打包分组，防大改动漏看", BLUE),
            ("按路径特征精准匹配审查规则", BLUE),
            ("行级评论坐标校准与反省复核", BLUE),
        ], 6.0, BLUE, 19)
        right = card_rows("模型代理（隔离并行）", [
            ("为代码审查专门调优的提示词", ORANGE),
            ("从生产调用日志收束的最小工具集", ORANGE),
            ("子代理按组并行，专注问题判断", ORANGE),
        ], 6.0, ORANGE, 19)
        left.move_to([-3.3, 0.7, 0]); right.move_to([3.3, 0.7, 0])
        self.P(FadeIn(left, shift=RIGHT * 0.25), rt=0.9)
        self.W(self.cue(1))
        ar = arrow(left.get_right(), right.get_left(), YELLOW, sw=4)
        self.P(Create(ar), FadeIn(right, shift=LEFT * 0.25), rt=0.9)
        self.W(self.cue(2))
        m1 = node("模式 A：独立完整审查", 5.8, 0.9, GREEN, 21, "流水线 + 自带隔离审查代理")
        m2 = node("模式 B：委托当前编码智能体", 5.8, 0.9, PURPLE, 21, "仅做选文件与规则匹配，交由手头代理")
        bot = VGroup(m1, m2).arrange(RIGHT, buff=0.6).move_to([0, -1.85, 0])
        self.P(FadeIn(bot, shift=UP * 0.2), rt=0.8)
        self.finish()

class P5c(Base):
    key = "P5c"
    def construct(self):
        self.add(self.header("ocr", "自报评测与 12 月新版本", RED))
        g, cap = picture(A + "ocr-benchmark.png", width=6.4, height=4.6, credit="图：官方 200 PR 自报对比（非独立评测）", csize=14)
        g.move_to([-3.3, 0.3, 0]); cap.next_to(g, DOWN, buff=0.08)
        c1 = card_rows("官方 200 PR 自报数据", [
            ("同模型下精确率与 F1 更高", GREEN),
            ("Token 消耗约为通用代理 1/9", YELLOW),
            ("召回率主动偏低 → 减少误报噪声", ORANGE),
        ], 5.8, GREEN, 19).move_to([3.5, 1.45, 0])
        c2 = card_rows("v1.14.6 – v1.14.9（12 月初）", [
            ("新增 Google Antigravity 插件集成", BLUE),
            ("JSON 服务商目录输出 & 局部克隆按需拉取", BLUE),
            ("无工具重试强制应用上下文上限", BLUE),
        ], 5.8, BLUE, 19).move_to([3.5, -1.25, 0])
        self.P(FadeIn(g), FadeIn(cap), FadeIn(c1, shift=LEFT * 0.2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=UP * 0.2), rt=0.9)
        self.finish()


# ───────────────────────────── #4 n8n-io/nod
class P4a(IntroScene):
    key = "P4a"; pid = "nod"
    def right(self):
        g, cap = picture(A + "nod-hero.png", width=6.1, height=4.3, credit="图：nod.n8n.io（Research Preview）", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class P4b(Base):
    key = "P4b"
    def construct(self):
        self.add(self.header("nod", "单机服务 + 双沙盒容器架构", ORANGE))
        host = card_rows("本地控制进程（Node.js 24）", [
            ("Pi 运行时 · 定时任务 · PostgreSQL", BLUE),
            ("服务端策略校验（不写进提示词）", RED),
            ("本地 Vault 凭证库（私下代填密码）", YELLOW),
            ("仅从本人消息学习，可查可改可遗忘", GREEN),
        ], 6.0, ORANGE, 19).move_to([-3.35, 0.45, 0])
        d1 = node("Docker 1：Linux 沙盒工作区", 5.6, 1.15, BLUE, 21, "隔离执行文件与脚本，不含模型密钥")
        d2 = node("Docker 2：常驻 Chromium 浏览器", 5.6, 1.15, TEAL, 21, "保留真实网站登录态，会话上下文隔离")
        d3 = node("不可信数据边界", 5.6, 1.05, RED, 20, "网页与应用返回一律标为数据而非指令")
        rcol = VGroup(d1, d2, d3).arrange(DOWN, buff=0.32).move_to([3.5, 0.45, 0])
        a1 = arrow(host.get_right(), d1.get_left(), BLUE)
        a2 = arrow(host.get_right(), d2.get_left(), TEAL)
        self.P(FadeIn(host, shift=RIGHT * 0.2), rt=0.9)
        self.W(self.cue(1))
        self.P(Create(a1), FadeIn(d1), Create(a2), FadeIn(d2), rt=0.9)
        self.W(self.cue(2))
        self.P(FadeIn(d3, shift=UP * 0.2), rt=0.8)
        self.finish()

class P4c(Base):
    key = "P4c"
    def construct(self):
        self.add(self.header("nod", "日常用例、v0.10.8 与安全边界", ORANGE))
        g1, c1 = picture(A + "nod-call-brief.png", width=5.9, height=2.45, credit="晨间会议简报", csize=14)
        g2, c2 = picture(A + "nod-approval.png", width=5.9, height=2.45, credit="高风险动作人工审批", csize=14)
        g1.move_to([-3.45, 1.6, 0]); c1.next_to(g1, DOWN, buff=0.06)
        g2.move_to([-3.45, -1.35, 0]); c2.next_to(g2, DOWN, buff=0.06)
        r1 = card_rows("nod-v0.10.5 – v0.10.8（本周）", [
            ("任务状态看板：执行 / 待确认 / 失败 / 完成", GREEN),
            ("点击任务直达对话结果页", BLUE),
            ("修复 WhatsApp 重连 & 扩展 Windows 兼容", TEAL),
        ], 5.9, BLUE, 19).move_to([3.45, 1.45, 0])
        r2 = card_rows("官方自报边界（非独立评测）", [
            ("模拟环境自报高完成率（226 项任务）", YELLOW),
            ("小模型测试仍放行过 8 次不安全操作", RED),
            ("默认托管连接与用量上报可在设置关闭", MUTED),
        ], 5.9, RED, 19).move_to([3.45, -1.25, 0])
        self.P(FadeIn(g1), FadeIn(c1), FadeIn(g2), FadeIn(c2), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(r1, shift=LEFT * 0.2), rt=0.9)
        self.W(self.cue(2))
        self.P(FadeIn(r2, shift=UP * 0.2), rt=0.9)
        self.finish()


# ───────────────────────────── #3 GoogleChrome/modern-web-guidance-src
class P3a(IntroScene):
    key = "P3a"; pid = "mw"
    def right(self):
        g, cap = picture(A + "mwg-docs.png", width=6.1, height=4.3, credit="图：Modern Web Guidance 文档", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class P3b(Base):
    key = "P3b"
    def construct(self):
        self.add(self.header("mw", "离线混合检索 × 精炼卡片设计", BLUE))
        n1 = node("编码智能体查询", 2.7, 1.1, BLUE, 21, "不走外部联网接口")
        n2 = node("本地混合检索", 3.1, 1.1, TEAL, 21, "离线嵌入 + BM25 词频")
        n3 = node("按编号拉取短卡片", 3.1, 1.1, GREEN, 21, "写法 · 常见坑 · 降级退路")
        row = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.7).move_to([0, 1.4, 0])
        a1 = arrow(n1.get_right(), n2.get_left(), BLUE)
        a2 = arrow(n2.get_right(), n3.get_left(), GREEN)
        self.P(FadeIn(n1), Create(a1), FadeIn(n2), Create(a2), FadeIn(n3), rt=1.1)
        self.W(self.cue(1))
        cats = VGroup(
            node("现代布局与体验", 2.35, 1.0, BLUE, 19, "CSS / 交互细节"),
            node("性能调优", 2.35, 1.0, GREEN, 19, "加载与渲染"),
            node("原生表单组件", 2.35, 1.0, YELLOW, 19, "少造轮子"),
            node("无障碍规范", 2.35, 1.0, PURPLE, 19, "语义与焦点"),
            node("浏览器本地模型", 2.35, 1.0, ORANGE, 19, "Built-in AI API"),
        ).arrange(RIGHT, buff=0.22).move_to([0, -0.75, 0])
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cats], lag_ratio=0.12), rt=1.0)
        self.W(self.cue(2))
        note = chip("篇幅刻意压短，拒绝大段文档塞爆上下文窗口", color=YELLOW, size=21).move_to([0, -2.15, 0])
        self.P(FadeIn(note, shift=UP * 0.15), rt=0.7)
        self.finish()

class P3c(Base):
    key = "P3c"
    def construct(self):
        self.add(self.header("mw", "闭环评测驱动剪枝", BLUE))
        g, cap = picture(A + "mwg-eval.png", width=6.4, height=4.5, credit="图：官方闭环评测看板", csize=14)
        g.move_to([-3.3, 0.3, 0]); cap.next_to(g, DOWN, buff=0.08)
        steps = VGroup(
            node("1. 真实网页任务对照跑", 5.6, 0.95, BLUE, 20, "挂载指南 vs 不挂指南"),
            node("2. 官方评测通过率拉升", 5.6, 0.95, GREEN, 20, "最佳实践 50%+ → 90%+，无障碍同步提升"),
            node("3. 模型已会条目直接裁掉", 5.6, 0.95, YELLOW, 20, "只保留真正拉开差距的高价值条目"),
        ).arrange(DOWN, buff=0.38).move_to([3.55, 0.35, 0])
        ar1 = arrow(steps[0].get_bottom(), steps[1].get_top(), GREEN)
        ar2 = arrow(steps[1].get_bottom(), steps[2].get_top(), YELLOW)
        self.P(FadeIn(g), FadeIn(cap), FadeIn(steps[0]), rt=0.9)
        self.W(self.cue(1))
        self.P(Create(ar1), FadeIn(steps[1]), rt=0.8)
        self.W(self.cue(2))
        self.P(Create(ar2), FadeIn(steps[2]), rt=0.8)
        self.finish()


# ───────────────────────────── #2 google-labs-code/stitch-skills
class P2a(IntroScene):
    key = "P2a"; pid = "st"
    def right(self):
        g, cap = picture(A + "stitch-og.png", width=6.1, height=4.3, credit="图：Google Stitch（本仓非官方支持产品）", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class P2b(Base):
    key = "P2b"
    def construct(self):
        self.add(self.header("st", "三组模块化技能插件架构", PURPLE))
        g1 = card_rows("stitch-design", [("生成与修改界面稿", PURPLE), ("管理设计系统规范", PURPLE), ("从代码反抽设计稿", PURPLE)], 3.9, PURPLE, 18)
        g2 = card_rows("stitch-build", [("编译 React / RN 组件", BLUE), ("核对设计令牌一致", BLUE), ("生成页面演示视频", BLUE)], 3.9, BLUE, 18)
        g3 = card_rows("stitch-utilities", [("自动补全设计提示词", TEAL), ("生成 DESIGN / SITE.md", TEAL), ("一句话铺多页站点", TEAL)], 3.9, TEAL, 18)
        top = VGroup(g1, g2, g3).arrange(RIGHT, buff=0.32).move_to([0, 1.0, 0])
        bot = node("Stitch 服务 × 校验上传脚本 × 规范知识库", 10.6, 0.95, YELLOW, 21, "技能间存在显式依赖，选装需配套装齐").move_to([0, -1.7, 0])
        self.P(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in top], lag_ratio=0.18), rt=1.1)
        self.W(self.cue(1))
        ars = VGroup(*[arrow(c.get_bottom(), bot.get_top() + LEFT * dx, YELLOW) for c, dx in zip(top, [3.6, 0, -3.6])])
        self.P(Create(ars), FadeIn(bot, shift=UP * 0.2), rt=0.9)
        self.finish()

class P2c(Base):
    key = "P2c"
    def construct(self):
        self.add(self.header("st", "设计稿与前端代码双向流转", PURPLE))
        n1 = node("文字 / 参考图", 2.8, 1.05, PURPLE, 21, "需求描述与灵感")
        n2 = node("Google Stitch", 3.0, 1.05, YELLOW, 22, "设计稿与设计系统")
        n3 = node("React / RN 代码", 3.0, 1.05, BLUE, 21, "组件 + 令牌校验")
        row = VGroup(n1, n2, n3).arrange(RIGHT, buff=1.1).move_to([0, 1.25, 0])
        a1 = arrow(n1.get_right(), n2.get_left(), PURPLE)
        a2 = arrow(n2.get_right() + UP * 0.16, n3.get_left() + UP * 0.16, BLUE)
        a3 = arrow(n3.get_left() + DOWN * 0.16, n2.get_right() + DOWN * 0.16, GREEN)
        lb = T("代码反抽设计稿回传", 15, GREEN).next_to(a3, DOWN, buff=0.38)
        self.P(FadeIn(n1), Create(a1), FadeIn(n2), Create(a2), FadeIn(n3), rt=1.0)
        self.P(Create(a3), FadeIn(lb), rt=0.7)
        self.W(self.cue(1))
        c1 = card_rows("交付增强", [
            ("自动检查样式与设计令牌是否漂移", BLUE),
            ("一键合成页面流程演示视频", GREEN),
        ], 5.9, GREEN, 19)
        c2 = card_rows("使用边界", [
            ("README 明确声明非 Google 官方产品", ORANGE),
            ("接口与凭证须以 Stitch 官方文档为准", MUTED),
        ], 5.9, ORANGE, 19)
        bot = VGroup(c1, c2).arrange(RIGHT, buff=0.5).move_to([0, -1.3, 0])
        self.P(FadeIn(c1, shift=UP * 0.2), rt=0.8)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── #1 backnotprop/plannotator
class P1a(IntroScene):
    key = "P1a"; pid = "pn"
    def right(self):
        g, cap = picture(A + "plan-home.png", width=6.1, height=4.3, credit="图：plannotator.ai 官网", csize=14)
        g.move_to([3.65, 0.35, 0]); cap.next_to(g, DOWN, buff=0.08)
        self.P(FadeIn(g), FadeIn(cap), rt=0.8)

class P1b(Base):
    key = "P1b"
    def construct(self):
        self.add(self.header("pn", "收件箱 × 多形态批注闭环", GREEN))
        g1, c1 = picture(A + "plan-inbox.png", width=5.9, height=2.45, credit="统一收件箱汇总多智能体请求", csize=14)
        g2, c2 = picture(A + "plan-annotate.png", width=5.9, height=2.45, credit="本地预览页代理画点批注（保留热更新）", csize=14)
        g1.move_to([-3.45, 1.6, 0]); c1.next_to(g1, DOWN, buff=0.06)
        g2.move_to([-3.45, -1.35, 0]); c2.next_to(g2, DOWN, buff=0.06)
        rc = card_rows("人机协同评审流", [
            ("多智能体提问与文件收进同一窗口", BLUE),
            ("回复自动原路路由回对应运行实例", GREEN),
            ("计划靠钩子弹出，改动支持章节化审阅", YELLOW),
            ("本地网页画点 + 终端批注统一累积", PURPLE),
        ], 6.0, GREEN, 19).move_to([3.45, 0.2, 0])
        self.P(FadeIn(g1), FadeIn(c1), FadeIn(rc, shift=LEFT * 0.2), rt=1.0)
        self.W(self.cue(2))
        self.P(FadeIn(g2), FadeIn(c2), rt=0.8)
        self.finish()

class P1c(Base):
    key = "P1c"
    def construct(self):
        self.add(self.header("pn", "v0.29.18 新进展：批量队列与画布", GREEN))
        g, cap = picture(A + "plan-review.png", width=6.2, height=4.4, credit="图：plannotator 代码与 PR 审阅界面", csize=14)
        g.move_to([-3.35, 0.3, 0]); cap.next_to(g, DOWN, buff=0.08)
        c1 = card_rows("12 月初 v0.29.16 – v0.29.18", [
            ("新增 PR 待办队列（Docket）支持筛选", YELLOW),
            ("批量审批、合并或关闭多个合并请求", GREEN),
            ("线程架构图升级为可拖拽缩放画布", BLUE),
            ("跨设备打开链接 · 独立标签页 · Windows 补齐", PURPLE),
        ], 5.9, YELLOW, 19).move_to([3.5, 0.75, 0])
        tag = chip("批量产出交给智能体，最终拍板权收回人手里", color=GREEN, size=20).move_to([3.5, -1.75, 0])
        fit(tag, 5.9)
        self.P(FadeIn(g), FadeIn(cap), FadeIn(c1, shift=LEFT * 0.2), rt=1.0)
        self.W(self.cue(2))
        self.P(FadeIn(tag, shift=UP * 0.2), rt=0.8)
        self.finish()


# ───────────────────────────── 结尾回顾
class S6_Outro(Base):
    key = "S6_Outro"
    def construct(self):
        title = T("2026 第 49 周 · GitHub 项目周热榜 Top 5", 40, FG, weight=BOLD).to_edge(UP, buff=0.45)
        self.P(FadeIn(title, shift=DOWN * 0.2), rt=0.7)
        order = ["pn", "st", "mw", "nod", "ocr"]
        max_w = max(DATA[p]["week"] for p in order)
        rows = Group()
        for p in order:
            d = DATA[p]
            hl = d["rank"] == 1
            rk = T(f"#{d['rank']}", 30, YELLOW if hl else FG, weight=BOLD)
            av = avatar(p, 0.52)
            nm = fit(M(f"{d['owner']}/{d['repo']}", 20, FG), 4.4)
            bar_w = max(0.55, 2.0 * d["week"] / max_w)
            bar = RoundedRectangle(width=bar_w, height=0.26, corner_radius=0.09,
                                   fill_color=YELLOW if hl else BLUE, fill_opacity=0.85, stroke_width=0)
            st = M(f"+{d['week']:,}/wk", 19, YELLOW if hl else BLUE)
            sh = fit(T(d["short"], 18, MUTED), 2.5)
            r = Group(rk, av, nm, bar, st, sh)
            rk.move_to([-6.3, 0, 0]); av.move_to([-5.55, 0, 0]); nm.align_to([-5.0, 0, 0], LEFT)
            bar.align_to([0.0, 0, 0], LEFT); st.next_to(bar, RIGHT, buff=0.14); sh.align_to([6.5, 0, 0], RIGHT)
            rows.add(r)
        rows.arrange(DOWN, buff=0.38).move_to([0, 0.25, 0])
        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.16), rt=1.3)
        self.W(self.cue(2))
        foot = chip("扩展智能体动手半径  ×  守住确定性边界与人的拍板权", color=YELLOW, size=22).move_to([0, -2.35, 0])
        self.P(FadeIn(foot, shift=UP * 0.15), rt=0.8)
        self.finish()
