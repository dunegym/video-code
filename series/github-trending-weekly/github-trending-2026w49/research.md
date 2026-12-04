# GitHub Trending 双周榜研究笔记（2026 年第 49 周）

- **项目周榜来源**：https://github.com/trending?since=weekly （All languages）
- **开发者周榜来源**：https://github.com/trending/developers?since=weekly （All languages）
- **同次快照时间**：`2026-12-04 17:02:50 +0800`（Asia/Shanghai，CST）/ `2026-12-04 01:02:50 -0800`（PST）
- **原始依据**：`raw/trending_repos_weekly.html`、`raw/trending_devs_weekly.html`、`raw/snapshot_time.txt` 及各项目/开发者 API 元数据与 README 原文
- **页面条目数与量级对比**：
  - 项目周榜共 **16 条**（近几周量级：w45 16 条、w46 11 条、w47 13 条、w48 15 条，属正常完整可用列表）。
  - 开发者周榜共 **25 条**（标准完整列表）。
- **选题口径**：
  - **项目期（`repos/`）**：直接取项目周榜页面原序前五，**不区分 AI 与其他类别**，不按周新增星重排。
  - **开发者期（`devs/`）**：直接取开发者周榜页面原序前五，重点介绍每位开发者背景、创作脉络及**榜单页展示的代表项目（Popular repo）**。
  - **跨期重合**：本期项目 Top 5 与开发者 Top 5 的代表项目**无重合**。
  - **呈现顺序**：两期视频均按 **#5 → #1 倒序**展开。

---

## 一、项目周榜完整快照（16 条）

| 页序 | 仓库 | 本周星 | 总星 | 语言 | 一句话定位 |
|---:|---|---:|---:|---|---|
| 1 | [backnotprop/plannotator](https://github.com/backnotprop/plannotator) | 1,153 | 16,427 | TypeScript | 本地浏览器评审工作台，让人批注计划、代码与网页并回传智能体（入选 #1） |
| 2 | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | 2,852 | 16,314 | TypeScript | 对接 Google Stitch 的开放 Agent Skills 插件库（入选 #2） |
| 3 | [GoogleChrome/modern-web-guidance-src](https://github.com/GoogleChrome/modern-web-guidance-src) | 1,319 | 12,570 | TypeScript | 给编码智能体用的现代网页最佳实践源码与闭环评测仓（入选 #3） |
| 4 | [n8n-io/nod](https://github.com/n8n-io/nod) | 2,652 | 6,651 | TypeScript | n8n 开源的自带沙盒工作区与浏览器的本地个人智能体（入选 #4） |
| 5 | [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | 1,511 | 58,141 | Go | 阿里巴巴开源的确定性流水线 × 代理混合架构代码审查工具（入选 #5） |
| 6 | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | 4,623 | 80,447 | Python | 近 30 天社区舆情调研 Agent Skill |
| 7 | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | 933 | 60,429 | TypeScript | 面向编码智能体的 Chrome DevTools MCP 服务 |
| 8 | [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | 1,089 | 9,696 | Python | 面向股票交易与投研的 Claude Code 技能集 |
| 9 | [ag-ui-protocol/ag-ui](https://github.com/ag-ui-protocol/ag-ui) | 753 | 22,595 | TypeScript | AG-UI：智能体与前端交互协议 |
| 10 | [meta/astryx](https://github.com/meta/astryx) | 1,409 | 34,818 | TypeScript | Meta 开源可定制设计系统 |
| 11 | [pookjw/HermesEnabler](https://github.com/pookjw/HermesEnabler) | 248 | 2,791 | Objective-C | Apple Watch 爱马仕表盘启用工具 |
| 12 | [we-promise/sure](https://github.com/we-promise/sure) | 929 | 19,062 | Ruby | 社区维护的开源自托管个人理财应用 |
| 13 | [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | 2,175 | 56,182 | Shell | 教智能体操作 Obsidian 与开放格式的技能集 |
| 14 | [dream-num/univer](https://github.com/dream-num/univer) | 675 | 32,526 | TypeScript | 可嵌入产品的开源 Office SDK |
| 15 | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | 2,577 | 14,124 | Python | 面向编码智能体的本地 FFmpeg 视频剪辑技能 |
| 16 | [jiwoochris/artex-global](https://github.com/jiwoochris/artex-global) | 658 | 5,896 | Go | 多智能体自主渗透测试工具 |

---

## 二、开发者周榜前五及完整前十参考（共 25 条）

| 页序 | 开发者（账号） | 凭此上榜的代表项目 | 代表项目总星 / 语言 | 开发者公开定位 |
|---:|---|---|---:|---|
| 1 | **SaladDay** (`@SaladDay`) | [SaladDay/cc-switch-cli](https://github.com/SaladDay/cc-switch-cli) | 5,665 / Rust | Bio 标注 `@MiniMax-AI, @ZJU, @CCS-HQ`，主打 AI CLI 管理与迷你智能体工具（入选 #1） |
| 2 | **t8y2** (`@t8y2`) | [t8y2/dbx](https://github.com/t8y2/dbx) | 32,408 / Rust | 北京开发者，Bio「造物而已，尽心而已」，专注轻量跨平台原生开发工具（入选 #2） |
| 3 | **Tienson Qin** (`@tiensonqin`) | [tiensonqin/pi-logseq](https://github.com/tiensonqin/pi-logseq) | 4 / Clojure | `@logseq` 创始人（Bio: `Maker of @logseq`），深耕本地优先知识图谱与 ClojureScript（入选 #3） |
| 4 | **Chris Coutinho** (`@cbcoutinho`) | [cbcoutinho/nextcloud-mcp-server](https://github.com/cbcoutinho/nextcloud-mcp-server) | 432 / Python | 荷兰数据工程师，`@Astrolabe-Cloud`，专注自托管 Nextcloud 与 AI 协议接入（入选 #4） |
| 5 | **Mervin Praison** (`@MervinPraison`) | [MervinPraison/PraisonAI](https://github.com/MervinPraison/PraisonAI) | 9,854 / Python | 独立 AI 工具作者与布道者（mer.vin），围绕离线与受监管场景构建多智能体框架（入选 #5） |

（开发者周榜完整 25 条已保存于 `trending_devs_weekly.json` 与 `raw/trending_devs_weekly.html`。）

---

## 三、项目期研究卡片（Top 5，按 #1 → #5 索引）

### #1 `backnotprop/plannotator`
- **快照数据**：本周 +1,153 星，总计 16,427 星，TypeScript，Apache-2.0，创建于 2025-12-28，最新版本 `v0.29.18`（2026-12-04）。
- **定位与高层架构**：面向编码智能体的本地浏览器评审工作台（官网 `plannotator.ai`）。智能体在提出计划、提交代码改动或等待提问时，通过钩子或统一的收件箱（Inbox）在本地浏览器打开评审页；人在可视化界面里对方案、Git diff、PR/MR 乃至带热更新的本地预览网页直接画点批注、做裁决，再把结构化反馈原路送回那一次运行。
- **本周新进展（w49）**：12 月 2 日至 4 日连发 `v0.29.16–v0.29.18`：新增 PR 队列（Docket）支持自定义筛选与批量审批/合并/关闭；线程里的架构图变为可拖拽画布；支持跨设备打开线程链接、独立标签页查看收件箱会话，并在 Windows 上补齐 OpenCode 计划审查及新增 Mistral Vibe 会话启动。

### #2 `google-labs-code/stitch-skills`
- **快照数据**：本周 +2,852 星，总计 16,314 星，TypeScript，Apache-2.0，创建于 2026-01-16，最新 Release `v1.0`（2026-05-18）。
- **定位与高层架构**：对接 Google Stitch 的开放 Agent Skills 插件库（README 明确注明**非 Google 官方支持产品**）。拆分为三组插件协作：`stitch-design`（出稿、改稿、管理设计系统、从前端代码反抽设计稿回传）、`stitch-build`（生成 React/React Native 组件、校验设计令牌一致、制作演示视频）与 `stitch-utilities`（补全提示词、抽取 `DESIGN.md`/`SITE.md`、一键铺多页站点）。底层由脚本做校验与接口交互，知识库提供规范清单与样例，各技能间存在显式依赖。

### #3 `GoogleChrome/modern-web-guidance-src`
- **快照数据**：本周 +1,319 星，总计 12,570 星，TypeScript，Apache-2.0，创建于 2026-01-27，最新 Release `audit-data`（2026-10-14）。
- **定位与高层架构**：Chrome、Edge、Firefox 与 MDN 联合维护的现代网页指南源码与闭环评测仓（编码智能体实际安装配套产物 `modern-web-guidance`）。激活后在本地用离线嵌入加 BM25 混合检索（不联网），按编号拉取精炼指南卡片（覆盖布局、性能、原生表单、无障碍与浏览器内置本地模型 API）。最关键的设计取舍是**评测驱动剪枝**：只保留能显著拉开模型编码通过率差距的条目，模型已掌握的常识直接裁掉，控制上下文开销。

### #4 `n8n-io/nod`
- **快照数据**：本周 +2,652 星，总计 6,651 星，TypeScript，Apache-2.0，创建于 2026-09-25，最新版本 `nod-v0.10.8`（2026-12-03）。
- **定位与高层架构**：n8n 团队开源的自带沙盒工作区与浏览器的本地个人智能体（独立应用，不依赖 n8n；README 标注处于 **Research Preview** 阶段）。单机跑一个 Node.js 24 控制进程（集成 Pi 运行时、策略校验、Vault 凭证库、记忆、定时任务与 PostgreSQL + pg-boss），向外调度两个隔离的 Docker 容器：Linux 工作区与常驻 Chromium 浏览器。用户经桌面端、Telegram 或 WhatsApp 委派跨邮件、日历、Slack、Notion 与真实网页的事务，并在高风险动作前审批。
- **安全与本周进展**：策略校验写在服务端而非提示词；外部网页与应用返回默认标记为不可信数据；API 密钥不进沙盒，Vault 私下代填密码与卡片；记忆仅从用户本人消息学习且可随时编辑遗忘。11 月 30 日至 12 月 3 日连发 `v0.10.5–v0.10.8`，重点补齐任务状态看板（运行中/待确认/失败/完成并一键跳回对话）、修复 WhatsApp 12 月 1 日后的重连握手，并扩大 Windows 设备兼容性。官方评测为自报模拟环境结果（非独立第三方评测），且官方坦承小模型在安全拦截上仍有放行风险。

### #5 `alibaba/open-code-review`
- **快照数据**：本周 +1,511 星，总计 58,141 星，Go，Apache-2.0，创建于 2026-05-18，最新版本 `v1.14.9`（2026-12-04）。
- **定位与高层架构**：阿里巴巴开源的混合架构 AI 代码审查工具（官网 `open-codereview.ai`）。核心思路是把**确定性工程**与**大模型代理**彻底切分：选文件、相关改动打包分组、规则匹配、行级评论坐标校准与反省复核全部由 Go 确定性流水线把关；把调优后的提示词和从生产调用日志里收束出的最小工具集交给隔离的子代理并行审查。既能独立执行，也能只做筛选与规则匹配，把审查委托给当前编码智能体。
- **评测与本周进展**：官方在 200 个真实 PR 上的自报对比显示，同模型下精确率与 F1 更高、token 消耗约通用代理九分之一，召回率主动偏低以减少误报噪声。12 月 1 日至 4 日连发 `v1.14.6–v1.14.9`，新增 Google Antigravity 插件集成、JSON 模型服务商目录输出、支持 Git 局部克隆的按需拉取，并收紧无工具重试时的上下文上限。

---

## 四、开发者期研究卡片（Top 5，按 #1 → #5 索引）

### #1 SaladDay（`@SaladDay`）— 代表项目 `SaladDay/cc-switch-cli`
- **公开背景与创作脉络**：GitHub 公开 Bio 标注 `@MiniMax-AI, @ZJU, @CCS-HQ`，个人站点 `code.saladday.top`，742 关注者、129 个公开仓库。代表作高度聚焦 AI 编码工具链与终端工程：除 `cc-switch-cli`（5,665★，Rust）外，还写过 600 行 TypeScript 教学项目 `pi-from-scratch`（1,324★）与面向实验室无 sudo 环境的 `clash-for-lab`（424★）。
- **代表项目核心设计（`SaladDay/cc-switch-cli`）**：Rust 编写的跨平台终端总控台（上游 `farion1231/cc-switch` 的 CLI 分支，MIT 许可，最新 `v5.11.4`），把 Claude Code、Codex、Gemini、OpenCode、Hermes、OpenClaw 和 Pi 七款主流 AI 终端工具的供应商配置、模型切换、MCP 同步、代理与用量账单收进同一个全屏 TUI 与脚本化命令行。
- **关键工程取舍**：不强制全局切换——提供 `cc-switch start` 为不同终端窗口注入独立供应商；在 Codex 上支持 `--shared-sessions`，为每个供应商隔离私密目录的同时共享 SQLite 会话历史与写锁；WebDAV 同步与桌面端上游数据库结构保持兼容（`v5.11.4` 刚恢复与桌面端 v4.0.33 schema 26 兼容并新增 ChatGPT/Codex OAuth 账号管理）；Linux 发行版默认采用静态 musl 二进制，开箱即跑。

### #2 t8y2（`@t8y2`）— 代表项目 `t8y2/dbx`
- **公开背景与创作脉络**：坐标北京，GitHub Bio 仅八字「造物而已，尽心而已」，1,145 关注者、60 个公开仓库。历史作品呈清晰的一贯审美——做极轻量、跨平台的原生开发者工具：除了 3.2 万星的 `dbx`（Rust），还有 Go 写的终端与远程桌面工具 `motty`（3,247★）、跨平台工具箱 `unihub`（274★）与桌面助手 `PolarisDesk`（72★）。
- **代表项目核心设计（`t8y2/dbx`）**：2026 年 4 月创建、不到八个月积累 32,408 星（Apache-2.0，迭代极快，12 月 3 日刚发 `v0.6.78-beta.20261203.2`，PR 编号已过 16,000）。核心卖点是「25 MB 装下 100+ 数据库」——不绑 Java JRE、不绑 Python 环境、不塞 Chromium，单二进制覆盖桌面端、Docker、Web 与 CLI。
- **架构亮点**：除常规关系型/国产/分析型/向量数据库外，还把 Kafka、RocketMQ、RabbitMQ、Nacos、etcd 等消息队列与中间件控制台放进同一界面；内置带安全校验的 AI SQL 助手，并通过原生预编译的 MCP Server（`packages-v0.4.148`，无需 Node.js）让 Claude Code、Cursor 直接复用已有连接；支持 Go/TypeScript SDK 编写的签名沙盒插件。

### #3 Tienson Qin（`@tiensonqin`）— 代表项目 `tiensonqin/pi-logseq`
- **公开背景与创作脉络**：开源本地优先知识库 **Logseq** 创始人（Bio: `Maker of @logseq`，1,271 关注者、308 个公开仓库），长期深耕 Clojure / ClojureScript、OCaml 与本地优先软件（除 `logseq/logseq` 外，个人仓库还包括 Clojure-on-OCaml 实验项目 `lg`、macOS 本地补全工具 `clef-flash-autocomplete` 等）。
- **代表项目说明与核心设计（`tiensonqin/pi-logseq`）**：榜单页展示的 Popular repo 为 `pi-logseq`（4★、15 forks，Clojure/ClojureScript，未标注开源许可，创建于 2026-04-17，最近推送 2026-04-20）。**需要如实说明**：该仓库本身星数不高，Tienson Qin 上榜反映的是 GitHub 开发者榜对其整体近期活跃度与社区关注度的综合排序，页面按规则展示其个人名下代表仓 `pi-logseq`。
- **设计思路**：它把轻量编码智能体 `pi` 接入 Logseq 的新版 SQLite 图数据库（DB graph），全套逻辑用 ClojureScript 编写，但构建期通过 `shadow-cljs` 编译为单个根目录 `index.js`，运行时零构建子进程。每次 `pi` 会话自动映射为一页 Logseq 笔记、回链当日日记，并用 Logseq 原生任务状态（`Todo`/`Doing`/`Done`）持久化 `#Task` 块；更巧的是长期记忆机制——默认纯启发式规则零模型成本自动捕获，可选挂廉价校验模型并设每轮/每小时预算，且通过 `context` 钩子瞬态注入上下文，避免撑爆会话历史。

### #4 Chris Coutinho（`@cbcoutinho`）— 代表项目 `cbcoutinho/nextcloud-mcp-server`
- **公开背景与创作脉络**：坐标荷兰的数据工程师，所在组织 `@Astrolabe-Cloud`，个人博客 `blog.coutinho.io`，149 关注者、139 个公开仓库。早年仓库偏 Fortran 数值计算（如龙格-库塔求解器 `generic_rk`），近两年全面转向自托管私有云 Nextcloud 与 AI 协议基础设施，并行维护 `nextcloud-mcp-server`、`astrolabe`（Nextcloud PHP 扩展）与托管服务 Astrolabe Cloud。
- **代表项目核心设计（`cbcoutinho/nextcloud-mcp-server`）**：Python 编写、AGPL-3.0 许可的独立生产级 MCP 服务（432★，迭代极密集，12 月 4 日单日连发 `v0.242.0–v0.242.2`）。一次性打通 Notes、Calendar、Contacts、Files/WebDAV（含文档 OCR）、Deck、Mail、Collectives、Talk、Activity 增量游标等 15+ Nextcloud 应用，提供 110+ 个工具。
- **工程取舍**：放弃需要给 Nextcloud 上游打补丁的直连 OAuth，改用原生兼容的 **Login Flow v2**——外部客户端走 OAuth 连 MCP，服务端透明代管每用户应用密码；安全上提供 `MCP_DISABLED_TOOLS` 精准禁写/禁删与 `EXCLUDED_TAGS` 按系统标签隐藏敏感文件；可选配 Qdrant + Ollama + 交叉编码器重排做语义检索；再配合自家的 `astrolabe` 应用，把「带来源引用的只读检索」直接搬进 Nextcloud 内置 Assistant。

### #5 Mervin Praison（`@MervinPraison`）— 代表项目 `MervinPraison/PraisonAI`
- **公开背景与创作脉络**：活跃的独立 AI 工程师与技术创作者（个人站 `mer.vin`，1,356 关注者、363 个公开仓库），围绕 PraisonAI 打造了完整开源矩阵（核心框架 `PraisonAI` 9,854★，以及 `PraisonAI-Tools`、`PraisonAIUI`、`PraisonAI-Skills`、`PraisonAI-Connectors`、`PraisonAI-Diagram` 等）。
- **代表项目核心设计（`MervinPraison/PraisonAI`）**：Python 编写、MIT 许可，2024 年 3 月创建，README 自报过去一年发布 600+ 版本（最新 `v4.8.7`，2026-12-02），累计下载超 200 万次。产品定位明确切向「本机完全离线运行」与「面向银行、保险、医院等强监管团队的私有 AI」：支持通过 Ollama / vLLM / LM Studio 零外网零 API 密钥运行，并提出逐任务验收移交机制——任务先过测试才交给 AI，质量下滑自动回滚，全程留痕审计。
- **架构拆解**：提出「五层智能体栈」（Prompt → Context → Harness → Loop → Graph）再套一层 Managed 执行层（Docker / E2B / Modal 沙盒或托管运行），每一层职责清晰，出问题能直接定位到对应层级；同时按需拆包（轻量核心 `praisonaiagents`、聊天网关 `praisonai-bot`、终端编码 `praisonai-code`、MCP 接入 `praisonai-mcp`、微调 `praisonai-train`），避免「用一个小功能装一整坨依赖」。

---

## 五、不确定性与边界说明

1. **自报数据标注**：`n8n-io/nod` 的 98% 完成率与 0 次不安全动作、`alibaba/open-code-review` 的 200 PR 对比、以及 `PraisonAI` 的 200 万+下载与 600+ 发版均来自各自项目 README 或官方页面自报，非第三方独立基准评测。
2. **开发者榜代表项目说明**：`tiensonqin/pi-logseq` 快照时仅 4 星、15 forks，系 GitHub 开发者周榜页面展示的 Popular repo，如实呈现并补充作者作为 Logseq 创始人的公开背景，不臆测排名算法内部权重。
3. **跨周续热说明**：本期项目周榜前五与第 48 周 Agent/AI 前五条目相同；本期严格依项目总榜原序取材，聚焦 12 月初最新发版动态与架构拆解。


---

## 往期去重与顺延修订记录（2026-12-04 补录）

按新增的**近两周往期去重规则**（跳过 w47、w48 已详细介绍的项目，按页面原序顺延）：

### 项目周榜去重映射（`repos/` 重跑）
- **近两周已讲并跳过（片头一笔带过，共 10 项）**：
  - `#1 backnotprop/plannotator`（w47/w48 已讲）
  - `#2 google-labs-code/stitch-skills`（w47/w48 已讲）
  - `#3 GoogleChrome/modern-web-guidance-src`（w47/w48 已讲）
  - `#4 n8n-io/nod`（w48 已讲）
  - `#5 alibaba/open-code-review`（w47/w48 已讲）
  - `#6 mvanhorn/last30days-skill`（w47 已讲）
  - `#10 meta/astryx`（w47/w48 已讲）
  - `#11 pookjw/HermesEnabler`（w47/w48 已讲）
  - `#12 we-promise/sure`（w47/w48 已讲）
  - `#14 dream-num/univer`（w47/w48 已讲）
- **去重顺延后入选前五**：
  1. **#1（原榜 #7）`ChromeDevTools/chrome-devtools-mcp`**（TypeScript，Apache-2.0，本周 +933 / 总 60,429★，最新 `v1.15.0`）：Chrome 官方开源的浏览器调试与性能 MCP 服务兼独立 CLI，集成 Puppeteer、DevTools Trace、CrUX 真实体验与 7 项专项技能。
  2. **#2（原榜 #8）`tradermonty/claude-trading-skills`**（Python，MIT，本周 +1,089 / 总 9,696★）：个人投资结构化复盘与风控技能库，YAML 严格校验工作流 + 零付费 API 五技能起步路径，明确非自动下单机器人。
  3. **#3（原榜 #9）`ag-ui-protocol/ag-ui`**（TypeScript，MIT，本周 +753 / 总 22,595★，最新 `v1.0`）：面向人机交互的双向事件协议，与 MCP / A2A 互补，1.0 规范已冻结并自动生成 TS/Python/.NET SDK。
  4. **#4（原榜 #13）`obsidianmd/obsidian-skills`**（Shell，MIT，本周 +2,175 / 总 56,182★，最新 `1.2.3`）：Obsidian 官方开放技能包，含 Markdown / Bases / JSON Canvas / CLI / Headless / Defuddle / Knap 七大模块。
  5. **#5（原榜 #15）`kajisho5/ffmpeg-skill`**（Python，MIT，本周 +2,577 / 总 14,124★，最新 `v4.40.6`）：本地 FFmpeg 视频剪辑与自检引擎，41 工具 + 运行期自生执行契约 SPEC + 离线 HTML 审片页。
- **顺延下一名**：`#16 jiwoochris/artex-global`。

### 开发者周榜核对（`devs/` 保持不变）
- w47、w48 未制作开发者榜，且本周前五开发者（`SaladDay`、`t8y2`、`tiensonqin`、`cbcoutinho`、`MervinPraison`）及其代表项目均未在近两周介绍过，零重合，保留原成片与封面不变。
