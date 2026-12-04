"""GitHub 周热榜项目 Top 5（2026 第 49 周 · 近两周去重顺延版）—— Manim CE 场景。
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
LANG_COLOR = {"JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Python": "#3572A5", "Go": "#00ADD8", "Shell": "#89E051"}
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
        orig = chip(f"原榜 #{d['orig_rank']}", color=BORDER, size=15).to_corner(UR, buff=0.34)
        line = Line(LEFT * 7.0 + UP * 3.12, RIGHT * 7.0 + UP * 3.12, color=BORDER, stroke_width=1.5)
        return Group(g, orig, line)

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
        self.W(self.cue(2))
        self.P(FadeIn(tchips, shift=UP * 0.12), rt=0.6)
        self.finish()


class S0_Intro(Base):
    key = "S0_Intro"

    def construct(self):
        pill = chip("2026 · 第 49 周 · 12月4日 · 近两周去重顺延", color=YELLOW, dot=YELLOW, size=19).move_to([0, 2.85, 0])
        title = T("GitHub 周热榜项目 Top 5", 48, FG, weight=BOLD).move_to([0, 1.92, 0])
        sub = T("原榜前六及部分后排近两周已详细介绍，本周一笔带过，按原序顺延拆解五张新面孔", 20, MUTED).move_to([0, 1.22, 0])
        fit(sub, 12.6)

        cards = Group()
        for pid, col in [("cdm", BLUE), ("cts", GREEN), ("agui", PURPLE), ("obs", TEAL), ("ffm", ORANGE)]:
            d = DATA[pid]
            b = box(2.42, 2.75, color=YELLOW if d["rank"] == 1 else col)
            rk = T(f"#{d['rank']}", 26, YELLOW if d["rank"] == 1 else col, weight=BOLD).move_to(b.get_corner(UL) + RIGHT * 0.32 + DOWN * 0.32)
            og = M(f"原#{d['orig_rank']}", 14, MUTED).move_to(b.get_corner(UR) + LEFT * 0.42 + DOWN * 0.32)
            av = avatar(pid, 0.72).move_to(b.get_top() + DOWN * 0.95)
            nm = fit(M(d["repo"], 16, FG), 2.15).next_to(av, DOWN, buff=0.18)
            sh = fit(T(d["short"], 15, MUTED), 2.15).next_to(nm, DOWN, buff=0.10)
            wk = M(f"+{d['week']:,}", 18, YELLOW).move_to(b.get_bottom() + UP * 0.32)
            cards.add(Group(b, rk, og, av, nm, sh, wk))
        cards.arrange(RIGHT, buff=0.22).move_to([0, -0.82, 0])

        self.P(FadeIn(pill), FadeIn(title, shift=UP * 0.15), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(sub), LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.12), rt=1.0)
        self.finish()


# --- #5 kajisho5/ffmpeg-skill ---
class P5a(Base):
    key = "P5a"
    def construct(self):
        self.intro_card(
            "ffm", ORANGE,
            ["41 个本地工具", "纯 Python 标准库", "零云端 / 零密钥"],
            [
                "给编码智能体的纯本地 FFmpeg 视频剪辑与自检引擎",
                "解决模型手拼 FFmpeg 命令易猜错帧率、封装与跳过验片痛点",
                "建仓三个月涨至 14,124 星，本周 +2,577 星，迭代至 v4.40.6",
            ]
        )

class P5b(Base):
    key = "P5b"
    def construct(self):
        hd = self.header("ffm", "架构与核心契约 SPEC", ORANGE)
        self.P(FadeIn(hd), rt=0.5)
        n1 = node("1. Probe 实测", 2.6, 1.0, BLUE, 19, "ffprobe 读真实帧率/音轨")
        n2 = node("2. Edit 无损优先", 2.6, 1.0, ORANGE, 19, "41 个类型化工具 · 防覆盖")
        n3 = node("3. Check 抽帧", 2.6, 1.0, PURPLE, 19, "生成拼图与波形检查")
        n4 = node("4. Verify 核验", 2.6, 1.0, GREEN, 19, "时长 / 画幅 / LUFS 验收")
        flow = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.55).move_to([0, 1.35, 0])
        arrs = VGroup(*[arrow(flow[i].get_right(), flow[i + 1].get_left(), ORANGE) for i in range(3)])

        c1 = card_rows("MCP 与上下文克制", [
            ("默认 tools/list 仅暴露 12 个核心工具，省上下文", GREEN),
            ("开启 FFMPEG_SKILL_MCP_FULL=1 列出全部 41 项", BLUE),
            ("禁止覆盖声明输入文件，直改需显式 --overwrite", ORANGE),
        ], 6.2, col=BLUE, size=17).move_to([-3.3, -1.15, 0])
        c2 = card_rows("SPEC 自生执行契约", [
            ("MCP input_schema 运行期由 argparse 自动推导", ORANGE),
            ("不手写双份定义，CLI 与 MCP 参数零漂移", GREEN),
            ("CI 自动比对契约，任何参数漂移直接构建失败", PURPLE),
        ], 6.2, col=ORANGE, size=17).move_to([3.3, -1.15, 0])

        self.P(LaggedStart(*[FadeIn(n) for n in flow], lag_ratio=0.12), Create(arrs), rt=1.0)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(c2, shift=UP * 0.12), rt=0.7)
        self.finish()

class P5c(Base):
    key = "P5c"
    def construct(self):
        hd = self.header("ffm", "定位边界与审片闭环", ORANGE)
        self.P(FadeIn(hd), rt=0.5)
        c1 = card_rows("“手”与“脑”职责分离", [
            ("本仓库只当执行之手：剪辑、测量、导出并回传 JSON", ORANGE),
            ("不替大脑决定切点或改写字幕文案，原样烧录", BLUE),
            ("单向依赖：上游规划/特效技能只读其 contract --json", GREEN),
        ], 6.2, col=ORANGE, size=18).move_to([-3.3, 0.35, 0])
        c2 = card_rows("离线 HTML 审片页", [
            ("剪完生成单文件本地 HTML，零上传，支持中英日韩", TEAL),
            ("手机安全区预览 + 时间轴 + 每步核验结果同屏展示", BLUE),
            ("按编号圈选片段或字幕写修改意见，一键复制回智能体", GREEN),
        ], 6.2, col=TEAL, size=18).move_to([3.3, 0.35, 0])
        foot = chip("CI 实测覆盖 FFmpeg 6.1 / 7.1 / 8 / 9 · 配套验证驱动编程论文", color=BORDER, size=17).move_to([0, -2.05, 0])
        self.P(FadeIn(c1, shift=RIGHT * 0.15), FadeIn(c2, shift=LEFT * 0.15), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(foot, shift=UP * 0.12), rt=0.6)
        self.finish()


# --- #4 obsidianmd/obsidian-skills ---
class P4a(Base):
    key = "P4a"
    def construct(self):
        self.intro_card(
            "obs", TEAL,
            ["Agent Skills 开放规范", "多客户端官方插件", "7 个模块化技能"],
            [
                "Obsidian 官方维护的开放格式与知识库操作技能包",
                "已上架 Claude、ChatGPT、Cursor、Antigravity、Hermes 等市场",
                "让智能体直接按规范读写本地 Markdown、Bases 与 Canvas",
            ]
        )

class P4b(Base):
    key = "P4b"
    def construct(self):
        hd = self.header("obs", "7 大模块拆解", TEAL)
        self.P(FadeIn(hd), rt=0.5)
        g1 = card_rows("开放文件格式（3 项）", [
            ("obsidian-markdown：双链、嵌入、Callout 与属性", TEAL),
            ("obsidian-bases：.base 视图、筛选、公式与汇总", BLUE),
            ("json-canvas：.canvas 节点、连线与分组编排", PURPLE),
        ], 4.15, col=TEAL, size=16)
        g2 = card_rows("运行与同步环境（2 项）", [
            ("obsidian-cli：本地库交互与插件/主题开发", GREEN),
            ("obsidian-headless：脱离桌面端命令行同步发布", BLUE),
            ("云端受限环境可自动降级走 Headless 同步", MUTED),
        ], 4.15, col=GREEN, size=16)
        g3 = card_rows("提效周边工具（2 项）", [
            ("defuddle：网页去噪抽干净 Markdown 省词元", YELLOW),
            ("knap：从 JSON / CSV 批量渲染 Markdown 模板", ORANGE),
            ("与主库格式技能组合，打通采集到沉淀链路", MUTED),
        ], 4.15, col=YELLOW, size=16)
        row = VGroup(g1, g2, g3).arrange(RIGHT, buff=0.28, aligned_edge=UP).move_to([0, 0.15, 0])
        self.P(FadeIn(g1, shift=UP * 0.15), rt=0.7)
        self.W(self.cue(1))
        self.P(FadeIn(g2, shift=UP * 0.15), rt=0.7)
        self.W(self.cue(2))
        self.P(FadeIn(g3, shift=UP * 0.15), rt=0.7)
        self.finish()

class P4c(Base):
    key = "P4c"
    def construct(self):
        hd = self.header("obs", "跨客户端分发与趋势", TEAL)
        self.P(FadeIn(hd), rt=0.5)
        c1 = card_rows("多生态统一发布工程", [
            ("bump.sh 同步升级各客户端插件清单版本（当前 1.2.3）", TEAL),
            ("CI 为 Gemini CLI 单独构建单一 tar.gz 归档防止回退", BLUE),
            ("支持 npx skills add 与手动目录拷贝，零平台锁定", GREEN),
        ], 11.8, col=TEAL, size=19).move_to([0, 0.75, 0])
        stats = VGroup(
            chip("2026-01 开源 · 累计 56,182★", color=YELLOW, dot=YELLOW, size=18),
            chip("本周 +2,175★", color=GREEN, dot=GREEN, size=18),
            chip("MIT 许可 · 本地知识库原生接入智能体", color=BLUE, dot=BLUE, size=18),
        ).arrange(RIGHT, buff=0.24).move_to([0, -1.55, 0])
        fit(stats, 12.2)
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(stats, shift=UP * 0.12), rt=0.7)
        self.finish()


# --- #3 ag-ui-protocol/ag-ui ---
class P3a(Base):
    key = "P3a"
    def construct(self):
        self.intro_card(
            "agui", PURPLE,
            ["AG-UI 1.0 规范冻结", "双向类型化事件流", "MIT 开源"],
            [
                "连接任意 AI 智能体与用户前端应用的开放轻量协议",
                "统一流式吐字、工具调用、共享状态、人工审批与子代理事件",
                "同一套后端智能体可无改直连网页、手机、终端与 Slack",
            ]
        )

class P3b(Base):
    key = "P3b"
    def construct(self):
        hd = self.header("agui", "开放智能体协议栈定位", PURPLE)
        self.P(FadeIn(hd), rt=0.5)
        u = node("用户应用前端", 2.6, 1.1, BLUE, 20, "Web / Mobile / CLI / Slack")
        ag = node("AI 智能体后端", 2.8, 1.1, PURPLE, 20, "LangChain / ADK / CrewAI…")
        tl = node("外部工具与数据", 2.6, 0.95, GREEN, 18, "MCP 协议")
        oag = node("其他协作智能体", 2.6, 0.95, TEAL, 18, "A2A 协议")
        u.move_to([-4.6, 0.75, 0])
        ag.move_to([0.0, 0.75, 0])
        tl.move_to([4.6, 1.45, 0])
        oag.move_to([4.6, 0.05, 0])

        a1 = DoubleArrow(u.get_right(), ag.get_left(), buff=0.12, color=YELLOW, stroke_width=4)
        l1 = T("AG-UI（人机双向事件流）", 16, YELLOW, weight=BOLD).next_to(a1, UP, buff=0.10)
        a2 = arrow(ag.get_right(), tl.get_left(), GREEN)
        a3 = arrow(ag.get_right(), oag.get_left(), TEAL)

        note = card_rows("与 A2UI / MCP Apps 的分工", [
            ("A2UI / MCP Apps / Open-JSON-UI = 生成式界面规范（定义画什么 UI）", BLUE),
            ("AG-UI = 运行时传输协议（承载 UI 载荷 + 状态 + 工具 + 审批事件）", PURPLE),
        ], 12.2, col=PURPLE, size=18).move_to([0, -1.55, 0])

        self.P(FadeIn(u), FadeIn(ag), FadeIn(tl), FadeIn(oag), Create(a1), FadeIn(l1), Create(a2), Create(a3), rt=1.0)
        self.W(self.cue(1))
        self.P(FadeIn(note, shift=UP * 0.12), rt=0.7)
        self.finish()

class P3c(Base):
    key = "P3c"
    def construct(self):
        hd = self.header("agui", "1.0 规范与主流生态接入", PURPLE)
        self.P(FadeIn(hd), rt=0.5)
        c1 = card_rows("AG-UI 1.0 关键里程碑", [
            ("稳定冻结规范，以单一 JSON Schema 为真相源", PURPLE),
            ("自动生成 TypeScript、Python 与 .NET 官方 SDK", BLUE),
            ("与 0.x 版本保持双向兼容（旧代理连新端、新代理连旧端）", GREEN),
        ], 12.2, col=PURPLE, size=19).move_to([0, 1.15, 0])
        ecos = VGroup(
            chip("LangChain", color=BLUE, size=16),
            chip("Google ADK", color=GREEN, size=16),
            chip("Microsoft Agent", color=TEAL, size=16),
            chip("AWS Strands", color=ORANGE, size=16),
            chip("CrewAI", color=PURPLE, size=16),
            chip("Pydantic AI", color=YELLOW, size=16),
            chip("LlamaIndex", color=BLUE, size=16),
        ).arrange(RIGHT, buff=0.14).move_to([0, -1.25, 0])
        fit(ecos, 12.6)
        lbl = T("已接入主流框架生态（均提供 Dojo 在线演示）", 17, MUTED).next_to(ecos, UP, buff=0.22)
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(lbl), LaggedStart(*[FadeIn(e) for e in ecos], lag_ratio=0.08), rt=0.8)
        self.finish()


# --- #2 tradermonty/claude-trading-skills ---
class P2a(Base):
    key = "P2a"
    def construct(self):
        self.intro_card(
            "cts", GREEN,
            ["核心长线 + 纪律波段", "人工风控拍板", "MIT 开源"],
            [
                "为时间有限的个人投资者打造的交易复盘与风控工作流",
                "明确划红线：非自动下单机器人、非喊单信号服务、不承诺收益",
                "先为作者自用打磨再开源，本周 +1,089 星，累计 9,696 星",
            ]
        )

class P2b(Base):
    key = "P2b"
    def construct(self):
        hd = self.header("cts", "YAML 工作流与门控架构", GREEN)
        self.P(FadeIn(hd), rt=0.5)
        wfs = VGroup(
            node("每日 15 分钟检查", 2.9, 0.95, BLUE, 17, "market-regime-daily"),
            node("周度核心仓复盘", 2.9, 0.95, GREEN, 17, "core-portfolio-weekly"),
            node("风控许可波段筛选", 2.9, 0.95, YELLOW, 17, "swing-opportunity-daily"),
            node("月度归因与调规", 2.9, 0.95, PURPLE, 17, "monthly-performance-review"),
        ).arrange(RIGHT, buff=0.28).move_to([0, 1.35, 0])

        c1 = card_rows("唯一权威源与严格校验", [
            ("skills-index.yaml + workflows/*.yaml 为唯一权威定义", GREEN),
            ("CI 跑 --strict-workflows 校验，杜绝文档与流程脱节", BLUE),
            ("打包 6 套目标组合 skillsets，由 Navigator 按场景导航", TEAL),
            ("所有流程以人工审查门控收尾，不自动发单", ORANGE),
        ], 12.2, col=GREEN, size=18).move_to([0, -1.05, 0])

        self.P(LaggedStart(*[FadeIn(w, shift=UP * 0.12) for w in wfs], lag_ratio=0.12), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.finish()

class P2c(Base):
    key = "P2c"
    def construct(self):
        hd = self.header("cts", "零付费 API 起步路径", GREEN)
        self.P(FadeIn(hd), rt=0.5)
        steps = VGroup(
            node("1. 市场广度", 2.35, 1.0, BLUE, 17, "公开 CSV 评分"),
            node("2. 上升趋势", 2.35, 1.0, TEAL, 17, "公开 CSV 参与度"),
            node("3. 仓位计算", 2.35, 1.0, GREEN, 17, "纯计算无 I/O"),
            node("4. 交易记忆", 2.35, 1.0, YELLOW, 17, "本地 YAML 日志"),
            node("5. 事后复盘", 2.35, 1.0, PURPLE, 17, "归因与流程改进"),
        ).arrange(RIGHT, buff=0.22).move_to([0, 0.85, 0])
        c = card_rows("低门槛与风险边界", [
            ("无需 FMP / FINVIZ / Alpaca 付费订阅即可跑通核心复盘闭环", GREEN),
            ("支持 Claude 网页端 .skill 包上传与 Claude Code 本地目录加载", BLUE),
            ("免责声明明确：仅作研究与流程纪律工具，投资风险完全自负", ORANGE),
        ], 12.2, col=BLUE, size=18).move_to([0, -1.25, 0])
        self.P(LaggedStart(*[FadeIn(s, shift=UP * 0.12) for s in steps], lag_ratio=0.10), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(c, shift=UP * 0.12), rt=0.7)
        self.finish()


# --- #1 ChromeDevTools/chrome-devtools-mcp ---
class P1a(Base):
    key = "P1a"
    def construct(self):
        self.intro_card(
            "cdm", BLUE,
            ["MCP + 独立 CLI", "Chrome 官方维护", "Apache-2.0 · 6 万星"],
            [
                "让编码智能体直接操控并调试真实运行中的 Chrome 浏览器",
                "同时提供标准 MCP 服务与无 MCP 依赖的 chrome-devtools CLI",
                "告别改完前端盲猜效果：打开页面、点交互、看报错与性能闭环",
            ]
        )

class P1b(Base):
    key = "P1b"
    def construct(self):
        hd = self.header("cdm", "三大核心能力与 7 个专项技能", BLUE)
        self.P(FadeIn(hd), rt=0.5)
        b1 = card_rows("Puppeteer 可靠自动化", [
            ("操控实时 Chrome 实例", BLUE),
            ("动作结果自动等待收敛", GREEN),
            ("截图 / 导航 / 表单交互", MUTED),
        ], 4.05, col=BLUE, size=17)
        b2 = card_rows("DevTools 深度调试", [
            ("分析网络请求与响应", TEAL),
            ("带源码映射的控制台堆栈", GREEN),
            ("Cookie / 内存泄漏排查", MUTED),
        ], 4.05, col=TEAL, size=17)
        b3 = card_rows("性能追踪 + CrUX", [
            ("录制 Trace 提取优化洞察", YELLOW),
            ("叠加 Google CrUX 真实数据", ORANGE),
            ("实验室与线上体验对照", MUTED),
        ], 4.05, col=YELLOW, size=17)
        row = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.30, aligned_edge=UP).move_to([0, 0.72, 0])

        skills = VGroup(
            chip("chrome-devtools", color=BLUE, size=15),
            chip("chrome-devtools-cli", color=BLUE, size=15),
            chip("a11y-debugging", color=GREEN, size=15),
            chip("cookie-debugging", color=TEAL, size=15),
            chip("debug-optimize-lcp", color=YELLOW, size=15),
            chip("memory-leak-debugging", color=PURPLE, size=15),
            chip("troubleshooting", color=MUTED, size=15),
        ).arrange(RIGHT, buff=0.12).move_to([0, -1.75, 0])
        fit(skills, 12.8)
        slbl = T("仓库内置 7 项专项调试技能（支持插件市场一键安装）", 17, MUTED).next_to(skills, UP, buff=0.20)

        self.P(LaggedStart(*[FadeIn(b, shift=UP * 0.14) for b in row], lag_ratio=0.14), rt=0.9)
        self.W(self.cue(1))
        self.P(FadeIn(slbl), FadeIn(skills, shift=UP * 0.10), rt=0.8)
        self.finish()

class P1c(Base):
    key = "P1c"
    def construct(self):
        hd = self.header("cdm", "隐私边界与版本动态", BLUE)
        self.P(FadeIn(hd), rt=0.5)
        c1 = card_rows("透明的安全与隐私声明", [
            ("连接后 MCP 客户端可读改浏览器内全部数据，勿暴露敏感登录态", RED),
            ("默认开启用量统计与 CrUX 查询，均提供显式关闭参数", ORANGE),
            ("--no-usage-statistics / --no-performance-crux / 环境变量一键关闭", GREEN),
            ("官方仅保障 Google Chrome 与 Chrome for Testing 兼容", BLUE),
        ], 12.2, col=BLUE, size=18).move_to([0, 0.55, 0])
        st = VGroup(
            chip("v1.15.0 (2026-12-02)", color=GREEN, dot=GREEN, size=18),
            chip("累计 60,429★ · 本周 +933★", color=YELLOW, dot=YELLOW, size=18),
            chip("前端闭环验证事实标准", color=BLUE, dot=BLUE, size=18),
        ).arrange(RIGHT, buff=0.24).move_to([0, -1.85, 0])
        fit(st, 12.2)
        self.P(FadeIn(c1, shift=UP * 0.12), rt=0.8)
        self.W(self.cue(1))
        self.P(FadeIn(st, shift=UP * 0.12), rt=0.7)
        self.finish()


class S6_Outro(Base):
    key = "S6_Outro"

    def construct(self):
        ti = T("第 49 周 · 去重顺延五强回顾", 40, FG, weight=BOLD).move_to([0, 2.55, 0])
        rows = VGroup()
        for pid, col in [("cdm", BLUE), ("cts", GREEN), ("agui", PURPLE), ("obs", TEAL), ("ffm", ORANGE)]:
            d = DATA[pid]
            b = box(12.2, 0.78, color=YELLOW if d["rank"] == 1 else BORDER)
            rk = T(f"#{d['rank']}", 24, YELLOW if d["rank"] == 1 else col, weight=BOLD).move_to(b.get_left() + RIGHT * 0.55)
            og = M(f"(原#{d['orig_rank']})", 15, MUTED).next_to(rk, RIGHT, buff=0.10)
            nm = fit(M(REPO[pid], 19, FG), 4.1).move_to(b.get_left() + RIGHT * 3.85)
            wh = fit(T(d["short"], 18, MUTED), 3.6).move_to(b.get_left() + RIGHT * 8.15)
            wk = M(f"+{d['week']:,}", 19, YELLOW).move_to(b.get_right() + LEFT * 0.95)
            rows.add(VGroup(b, rk, og, nm, wh, wk))
        rows.arrange(DOWN, buff=0.16).move_to([0, -0.05, 0])
        foot = T("少一点黑盒猜测，多一点规范契约与实测闭环 · 下周见", 22, YELLOW, weight=BOLD).move_to([0, -2.55, 0])

        self.P(FadeIn(ti), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.10), rt=1.0)
        self.W(self.cue(2))
        self.P(FadeIn(foot, shift=UP * 0.12), rt=0.7)
        self.finish()
