"""GitHub 周热榜项目 Top 5（2026 第 50 周）—— Manim CE 场景。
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
LANG_COLOR = {
    "TypeScript": "#3178C6",
    "Rust": "#DEA584",
    "C++": "#F34B7D",
    "Python": "#3572A5",
    "Markdown": "#8B949E",
}
REPO = {k: f"{v['owner']}/{v['repo']}" for k, v in DATA.items() if not k.startswith("_")}
OWNER_AV = {k: v["owner"] for k, v in DATA.items() if not k.startswith("_")}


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


def avatar(pid, h=0.5):
    im = ImageMobject(A + f"avatar_{OWNER_AV[pid]}.png").scale_to_fit_height(h)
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

    def header(self, pid, section, color=BLUE):
        d = DATA[pid]
        av = avatar(pid, 0.48)
        rk = T(f"#{d['rank']}", 30, YELLOW, weight=BOLD)
        nm = fit(M(REPO[pid], 22, FG), 5.8)
        sec = VGroup(Dot(radius=0.05, color=color), T(section, 17, MUTED)).arrange(RIGHT, buff=0.10)
        g = Group(av, rk, nm, sec).arrange(RIGHT, buff=0.18).to_corner(UL, buff=0.32)
        badge = chip(f"本周 +{d['week']:,} ★", color=YELLOW if d["rank"] == 1 else BORDER, size=15).to_corner(UR, buff=0.34)
        line = Line(LEFT * 7.0 + UP * 3.12, RIGHT * 7.0 + UP * 3.12, color=BORDER, stroke_width=1.5)
        return Group(g, badge, line)

    def intro_card(self, pid, accent, tags, bullets):
        d = DATA[pid]
        hd = self.header(pid, "项目定位", accent)
        self.P(FadeIn(hd), rt=0.5)

        left_b = box(5.4, 4.35, color=accent).move_to([-3.65, -0.05, 0])
        av = avatar(pid, 1.05).move_to(left_b.get_top() + DOWN * 0.85)
        rn = fit(M(REPO[pid], 24, FG), 4.9).next_to(av, DOWN, buff=0.22)
        wh = fit(T(d["what"], 19, MUTED), 4.9).next_to(rn, DOWN, buff=0.16)
        st = VGroup(
            gh_star(0.14, YELLOW),
            M(f"+{d['week']:,}", 24, YELLOW),
            T("本周", 16, MUTED),
            M(f"·  {d['total']:,} 总星", 18, FG),
        ).arrange(RIGHT, buff=0.12).next_to(wh, DOWN, buff=0.30)
        fit(st, 4.9)
        meta_c = VGroup(
            chip(d["language"], color=LANG_COLOR.get(d["language"], BLUE), dot=LANG_COLOR.get(d["language"], BLUE), size=15),
            chip(d["license"], color=BORDER, size=15),
            chip(d["latest"], color=accent, size=15),
        ).arrange(RIGHT, buff=0.12).next_to(st, DOWN, buff=0.28)
        fit(meta_c, 5.0)
        lcard = Group(left_b, av, rn, wh, st, meta_c)

        rcard = card_rows("核心切入点", [(b, accent) for b in bullets], 7.1, col=accent, size=19).move_to([2.95, 0.35, 0])
        tchips = VGroup(*[chip(tg, color=accent, size=16) for tg in tags]).arrange(RIGHT, buff=0.14).next_to(rcard, DOWN, buff=0.35)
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
        pill = chip("2026 · 第 50 周 · 12月11日 · 全新五强", color=YELLOW, dot=YELLOW, size=19).move_to([0, 2.85, 0])
        title = T("GitHub 周热榜项目 Top 5", 48, FG, weight=BOLD).move_to([0, 1.92, 0])
        sub = T("本地推理引擎两极分化 · 治理优先桌面智能体 · 前端生成双路径", 21, MUTED).move_to([0, 1.22, 0])
        fit(sub, 12.6)

        cards = Group()
        for pid, col in [("openui", BLUE), ("magnitude", ORANGE), ("basalt", RED), ("openworker", GREEN), ("designmd", PURPLE)]:
            d = DATA[pid]
            b = box(2.42, 2.75, color=YELLOW if d["rank"] == 1 else col)
            rk = T(f"#{d['rank']}", 26, YELLOW if d["rank"] == 1 else col, weight=BOLD).move_to(b.get_corner(UL) + RIGHT * 0.32 + DOWN * 0.32)
            lg = M(d["language"], 13, LANG_COLOR.get(d["language"], MUTED)).move_to(b.get_top() + DOWN * 0.32).align_to(b.get_right() + LEFT * 0.16, RIGHT)
            av = avatar(pid, 0.72).move_to(b.get_top() + DOWN * 0.95)
            nm = fit(M(d["repo"], 16, FG), 2.15).next_to(av, DOWN, buff=0.18)
            sh = fit(T(d["short"], 15, MUTED), 2.15).next_to(nm, DOWN, buff=0.10)
            wk = M(f"+{d['week']:,}", 18, YELLOW).move_to(b.get_bottom() + UP * 0.32)
            cards.add(Group(b, rk, lg, av, nm, sh, wk))
        cards.arrange(RIGHT, buff=0.22).move_to([0, -0.82, 0])

        self.P(FadeIn(pill), FadeIn(title, shift=UP * 0.15), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(sub), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.12), rt=1.0)
        self.finish()


# --- #5 VoltAgent/awesome-design-md ---
class P5a(Base):
    key = "P5a"
    def construct(self):
        self.intro_card(
            "designmd", PURPLE,
            ["134 套品牌 DESIGN.md", "本周增量第一 (+6,790)", "纯 Markdown 零依赖"],
            [
                "总星突破 138,901，收录 134 个知名品牌网站的设计系统分析",
                "并非代码框架，而是放进项目根目录即可驱动编码智能体的视觉规范库",
                "直击 Vibe Coding 痛点：摆脱默认页面千篇一律的廉价模板感",
            ]
        )


class P5b(Base):
    key = "P5b"
    def construct(self):
        hd = self.header("designmd", "纯文本设计系统三件套与九维结构", PURPLE)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("品牌网站样式", 2.5, 0.95, MUTED, 18, "提取公开 CSS 视觉体系")
        n2 = node("DESIGN.md", 2.7, 0.95, PURPLE, 20, "9 节标准化 Markdown")
        n3 = node("亮/暗预览页", 2.6, 0.95, TEAL, 18, "preview.html 肉眼先选")
        n4 = node("编码智能体", 2.6, 0.95, GREEN, 18, "生成风格一致的前端 UI")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.45).move_to([0, 1.55, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), PURPLE) for i in range(3)])

        dims = [
            ("1. 视觉氛围", BLUE), ("2. 语义色板", PURPLE), ("3. 字体层级", TEAL),
            ("4. 组件状态", GREEN), ("5. 留白哲学", ORANGE), ("6. 阴影深度", YELLOW),
            ("7. 正反禁区", RED), ("8. 响应式断点", BLUE), ("9. Prompt 速查", PURPLE),
        ]
        grid = VGroup(*[node(lb, 3.85, 0.68, col, 17) for lb, col in dims]).arrange_in_grid(rows=3, cols=3, buff=(0.28, 0.22)).move_to([0, -0.85, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(LaggedStart(*[FadeIn(g, shift=UP * 0.08) for g in grid], lag_ratio=0.06), rt=1.0)
        self.finish()


class P5c(Base):
    key = "P5c"
    def construct(self):
        hd = self.header("designmd", "客观边界与工程价值", PURPLE)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("客观定位与免责声明", [
            ("纯策划型文档合集，仓库本身不含可执行代码", MUTED),
            ("从公开网页 CSS 提取视觉值，明确不主张品牌所有权", ORANGE),
            ("官网与 README 附带商业化定制与赞助入口", YELLOW),
        ], 6.3, col=ORANGE, size=18).move_to([-3.25, 0.45, 0])

        pic = picture(A + "designmd-banner.png", width=5.6, height=3.1, credit="官方 README 视觉横幅（VoltAgent）").move_to([3.3, 0.45, 0])
        foot = chip("AGENTS.md 约束代码风格  +  DESIGN.md 约束前端审美", color=PURPLE, dot=PURPLE, size=18).move_to([0, -2.05, 0])

        self.P(FadeIn(c1, shift=RIGHT * 0.12), FadeIn(pic, shift=LEFT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(foot, shift=UP * 0.12), rt=0.6)
        self.finish()


# --- #4 andrewyng/openworker ---
class P4a(Base):
    key = "P4a"
    def construct(self):
        self.intro_card(
            "openworker", GREEN,
            ["吴恩达发起 · MIT", "桌面应用 + harness SDK", "治理优先安全架构"],
            [
                "本周 +2,909 星、累计 23,005 星的本地优先 AI 桌面协作应用",
                "同步提供可嵌入其他产品的独立 Rust / TS Agent 运行时套件",
                "不盲目追求全自动，把审批治理与容器沙箱放到架构中心",
            ]
        )


class P4b(Base):
    key = "P4b"
    def construct(self):
        hd = self.header("openworker", "双引擎架构与四层安全治理模型", GREEN)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("双引擎架构", [
            ("Desktop：React + Tauri 壳托管本地 Python (aisuite)", BLUE),
            ("内置 25+ 连接器、MCP 客户端与 Rust 本地语音 sidecar", TEAL),
            ("Harness SDK：独立 Rust 运行时 + TypeScript 嵌入式套件", GREEN),
        ], 6.2, col=BLUE, size=17).move_to([-3.3, 1.0, 0])

        c2 = card_rows("四层安全治理（Governed by design）", [
            ("硬底线：高危不可逆操作永远强制人工确认", RED),
            ("渐进授权：自动审批配独立审核模型 + 连续拒绝熔断", ORANGE),
            ("无人值守永不自批，审批统一进入收件箱，全程审计", YELLOW),
        ], 6.2, col=GREEN, size=17).move_to([3.3, 1.0, 0])

        sb = box(12.8, 1.55, color=PURPLE, fill="#0F141B").move_to([0, -1.55, 0])
        sbt = T("NVIDIA OpenShell 强隔离沙箱（Landlock + seccomp）", 20, PURPLE, weight=BOLD).move_to(sb.get_top() + DOWN * 0.38)
        sbr = VGroup(
            chip("仅暴露会话目录", color=PURPLE, size=16),
            chip("白名单出站域名", color=BLUE, size=16),
            chip("模型密钥与连接器留在沙箱外防注入", color=GREEN, size=16),
        ).arrange(RIGHT, buff=0.25).move_to(sb.get_bottom() + UP * 0.48)
        sbg = VGroup(sb, sbt, sbr)

        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.7)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(sbg, shift=UP * 0.12), rt=0.7)
        self.finish()


class P4c(Base):
    key = "P4c"
    def construct(self):
        hd = self.header("openworker", "工作原理与当前边界", GREEN)
        self.P(FadeIn(hd), rt=0.5)

        pic = picture(A + "openworker-how.png", width=6.6, height=4.0, credit="官方 README：OpenWorker Desktop 工作流程").move_to([-3.1, 0.1, 0])
        c2 = card_rows("落地场景与已知边界", [
            ("会议纪要整理、Slack @ 触发本地执行、安全与云配置审查", GREEN),
            ("当前处于 Open Beta，主分支持续更新至 12 月 11 日", BLUE),
            ("Windows 安装包尚未代码签名；未公布量化性能基准", ORANGE),
            ("启用 NVIDIA OpenShell 沙箱需本机安装 Docker", MUTED),
        ], 5.8, col=ORANGE, size=17).move_to([3.4, 0.1, 0])

        self.P(FadeIn(pic, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #3 jesdga95/basalt ---
class P3a(Base):
    key = "P3a"
    def construct(self):
        self.intro_card(
            "basalt", RED,
            ["Blackwell 专属 (sm_120/121)", "C++ + CUDA 13 算子", "一周连发 v0.7.0–v0.7.3"],
            [
                "十月初建仓至今 5,855 星（本周 +2,859），极致硬件专精路线",
                "彻底放弃旧显卡兼容，只为 NVIDIA Blackwell 独显与 DGX Spark 优化",
                "用专用 .basalt v2 格式换取极限吞吐与小显存长上下文能力",
            ]
        )


class P3b(Base):
    key = "P3b"
    def construct(self):
        hd = self.header("basalt", "Blackwell 底层算子与混合多卡协同", RED)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("NVFP4 / MXFP8", 2.9, 1.0, RED, 19, "STQ-Trellis 1.5–4 bpw 逐专家量化")
        n2 = node("VRAM + RAM 混合", 2.9, 1.0, ORANGE, 19, "冷门专家留内存 · AVX-VNNI 协同")
        n3 = node("多卡 Peer / Split", 2.9, 1.0, PURPLE, 19, "副卡专家镜像 · 双卡流水线切分")
        n4 = node("全栈服务与多模态", 2.9, 1.0, BLUE, 19, "OpenAI/Anthropic · 三级缓存 · NVDEC")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.35).move_to([0, 1.45, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), RED) for i in range(3)])

        c1 = card_rows("小显存也能跑长上下文", [
            ("STQ-Trellis 混合比特量化包压缩冷门专家精度", RED),
            ("12GB / 16GB Blackwell 卡可分别跑 32K / 256K Qwen4-35B", YELLOW),
        ], 6.2, col=RED, size=17).move_to([-3.3, -1.0, 0])
        c2 = card_rows("生产级服务能力", [
            ("连续批处理 + 默认开启推测解码（DFlash 2 / MTP 等）", BLUE),
            ("VRAM → 页锁定 RAM → 异步磁盘三级对话缓存", GREEN),
        ], 6.2, col=BLUE, size=17).move_to([3.3, -1.0, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.12), rt=0.7)
        self.finish()


class P3c(Base):
    key = "P3c"
    def construct(self):
        hd = self.header("basalt", "官方自报 RTX 5090 吞吐与 Web 控制台", RED)
        self.P(FadeIn(hd), rt=0.5)

        pic = picture(A + "basalt-frontend.png", width=6.0, height=3.8, credit="官方 README：Basalt Web 控制台（流式回复演示）").move_to([-3.3, 0.2, 0])

        c2 = card_rows("Qwen4-35B-A3B 官方自报数据（RTX 5090）", [
            ("NVFP4 预填充 32.4K tok/s · JSON 解码 1,187 tok/s", YELLOW),
            ("800K 长上下文解码达 329 tok/s（v0.7.2 提速 +30%）", GREEN),
            ("v0.7.3 单版合并 67 位社区贡献者 PR", BLUE),
            ("坦承 8-bit 精度略逊 Unsloth；硬性绑定 Blackwell + CUDA 13", ORANGE),
        ], 6.2, col=RED, size=17).move_to([3.2, 0.2, 0])

        self.P(FadeIn(pic, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), rt=0.8)
        self.finish()


# --- #2 magnitudedev/magnitude ---
class P2a(Base):
    key = "P2a"
    def construct(self):
        self.intro_card(
            "magnitude", ORANGE,
            ["全硬件通用 · Rust", "GPU + RAM + SSD 三级流式", "本周 +6,347 星"],
            [
                "与 basalt 相反的路线：让日常 Mac / PC 跑动超显存大型 MoE 模型",
                "支持 Apple Silicon、NVIDIA、AMD、Intel GPU 及纯 CPU",
                "一键接入 Claude Code、Codex、OpenCode、Pi、Cline 等本地代理",
            ]
        )


class P2b(Base):
    key = "P2b"
    def construct(self):
        hd = self.header("magnitude", "超稀疏 MoE 三级流式存储与硬件自适应", ORANGE)
        self.P(FadeIn(hd), rt=0.5)

        t1 = node("Tier 1 · GPU 显存", 3.6, 1.15, RED, 20, "共享层 + 高频激活专家常驻")
        t2 = node("Tier 2 · 系统内存", 3.6, 1.15, ORANGE, 20, "次高频专家 · 弹性 KV 缓存")
        t3 = node("Tier 3 · NVMe SSD", 3.6, 1.15, BLUE, 20, "其余冷门专家 · 只读直连零写入磨损")
        tiers = VGroup(t1, t2, t3).arrange(RIGHT, buff=0.65).move_to([0, 1.4, 0])
        a1 = arrow(t3.get_left(), t2.get_right(), YELLOW)
        a2 = arrow(t2.get_left(), t1.get_right(), YELLOW)
        plab = T("提前预测并预取下一步激活的 ~5% 专家权重", 17, YELLOW).next_to(tiers, UP, buff=0.16)

        c1 = card_rows("下载即编译的零配置体验", [
            ("按本机精确芯片现场编译调优内核，不靠通用二进制妥协", ORANGE),
            ("自动匹配最优推测解码草稿模型，支持任意兼容 GGUF", BLUE),
            ("弹性 KV + 共享前缀缓存，专为多并发编码智能体优化", GREEN),
        ], 12.2, col=ORANGE, size=18).move_to([0, -1.1, 0])

        self.P(LaggedStart(*[FadeIn(t) for t in tiers], lag_ratio=0.14), Create(a1), Create(a2), FadeIn(plab), rt=1.0)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.14), rt=0.8)
        self.finish()


class P2c(Base):
    key = "P2c"
    def construct(self):
        hd = self.header("magnitude", "近期高频迭代与硬件现实边界", ORANGE)
        self.P(FadeIn(hd), rt=0.5)

        c1 = card_rows("12 月 9–11 日连发 0.3.22 → 0.3.26", [
            ("0.3.26 新增全常驻全速路径：专家可全入内存时零拷贝归位", GREEN),
            ("彻底消除无谓流式调度开销，并解锁更大自动上下文窗口", BLUE),
            ("0.3.25 修复 HostTier 饥饿并自动作废旧版受污染调优缓存", ORANGE),
        ], 6.2, col=GREEN, size=17).move_to([-3.3, 0.25, 0])

        c2 = card_rows("客观使用边界", [
            ("显存仍须至少装得下当前激活专家（~5% 活跃参数）", YELLOW),
            ("溢出至磁盘后的生成速度高度依赖 NVMe 顺序读带宽", ORANGE),
            ("README 基准图（M5 Pro / 3090 / 5090）为官方自报结果", MUTED),
        ], 6.2, col=YELLOW, size=17).move_to([3.3, 0.25, 0])

        foot = chip("桌面端 + 无头 CLI + Docker + OpenAI 兼容 API 全形态覆盖", color=BORDER, size=17).move_to([0, -2.05, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(c2, shift=LEFT * 0.12), FadeIn(foot, shift=UP * 0.1), rt=0.8)
        self.finish()


# --- #1 thesysdev/openui ---
class P1a(Base):
    key = "P1a"
    def construct(self):
        self.intro_card(
            "openui", BLUE,
            ["生成式 UI 开源标准", "OpenUI Lang 流式语法", "全栈多端运行时"],
            [
                "本周登顶第一（+5,893 星，总计 22,576 星），MIT 开源",
                "从“静态页面风格约束”迈向“对话中实时流式生成可交互应用界面”",
                "由框架无关核心解析层驱动 Web、移动端与五大聊天平台",
            ]
        )


class P1b(Base):
    key = "P1b"
    def construct(self):
        hd = self.header("openui", "OpenUI Lang 受控流式架构与全端覆盖", BLUE)
        self.P(FadeIn(hd), rt=0.5)

        n1 = node("受控组件库", 2.3, 0.95, GREEN, 18, "Zod 类型契约")
        n2 = node("LLM 流式输出", 2.4, 0.95, PURPLE, 18, "OpenUI Lang")
        n3 = node("lang-core 解析", 2.5, 0.95, BLUE, 18, "框架无关流式解析")
        n4 = node("多端实时渲染", 2.6, 0.95, YELLOW, 18, "绝不执行任意 JS")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.42).move_to([0, 1.55, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), BLUE) for i in range(3)])

        c1 = card_rows("第一方前端与原生运行时", [
            ("Web：React · Vue 3 · Svelte 5 · Angular", BLUE),
            ("移动端：SwiftUI (iOS/macOS) · Jetpack Compose (Android)", TEAL),
            ("扩展：React Email 邮件导出 · 无构建 CDN / iframe", GREEN),
        ], 6.2, col=BLUE, size=17).move_to([-3.3, -1.0, 0])

        c2 = card_rows("聊天渠道编译（@openuidev/channels）", [
            ("Slack Block Kit · Teams Adaptive Cards", PURPLE),
            ("Discord Components V2 · Telegram · WhatsApp", ORANGE),
            ("把 AI 回答变成可原地点击更新的原生交互卡片", YELLOW),
        ], 6.2, col=PURPLE, size=17).move_to([3.3, -1.0, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.12), rt=0.7)
        self.finish()


class P1c(Base):
    key = "P1c"
    def construct(self):
        hd = self.header("openui", "官方自报 Token 效率与 12 月进展", BLUE)
        self.P(FadeIn(hd), rt=0.5)

        # Horizontal bar chart of self-reported token counts (7 UI scenarios)
        chart_b = box(6.3, 3.85, color=BLUE, fill="#0F141B").move_to([-3.2, 0.15, 0])
        ct = T("7 个 UI 场景 Token 消耗对比（官方自报）", 19, BLUE, weight=BOLD).move_to(chart_b.get_top() + DOWN * 0.42)
        bars_data = [
            ("Vercel json-render", 10180, MUTED, "10,180 tok"),
            ("Thesys C1 JSON", 9948, ORANGE, "9,948 tok"),
            ("OpenUI Lang", 4800, GREEN, "4,800 tok (-52.8%)"),
        ]
        bars = VGroup()
        for label, val, col, vtxt in bars_data:
            lb = T(label, 16, FG).align_to(ORIGIN, LEFT)
            bw = 4.6 * (val / 10500.0)
            rect = RoundedRectangle(width=bw, height=0.42, corner_radius=0.08, stroke_width=0).set_fill(col, 0.92)
            vt = M(vtxt, 15, col if col == GREEN else FG).next_to(rect, RIGHT, buff=0.14)
            row = VGroup(lb, VGroup(rect, vt)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            bars.add(row)
        bars.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(chart_b.get_center() + DOWN * 0.22).align_to(chart_b.get_left() + RIGHT * 0.35, LEFT)
        cchart = VGroup(chart_b, ct, bars)

        pic = picture(A + "openui-demo.png", width=5.9, height=2.55, credit="官方 README：OpenUI 流式交互演示截帧").move_to([3.3, 0.85, 0])
        note = card_rows("生态与边界", [
            ("TS/Python 双服务端 · 兼容 AG-UI 与 A2UI v1.0", BLUE),
            ("自报基准非第三方评测；搜索/观测依赖官方 Gateway", ORANGE),
        ], 5.9, col=ORANGE, size=16).move_to([3.3, -1.55, 0])

        self.P(FadeIn(cchart, shift=RIGHT * 0.12), FadeIn(pic, shift=LEFT * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(note, shift=UP * 0.12), rt=0.7)
        self.finish()


class S6_Outro(Base):
    key = "S6_Outro"

    def construct(self):
        title = T("本周项目热榜 · 完整技术栈切面", 38, FG, weight=BOLD).move_to([0, 2.75, 0])
        rows = [
            ("#1", "thesysdev/openui", "+5,893 ★", "流式生成式 UI 开源标准", BLUE),
            ("#2", "magnitudedev/magnitude", "+6,347 ★", "GPU/RAM/SSD 三级流式推理", ORANGE),
            ("#3", "jesdga95/basalt", "+2,859 ★", "Blackwell 专属极限推理", RED),
            ("#4", "andrewyng/openworker", "+2,909 ★", "治理优先桌面与 OpenShell 沙箱", GREEN),
            ("#5", "VoltAgent/awesome-design-md", "+6,790 ★", "134 套品牌 DESIGN.md 合集", PURPLE),
        ]
        vg = VGroup()
        for rk, rp, wk, desc, col in rows:
            b = box(12.2, 0.78, color=YELLOW if rk == "#1" else BORDER)
            t1 = T(rk, 24, YELLOW if rk == "#1" else col, weight=BOLD).move_to(b.get_left() + RIGHT * 0.55)
            t2 = fit(M(rp, 20, FG), 4.1).next_to(t1, RIGHT, buff=0.32)
            t3 = fit(T(desc, 19, MUTED), 4.8).move_to(b.get_center() + RIGHT * 1.35)
            t4 = VGroup(M(wk.replace(" ★", ""), 20, YELLOW), gh_star(0.09, YELLOW)).arrange(RIGHT, buff=0.08).move_to(b.get_right() + LEFT * 1.05)
            vg.add(VGroup(b, t1, t2, t3, t4))
        vg.arrange(DOWN, buff=0.18).move_to([0, -0.05, 0])
        foot = T("硬件压榨  →  安全治理  →  界面表达", 24, YELLOW, weight=BOLD).move_to([0, -2.62, 0])

        self.P(FadeIn(title), rt=0.6)
        self.W(self.cue(1))
        self.P(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.12) for r in vg], lag_ratio=0.12), rt=1.0)
        self.W(self.cue(2))
        self.P(FadeIn(foot, shift=UP * 0.1), rt=0.6)
        self.finish()
