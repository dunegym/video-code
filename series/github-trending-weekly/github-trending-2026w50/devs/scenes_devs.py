"""GitHub 周热榜开发者 Top 5（2026 第 50 周）—— Manim CE 场景。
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
LANG_COLOR = {
    "Dart": "#00B4AB",
    "Lean": "#A371F7",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Python": "#3572A5",
}
LOGIN = {k: v["login"] for k, v in DATA.items() if not k.startswith("_")}
REPO = {k: f"{v['owner']}/{v['repo']}" for k, v in DATA.items() if not k.startswith("_")}


def T(s, size=28, color=FG, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, **kw)


def M(s, size=24, color=FG, **kw):
    f = FONT if any(ord(c) > 0x2E80 for c in s) else MONO
    return Text(s, font=f, font_size=size, color=color, **kw)


def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def box(w, h, color=BORDER, fill=PANEL, r=0.16, sw=2, op=1):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw).set_fill(fill, op)


def node(label, w=2.2, h=0.82, color=BLUE, size=20, sub=None, subsize=14):
    b = box(w, h, color=color)
    t = T(label, size, FG, weight=BOLD)
    g = VGroup(t, T(sub, subsize, MUTED)).arrange(DOWN, buff=0.06) if sub else t
    fit(g, w - 0.22)
    if g.height > h - 0.14:
        g.scale_to_fit_height(h - 0.14)
    g.move_to(b)
    return VGroup(b, g)


def chip(text, color=MUTED, dot=None, size=18, font=FONT):
    t = Text(text, font=font, font_size=size, color=FG)
    inner = VGroup(Dot(radius=0.065, color=dot), t).arrange(RIGHT, buff=0.10) if dot else VGroup(t)
    b = RoundedRectangle(width=inner.width + 0.34, height=max(0.42, inner.height + 0.18), corner_radius=0.19,
                         stroke_color=color, stroke_width=1.5).set_fill(PANEL, 1)
    inner.move_to(b)
    return VGroup(b, inner)


def gh_star(r=0.13, color=YELLOW):
    return Star(5, outer_radius=r, inner_radius=r * 0.45, color=color, fill_opacity=1, stroke_width=0)


def avatar(did, h=0.5):
    im = ImageMobject(A + f"avatar_{LOGIN[did]}.png").scale_to_fit_height(h)
    return Group(im, SurroundingRectangle(im, buff=0, color=BORDER, stroke_width=1.5, corner_radius=0.06))


def picture(path, width=None, height=None, credit=None, csize=14):
    im = ImageMobject(path)
    if width:
        im.scale_to_fit_width(width)
    if height and im.height > height:
        im.scale_to_fit_height(height)
    fr = SurroundingRectangle(im, buff=0.02, color=BORDER, stroke_width=2)
    g = Group(im, fr)
    if credit:
        cap = T(credit, csize, MUTED).next_to(g, DOWN, buff=0.08)
        return Group(g, cap)
    return g


def arrow(a, b, col=MUTED, sw=3, buff=0.1):
    return Arrow(a, b, buff=buff, color=col, stroke_width=sw, max_tip_length_to_length_ratio=0.18)


def card_rows(title, rows, w, col=BLUE, size=19):
    t = fit(T(title, 22, col, weight=BOLD), w - 0.5)
    rs = VGroup(*[VGroup(Dot(radius=0.055, color=c or col), fit(T(r, size, FG), w - 0.80)).arrange(RIGHT, buff=0.14) for r, c in rows])
    rs.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    b = box(w, inner.height + 0.52, color=col, fill="#0F141B")
    inner.move_to(b).align_to(b.get_left() + RIGHT * 0.28, LEFT)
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
        self.W(end - 0.55)
        self.P(*[FadeOut(m) for m in self.mobjects], rt=0.45)
        self.W(end)
        pathlib.Path("build/scenes").mkdir(parents=True, exist_ok=True)
        json.dump(self.ov, open(f"build/scenes/ov_{self.key}.json", "w", encoding="utf-8"), indent=1)

    def header(self, did, section, color=BLUE):
        d = DATA[did]
        av = avatar(did, 0.48)
        rk = T(f"#{d['rank']}", 30, YELLOW, weight=BOLD)
        nm = fit(M(f"{d['display_name']} · {d['repo']}", 22, FG), 6.2)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 17, MUTED)).arrange(RIGHT, buff=0.10)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.18).to_corner(UL, buff=0.32)
        badge = chip(f"@{d['login']}", color=YELLOW if d["rank"] == 1 else BORDER, size=15).to_corner(UR, buff=0.34)
        line = Line(LEFT * 7.0 + UP * 3.12, RIGHT * 7.0 + UP * 3.12, color=BORDER, stroke_width=1.5)
        return Group(g, badge, line)

    def dev_intro_card(self, did, accent, tags, bullets):
        d = DATA[did]
        hd = self.header(did, "开发者与代表项目", accent)
        self.P(FadeIn(hd), rt=0.5)

        left_b = box(5.4, 4.45, color=accent).move_to([-3.65, -0.05, 0])
        av = avatar(did, 1.05).move_to(left_b.get_top() + DOWN * 0.82)
        dn = fit(T(f"{d['display_name']}  (@{d['login']})", 22, FG, weight=BOLD), 4.9).next_to(av, DOWN, buff=0.18)
        bio = fit(T(d["bio"], 16, MUTED), 4.9).next_to(dn, DOWN, buff=0.10)
        rep = fit(M(f"代表仓：{REPO[did]}", 18, accent), 4.9).next_to(bio, DOWN, buff=0.22)
        st = VGroup(
            gh_star(0.13, YELLOW),
            M(f"{d['total']:,}", 22, YELLOW),
            T("代表仓星", 15, MUTED),
            M(f"·  {d['followers']:,} 关注者", 16, FG),
        ).arrange(RIGHT, buff=0.10).next_to(rep, DOWN, buff=0.20)
        fit(st, 4.9)
        meta_c = VGroup(
            chip(d["language"], color=LANG_COLOR.get(d["language"], BLUE), dot=LANG_COLOR.get(d["language"], BLUE), size=14),
            chip(d["license"], color=BORDER, size=14),
            chip(d["latest"], color=accent, size=14),
        ).arrange(RIGHT, buff=0.10).next_to(st, DOWN, buff=0.22)
        fit(meta_c, 5.0)
        lcard = Group(left_b, av, dn, bio, rep, st, meta_c)

        rcard = card_rows("背景脉络与上榜看点", [(b, accent) for b in bullets], 7.1, col=accent, size=18).move_to([2.95, 0.35, 0])
        tchips = VGroup(*[chip(tg, color=accent, size=15) for tg in tags]).arrange(RIGHT, buff=0.14).next_to(rcard, DOWN, buff=0.35)
        fit(tchips, 7.1)

        self.P(FadeIn(lcard, shift=RIGHT * 0.15), rt=0.7)
        self.W(self.cue(1))
        self.P(FadeIn(rcard, shift=LEFT * 0.15), rt=0.7)
        if len(self.tm["cues"]) > 2:
            self.W(self.cue(2))
        self.P(FadeIn(tchips, shift=UP * 0.12), rt=0.6)
        self.finish()


class S0_Intro(Base):
    key = "S0_Intro"

    def construct(self):
        pill = chip("2026 · 第 50 周 · 12月11日 · 开发者周榜", color=YELLOW, dot=YELLOW, size=19).move_to([0, 2.85, 0])
        title = T("GitHub 周热榜开发者 Top 5", 48, FG, weight=BOLD).move_to([0, 1.92, 0])
        sub = T("认识本周最热五位开发者，拆解他们凭此上榜的代表项目与创作脉络", 21, MUTED).move_to([0, 1.22, 0])
        fit(sub, 12.6)

        cards = Group()
        for did, col in [("chimney", TEAL), ("kimem", PURPLE), ("deepcold", BLUE), ("poteto", YELLOW), ("hoangsvit", ORANGE)]:
            d = DATA[did]
            b = box(2.42, 2.82, color=YELLOW if d["rank"] == 1 else col)
            rk = T(f"#{d['rank']}", 26, YELLOW if d["rank"] == 1 else col, weight=BOLD).move_to(b.get_corner(UL) + RIGHT * 0.32 + DOWN * 0.32)
            lg = M(d["language"], 13, LANG_COLOR.get(d["language"], MUTED)).move_to(b.get_top() + DOWN * 0.32).align_to(b.get_right() + LEFT * 0.16, RIGHT)
            av = avatar(did, 0.76).move_to(b.get_top() + DOWN * 0.94)
            dn = fit(T(d["display_name"], 17, FG, weight=BOLD), 2.15).next_to(av, DOWN, buff=0.16)
            rp = fit(M(d["repo"], 14, col), 2.15).next_to(dn, DOWN, buff=0.08)
            st = VGroup(gh_star(0.08, YELLOW), M(f"{d['total']:,}", 16, YELLOW)).arrange(RIGHT, buff=0.08).move_to(b.get_bottom() + UP * 0.30)
            cards.add(Group(b, rk, lg, av, dn, rp, st))
        cards.arrange(RIGHT, buff=0.22).move_to([0, -0.82, 0])

        self.P(FadeIn(pill), FadeIn(title, shift=UP * 0.15), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(sub), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.12), rt=1.0)
        self.finish()


# --- #5 David Nguyen (@hoangsvit) ---
class D5a(Base):
    key = "D5a"
    def construct(self):
        self.dev_intro_card(
            "hoangsvit", ORANGE,
            ["胡志明市全栈开发者", "@ePlus-DEV 创始人", "11月建仓 · 1,252 ★"],
            [
                "近期高度聚焦 AI 订阅权益探测、账号诊断与优惠工具链",
                "配套 Telegram 社群做 10 种语言文档与多语种运营",
                "google-ai 建仓不到一个月获 1,252 星，12 月初五天连发四版",
            ]
        )


class D5b(Base):
    key = "D5b"
    def construct(self):
        hd = self.header("hoangsvit", "Textual 终端仪表盘与分步确认设计", ORANGE)
        self.P(FadeIn(hd), rt=0.5)

        pic = picture(A + "googleai-tui.png", width=6.1, height=3.8, credit="官方 README：Textual 仪表盘（CI 模拟数据）").move_to([-3.25, 0.15, 0])
        c2 = card_rows("技术架构与安全闸门", [
            ("跨平台启动器 + Python Textual 共享终端界面", BLUE),
            ("经 ADB 与固定版 Frida 16.5.9 挂钩 Root 安卓/模拟器", ORANGE),
            ("Steps 0–1 仅做环境检查与只读 Offer 扫描", GREEN),
            ("Steps 2–4 涉及结账：逐步弹窗核验账号，不自动点付款", YELLOW),
        ], 6.1, col=ORANGE, size=17).move_to([3.3, 0.15, 0])

        self.P(FadeIn(pic, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


class D5c(Base):
    key = "D5c"
    def construct(self):
        hd = self.header("hoangsvit", "必须如实披露的三大风险边界", RED)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("授权与验证边界", [
            ("仓库无开源许可证（license: null），无明确再分发授权", RED),
            ("README 坦承 macOS / Linux 真机及新版一键结账未真机验证", ORANGE),
            ("CI 仅运行 Mock 模拟数据，非真实 Google Play 端到端测试", YELLOW),
        ], 6.2, col=RED, size=17).move_to([-3.3, 0.25, 0])

        c2 = card_rows("财务与平台风控提示", [
            ("Google Play 可能当场扣除全额月费，不保证试用或退款", RED),
            ("Root + Frida 注入存在触发支付风控（OR-REH-04）与条款风险", ORANGE),
            ("仅建议了解边界的技术研究者审慎参考", MUTED),
        ], 6.2, col=ORANGE, size=17).move_to([3.3, 0.25, 0])

        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #4 lauren (@poteto) ---
class D4a(Base):
    key = "D4a"
    def construct(self):
        self.dev_intro_card(
            "poteto", YELLOW,
            ["xAI & React Compiler 核心成员", "23,764 关注者", "54,060 ★ 经典名录"],
            [
                "2012 年注册，从前端与 React Compiler 核心延伸至 xAI 工程实践",
                "榜单代表作 hiring-without-whiteboards 自 2017 年持续维护至今",
                "2026 年新作转向 Agent Skills：how、brainmaxxing 与验证模板",
            ]
        )


class D4b(Base):
    key = "D4b"
    def construct(self):
        hd = self.header("poteto", "十年常青的极简社区治理机制", YELLOW)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("关闭 Issues", 2.7, 0.98, MUTED, 19, "避免情绪化口水争论")
        n2 = node("PR 标准化准入", 2.9, 0.98, BLUE, 19, "公司链接 | 地点 | 面试流程")
        n3 = node("Duds 纠错移除", 2.9, 0.98, RED, 19, "实测名不副实可提 PR 移除")
        n4 = node("十年持续更新", 2.7, 0.98, GREEN, 19, "54,060 ★ · 4,019 Forks")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.38).move_to([0, 1.35, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), YELLOW) for i in range(3)])

        c1 = card_rows("反对什么 vs 提倡什么", [
            ("反对：脱离日常工程的 CS 琐碎题、脑筋急转弯与白板八股", RED),
            ("提倡：结对编程、贴近业务的 Take-home 项目与真实代码走查", GREEN),
            ("配套 RECOMMENDATIONS.md 为招聘方提供合理面试设计参考", BLUE),
        ], 12.2, col=YELLOW, size=18).move_to([0, -1.05, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.finish()


class D4c(Base):
    key = "D4c"
    def construct(self):
        hd = self.header("poteto", "招聘范式演进与 2026 新动态", YELLOW)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("AI 时代的面试新变化", [
            ("2026 年 11 月底仍有更新，折射工程招聘真实风向", BLUE),
            ("新增条目已出现明确允许自带 Coding Agents 做真实任务的公司", GREEN),
            ("跨度近十年众包列表难免存在滞后，求职需核对最新流程", ORANGE),
        ], 6.2, col=GREEN, size=17).move_to([-3.3, 0.25, 0])

        c2 = card_rows("作者 2026 年 Agent Skills 新作线", [
            ("poteto/how（1,096 ★）：解释代码库架构的 Agent Skill", PURPLE),
            ("poteto/brainmaxxing（485 ★）：极简持久记忆与技能自改进", BLUE),
            ("verification-skill-example（288 ★）：项目级验证与功能地图", TEAL),
        ], 6.2, col=PURPLE, size=17).move_to([3.3, 0.25, 0])

        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #3 DeepCold (@deepcoldy) ---
class D3a(Base):
    key = "D3a"
    def construct(self):
        self.dev_intro_card(
            "deepcold", BLUE,
            ["Bytedance 工程师", "TS + macOS Swift 工程背景", "botmux v3.67.0"],
            [
                "2015 年注册，兼具 TypeScript 前端与 macOS 原生 Swift 功底",
                "过往作品涵盖窗口切换器 switchmux 与代理看门狗 surge-watchdog",
                "今年全力投入面向团队协作的 AI 编码命令行网关 botmux",
            ]
        )


class D3b(Base):
    key = "D3b"
    def construct(self):
        hd = self.header("deepcold", "多 CLI 会话复用与企业级部署架构", BLUE)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("飞书 / 企业微信", 2.8, 1.0, TEAL, 19, "私聊 · 群聊 · 话题独立会话")
        n2 = node("botmux 网关", 3.0, 1.0, BLUE, 20, "单机 / 集群 / Hosted Edge")
        n3 = node("30+ 编码 CLI", 3.0, 1.0, PURPLE, 19, "Claude / Codex / Agy / Pi ...")
        n4 = node("安全与接力", 2.8, 1.0, GREEN, 19, "bwrap 沙箱 · /adopt 接力")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.35).move_to([0, 1.45, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), BLUE) for i in range(3)])

        c1 = card_rows("打破个人终端孤岛", [
            ("手机群聊实时看流式进度卡片，随时追问或打断执行", TEAL),
            ("回到电脑用 /adopt 将本地终端会话无缝接力进群协作", BLUE),
        ], 6.2, col=TEAL, size=17).move_to([-3.3, -1.0, 0])

        c2 = card_rows("生产级运维与隔离", [
            ("原生公证 macOS Swift 应用 + 无 Node 独立二进制", BLUE),
            ("多副本滚动排空、Prometheus 观测与读写身份分离", GREEN),
        ], 6.2, col=GREEN, size=17).move_to([3.3, -1.0, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.12), rt=0.7)
        self.finish()


class D3c(Base):
    key = "D3c"
    def construct(self):
        hd = self.header("deepcold", "惊人的迭代密度与适用边界", BLUE)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("12 月 9–11 日三天连发三版", [
            ("v3.65.0 (118 commits) → v3.66.0 (53) → v3.67.0 (40)", YELLOW),
            ("上线 Hosted Edge 托管模式与自动修故障提 PR 的 bugfix-bot", GREEN),
            ("多平台分片 CI + Midscene E2E 门禁，单版 20–40 位贡献者", BLUE),
        ], 6.2, col=BLUE, size=17).move_to([-3.3, 0.25, 0])

        c2 = card_rows("引入注意事项", [
            ("暂不支持 Windows 原生运行，需依赖 WSL2 环境", ORANGE),
            ("文档与部分企业特性含飞书/字节内部生态印记", MUTED),
            ("外部团队引入可按需裁剪，MIT 协议完全开放", GREEN),
        ], 6.2, col=ORANGE, size=17).move_to([3.3, 0.25, 0])

        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #2 Kim Morrison (@kim-em) ---
class D2a(Base):
    key = "D2a"
    def construct(self):
        self.dev_intro_card(
            "kimem", PURPLE,
            ["16 年老牌开发者 · 堪培拉", "304 个公开仓 · Lean 4", "代表仓 167 ★（如实说明）"],
            [
                "2010 年注册的形式化数学研究者，长期深耕 Lean 4 生态",
                "12 月初在 SLMath / SF Lean Meetup 演讲并发起 exotic-s4 热点仓",
                "榜单展示的 lean-zip 虽仅 167 星，但代表其极前瞻的工程范式",
            ]
        )


class D2b(Base):
    key = "D2b"
    def construct(self):
        hd = self.header("kimem", "用形式化证明管住 AI 自动性能优化", PURPLE)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("Coding Agents", 2.7, 1.0, BLUE, 19, "认领 Issue · 独立 worktree 优化")
        n2 = node("纯 Lean 4 实现", 2.8, 1.0, PURPLE, 19, "DEFLATE / Zlib / Gzip")
        n3 = node("Lean 内核机器证明", 3.1, 1.0, GREEN, 19, "1,100+ 定理 · 3.2 万行零 sorry")
        n4 = node("放行合并", 2.4, 1.0, YELLOW, 19, "inflate(deflate x)=x")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.35).move_to([0, 1.45, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), PURPLE) for i in range(3)])

        c1 = card_rows("几乎全由松散监督的智能体编写", [
            ("实现代码与 3.2 万行数学证明由编码智能体自主推进", PURPLE),
            ("极小可信计算基：无外部 C 库依赖，仅 4 个交叉校验原语", BLUE),
            ("任何优化只要破坏往返无损定理，CI 直接拦截无法合并", GREEN),
        ], 12.2, col=PURPLE, size=18).move_to([0, -1.05, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.finish()


class D2c(Base):
    key = "D2c"
    def construct(self):
        hd = self.header("kimem", "安全棘轮范式与作者自报基准", PURPLE)
        self.P(FadeIn(hd), rt=0.5)

        chart_b = box(6.2, 3.65, color=PURPLE, fill="#0F141B").move_to([-3.25, 0.2, 0])
        ct = T("212MB Silesia 压缩耗时（越低越快·自报）", 18, PURPLE, weight=BOLD).move_to(chart_b.get_top() + DOWN * 0.42)
        bdata = [
            ("Rust miniz_oxide (L6)", 5.77, MUTED, "5.77 s"),
            ("Lean lean-zip (L6)", 4.57, GREEN, "4.57 s (快 ~30%)"),
        ]
        bars = VGroup()
        for lb, val, col, vt in bdata:
            t = T(lb, 17, FG)
            rect = RoundedRectangle(width=4.4 * (val / 6.2), height=0.48, corner_radius=0.08, stroke_width=0).set_fill(col, 0.92)
            vtx = M(vt, 16, col if col == GREEN else FG).next_to(rect, RIGHT, buff=0.14)
            bars.add(VGroup(t, VGroup(rect, vtx)).arrange(DOWN, aligned_edge=LEFT, buff=0.10))
        bars.arrange(DOWN, aligned_edge=LEFT, buff=0.38).move_to(chart_b.get_center() + DOWN * 0.2).align_to(chart_b.get_left() + RIGHT * 0.35, LEFT)
        cchart = VGroup(chart_b, ct, bars)

        c2 = card_rows("坦诚的已知局限", [
            ("当前仅支持整块缓冲区，暂无流式 API", ORANGE),
            ("压缩内存占用高于 miniz_oxide，解压仍落后 ~1.45×", YELLOW),
            ("基准冻结至 2026 年 8 月；证明兜底 AI 优化范式意义深远", PURPLE),
        ], 6.1, col=ORANGE, size=17).move_to([3.25, 0.2, 0])

        self.P(FadeIn(cchart, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #1 Chimney (@ccch1mneyyy) ---
class D1a(Base):
    key = "D1a"
    def construct(self):
        self.dev_intro_card(
            "chimney", TEAL,
            ["2026 年 3 月新号", "50 天斩获 45,383 ★", "DSH 移动+桌面全生态"],
            [
                "个人简介「试图用ai做点东西~」，半年多已积累 2,287 关注者",
                "围绕 DeepSeek Harness 搭出桌面 TUI、手机 App、插件市场与论坛",
                "dsh-Go 十月底建仓不到五十天冲上四万五千星，登顶本周第一",
            ]
        )


class D1b(Base):
    key = "D1b"
    def construct(self):
        hd = self.header("chimney", "把 DeepSeek Harness 装进口袋的架构设计", TEAL)
        self.P(FadeIn(hd), rt=0.5)

        pic = picture(A + "dsh-hero.png", width=6.1, height=3.85, credit="官方 README：DSH Go 深色主视觉").move_to([-3.25, 0.15, 0])
        c2 = card_rows("免 Root 本机运行 + 遥控电脑", [
            ("Flutter 跨端 UI + Android 内置 Ubuntu 与 Node.js", TEAL),
            ("默认 PRoot 兼容层免 Root、免另装 Termux 本机启动", GREEN),
            ("经 SSH / ds-harness-remote 随时遥控电脑与服务器会话", BLUE),
            ("授权无障碍后可看屏点按操控手机，配三档确认防误操作", ORANGE),
        ], 6.1, col=TEAL, size=17).move_to([3.3, 0.15, 0])

        self.P(FadeIn(pic, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


class D1c(Base):
    key = "D1c"
    def construct(self):
        hd = self.header("chimney", "v1.8.2 爆发亮点与明确使用边界", TEAL)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("v1.8.2 发布不足 24 小时下载破 1.2 万", [
            ("跨手机端到端加密「伙伴门廊」对聊与精简启动模式", TEAL),
            ("双源插件市场已收录 113 款插件 + 免落盘主题工坊", BLUE),
            ("遥控电脑、原生/网页无缝切换、同步推进鸿蒙与 iOS", GREEN),
        ], 6.2, col=TEAL, size=17).move_to([-3.3, 0.25, 0])

        c2 = card_rows("客观边界与风险提示", [
            ("明确声明非 DeepSeek 官方应用；主代码 AGPL-3.0", YELLOW),
            ("手机本机跑的是执行引擎，模型推理仍联网调用第三方 API", ORANGE),
            ("iOS 与鸿蒙目前仅提供未签名包；手机操控需注意隐私资金安全", RED),
        ], 6.2, col=ORANGE, size=17).move_to([3.3, 0.25, 0])

        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


class S6_Outro(Base):
    key = "S6_Outro"

    def construct(self):
        title = T("本周开发者热榜 Top 5 · 全景回顾", 38, FG, weight=BOLD).move_to([0, 2.75, 0])
        rows = [
            ("#1", "Chimney (@ccch1mneyyy)", "dsh-Go", "口袋里的 DSH 移动应用 (45.3k ★)", TEAL),
            ("#2", "Kim Morrison (@kim-em)", "lean-zip", "机器证明兜底 AI 优化的 Lean 压缩库", PURPLE),
            ("#3", "DeepCold (@deepcoldy)", "botmux", "30+ 编码 CLI 桥接飞书/企微网关", BLUE),
            ("#4", "lauren (@poteto)", "hiring-without-whiteboards", "十年非白板面试名录 & Agent Skills", YELLOW),
            ("#5", "David Nguyen (@hoangsvit)", "google-ai", "Google AI 订阅探测终端仪表盘", ORANGE),
        ]
        vg = VGroup()
        for rk, dev, rp, desc, col in rows:
            b = box(12.4, 0.78, color=YELLOW if rk == "#1" else BORDER)
            t1 = T(rk, 24, YELLOW if rk == "#1" else col, weight=BOLD).move_to(b.get_left() + RIGHT * 0.55)
            t2 = fit(T(dev, 19, FG, weight=BOLD), 3.6).next_to(t1, RIGHT, buff=0.25)
            t3 = fit(M(rp, 17, col), 3.1).move_to(b.get_center() + LEFT * 0.15)
            t4 = fit(T(desc, 18, MUTED), 4.5).move_to(b.get_right() + LEFT * 2.45)
            vg.add(VGroup(b, t1, t2, t3, t4))
        vg.arrange(DOWN, buff=0.18).move_to([0, -0.05, 0])
        foot = T("无论注册半年还是深耕十六年 · 直面真实痛点并迅速做成产品", 22, YELLOW, weight=BOLD).move_to([0, -2.62, 0])

        self.P(FadeIn(title), rt=0.6)
        self.W(self.cue(1))
        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.12) for r in vg], lag_ratio=0.12), rt=1.0)
        self.W(self.cue(2))
        self.P(FadeIn(foot, shift=UP * 0.1), rt=0.6)
        self.finish()
