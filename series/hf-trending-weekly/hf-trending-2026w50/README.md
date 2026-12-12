# Hugging Face 本周热榜 Top 5 · 2026 第 50 周（12 月 12 日）

成片：`hf_trending_top5_w50.mp4`（1920×1080，30fps，烧录 60px 字幕，整片约 -16 LUFS）+ `hf_trending_top5_w50.srt`
封面：`cover.png`（1920×1080）/ `cover_4x3.png`（1440×1080）/ `cover_3x4.png`（1080×1440）；视频描述：`description.txt`
榜单快照：`https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true`，2026-12-12 17:02:16（北京时间，UTC+8）= 2026-12-12 01:02:16 PST（`raw/snapshot_time.txt`、`raw/trending_models.json`）。

## 榜单（跳过已讲并合并衍生项后）
| # | 原榜 | 模型 | 类型 | 点赞 / 30 天下载 / 热度分 |
|---:|---:|---|---|---|
| 1 | #5 | [ideogram-ai/Ideogram-4.6-dev](https://huggingface.co/ideogram-ai/Ideogram-4.6-dev) | image-to-image（9.3B 34 层单流 Flow-Matching DiT + Qwen3-VL-8B 13 层，受限商用协议） | 856 / 3,749 / 659 |
| 2 | #6 | [CohereLabs/cohere-transcribe-2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) | automatic-speech-recognition（2B 14 语 FastConformer + 10ms 词级对齐，4.32 GB，Apache-2.0） | 884 / 18,559 / 590 |
| 3 | #8 | [Nanbeige/Nanbeige4.3-3B](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) | text-generation（3B 非词表循环 Transformer + OPD 智能体，512K 上下文，8.36 GB，Apache-2.0） | 1,167 / 5,992 / 502 |
| 4 | #12 | [GensPI/Vidu-S3](https://huggingface.co/GensPI/Vidu-S3) | image-to-video（实时 1080p 交互数字人 Avatar & 视频编辑 Editing，完整仓 820.61 GB） | 601 / 0 / 324 |
| 5 | #18 | [ACE-Music/ACE-Music-V1-Flash](https://huggingface.co/ACE-Music/ACE-Music-V1-Flash) | text-to-audio（Qwen3.5-2B 改造循环 Transformer + DSpark + 2B DiT，48 kHz 流式音乐，社区许可） | 280 / 35 / 238 |

### 去重、合并与顺延记录
- **同模型衍生仓库合并**：
  - `Qwen/Qwen4-35B-A3B`（原榜 #1，w49 #1 已详细介绍）合并 Top 40 内 14 个衍生仓：`unsloth/Qwen4-35B-A3B-GGUF`（#2）、`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`（#3）、`AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF`（#4）、`strata-engine/Qwen4-35B-A3B-Strata`（#11）、`SC117/Qwen4-35B-A3B-abliterated-UD-GGUF`（#14）、`sergiogmn/Qwen4-35B-A3B-Cyber-GGUF`（#15）、`orcarouter/Qwen4-35B-A3B-abliterated-GGUF`（#16）、`jesdga/Qwen4-35B-A3B-Basalt`（#17）、`sliderforthewin/Looped-Qwen4-35B-A3B`（#22）、`Qwen/Qwen4-35B-A3B-FP8`（#26）、`ukisai/Swift-Qwen4-35B-A3B`（#29）、`LPFchan/Qwen4-35B-A3B-Multilingual-Fix-LoRA`（#33）、`shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB`（#38）、`OBLITERATUS/Qwen4-35B-A3B-OBLITERATED`（#39）。
  - `ideogram-ai/Ideogram-4.6-dev`（#5）合并 `ideogram-ai/Ideogram-4.6-dev-Comfy`（#9）。
  - `Nanbeige/Nanbeige4.3-3B`（#8）合并 `Nanbeige/Nanbeige4.3-3B-GGUF`（#40）。
- **已详细介绍，本周一笔带过并顺延**：
  - `Qwen/Qwen4-35B-A3B`（原榜 #1，点赞 8,693）— w49 #1 已详细介绍。
  - `baidu/Unlimited-SVG`（原榜 #7，点赞 3,180）— w49 #3 已详细介绍。
  - `Amazon-FMR/Ergo`（原榜 #10，点赞 3,068）— w49 #2 已详细介绍。
  - `Lightricks/LTX-2.5`（原榜 #13，点赞 15,284，lastModified 2026-11-26 无新版本）— w46 #3 与 w47 #5 已连续两期详细介绍。
- **未合并说明**：`CohereLabs/cohere-transcribe-2.0-nano`（原榜 #19，450M）为同系列更小尺寸兄弟模型，脚本与实测中与 2B 主模型一并对照说明。
- **顺延的下一名**：`google/magenta-realtime-3`（原榜 #20，点赞 386，热度分 234）、`openbmb/MiniCPM5-15B-A2.5B`（#23）、`Cactus-Compute/mirage`（#24）、`LumineResearch/Lumine2`（#25）。
- **上周（w49）前五本周去向**：
  - `Qwen/Qwen4-35B-A3B`：w49 #1 → 本周原榜 #1（点赞 4,605→8,693，30 天下载 33,535→244,580）
  - `Amazon-FMR/Ergo`：w49 #2 → 本周原榜 #10（点赞 2,278→3,068，30 天下载 17,772→43,114）
  - `baidu/Unlimited-SVG`：w49 #3 → 本周原榜 #7（点赞 1,844→3,180，30 天下载 23,118→36,815）
  - `kandinskylab/Kandinsky-ImageSR-2.0`：w49 #4 → 退出 Top 40（当前点赞 729→1,447，30 天下载 8,980→12,824）
  - `ibm-granite/granite-docling-v2-2b`：w49 #5 → 退出 Top 40（当前点赞 517→1,127，30 天下载 9,540→28,774）

## 本周本地部署实测队列与排除原因
| 模型 | 是否纳入实测 | 理由 / 实测方向 |
|---|---|---|
| `ideogram-ai/Ideogram-4.6-dev` | **排除** | 权重为 `gated=auto`（需人工签署 Ideogram 4.6 非商业协议），且完整 BF16 权重达 37.98 GB（DiT 18.57 GB + Qwen3-VL-8B 16.29 GB），即使 ComfyUI 仓 INT8 ConvRot 组合也达 18.94 GB，超出 12–16 GB 消费级单卡完整驻留基准 |
| `CohereLabs/cohere-transcribe-2.0` | **纳入**（`bench/cohere-transcribe-2.0/`） | 4.32 GB BF16（Apache-2.0，另含 0.93 GB 450M Nano 兄弟版），8–12 GB 单卡轻松部署；实测 2B vs Nano、BF16 vs FP16 vs CPU、吞吐（RTFx）、10ms 词级对齐与强制对齐、逐字/干净模式及中英音频抽检 |
| `Nanbeige/Nanbeige4.3-3B` | **纳入**（`bench/nanbeige4.3-3b/`） | 8.36 GB BF16 + 官方 GGUF 仓（Apache-2.0），8–16 GB 单卡轻松部署；实测多档 GGUF、llama.cpp vs Transformers、KV Cache 量化、128K 长上下文衰减、Thinking vs Non-Thinking 与真实工具/编码/中文问答抽检 |
| `GensPI/Vidu-S3` | **排除** | 完整仓库达 820.61 GB（218 分片），Pro 为 133B/125B MoE + 13B/6B 精修器，Mini 亦需 19B/12.8B + 精修器 + 受限 T5Gemma-9B，官方注明实时 1080p 需多张消费级显卡，社区在 1–2× RTX 5090 上仍需激进量化与磁盘缓存，远超 12–16 GB 消费级单卡门槛 |
| `ACE-Music/ACE-Music-V1-Flash` | **纳入**（`bench/ace-music-v1-flash/`） | 官方按显存分层提供 BF16 / INT8 / INT4 / FP8 / MXFP8（LM 1.9–3.9 GB + DiT 5.88 GB + 解码器 0.8 GB），最低 8 GB 单卡可跑；实测多精度档位、DSpark 草稿加速开关、首音延迟 TTFA / RTF 实时率、显存红线与中英歌曲生成抽检 |

## 研究证据分层（画面中均已标注）
- **官方自报**：
  - `ideogram-ai/Ideogram-4.6-dev`：9.3B 34 层全单流 Flow-Matching DiT + Qwen3-VL-8B-Instruct（抽取 13 个中间隐藏层）+ FLUX.2 VAE + Magic-Prompt LoRA，12 步无 CFG（CFG=1.0），最高 4096×4096 / 6:1；代码 Apache-2.0，权重年营收 <$1M 免费商用。
  - `CohereLabs/cohere-transcribe-2.0`：2B FastConformer（RoPE + QK Norm + SwiGLU）+ GQA 解码器 + 编码器双时间头（10ms 边界 / 80ms CTC）；14 语种，HushBench 静音幻觉 0.00%（上代 48.71%），H100 vLLM 4,310 RTFx（Nano 8,120 RTFx）。
  - `Nanbeige/Nanbeige4.3-3B`：3B 非词表循环 Transformer，原生 512K 上下文，SFT 与 RL 间引入 33B 教师在线策略蒸馏（OPD）；41 项基准均分 50.67（Terminal-Bench 2.1 68.57、SWE-bench Pro 67.85、DeepSWE 21.24），Non-Thinking 19 项均分 32.96 仍超 ≤4B 思考基线。
  - `GensPI/Vidu-S3`：arXiv:2612.05429，Self-Replay Forcing 抑制长视频漂移；Avatar Pro 133B-A24B W4A8 / Mini 19B INT8 + 13B 精修器，Editing Pro 125B-A16B / Mini 12.8B + 6B 精修器；自报 Avatar 7 项基准与 RefVIE-Bench 均列第一。
  - `ACE-Music/ACE-Music-V1-Flash`：Qwen3.5-2B 改造成 8 Prelude + 8 Recurrent×2 + 8 Coda（32 有效层），配 5 层 DSpark 草稿模型 + 2B DiT + 卷积解码器，30.72s 窗口流式输出 48 kHz 立体声（30 语种、最长 10 分钟）；WildSongBench 综合 83.28 开源第一（SongBench 6.582、Q3O 4.791），RTX 5090 首音 4.4s。
- **外部 / 第三方与点赞复核**：
  - Open ASR Leaderboard v1.18.0（2026-12-04）：`cohere-transcribe-2.0` 9 集均分 4.97% WER（7 公开集 4.39%）居开源第一，FA-Bench 强制对齐与自对齐包揽前二。
  - Artificial Analysis：`Nanbeige4.3-3B` 智能指数 15（<20B 开源 #1），但单题平均输出约 121k token 偏长；`ACE Music v1` 云端托管版在 AA 音乐人声榜以 1,158 Elo 位列第一（需与本地 Flash 版区分）。
  - Rapidata 多步图像编辑榜：`Ideogram 4.6` 以 1,818 Elo 登顶（官方明确对应云端 Precise Edit，开源 Dev 管线有别）。
  - 公开点赞列表 `/api/models/<repo>/likers` 复核（2026-12-12）：五款入选模型页面点赞数与公开列表条数 100% 一致；2026 年 9 月及以后注册账号占比：`acemusic` 17.9%、`ideogram` 27.1%、`cohere` 36.7%、`vidu` 46.4%、`nanbeige` 54.6%（客观记录，不做推断）。
- **社区讨论概述（非原话）**：
  - `Ideogram-4.6-dev`：惊喜于官方放出 BF16 权重与 ComfyUI 工作流，同时讨论 Precise Edit 差异与出图质量调参。
  - `cohere-transcribe-2.0`：已迅速适配 audio.cpp、CrispASR 等 C++ 生态，讨论区同时报告中日文词级时间戳偶发漏字及临时补丁。
  - `Nanbeige4.3-3B`：社区 PR 合入跨循环 KV 缓存修复并省掉 5.5 GB 显存；另有个别实测反馈长工具返回偶发漏看及 Windows PowerShell 知识不足。
  - `Vidu-S3`：认可权重开源诚意，但质疑“消费级显卡实时”表述，社区尝试 1–2× RTX 5090 跑 Mini 版需 SM120 NVFP4 与磁盘缓存。
  - `ACE-Music-V1-Flash`：社区呼吁 OSI 开源协议，并已有 audio.cpp 原生 C++ 6 GB 以内显存实现。

## 素材来源与许可
| 素材 | 来源 / 许可 |
|---|---|
| 头像 `assets/proc/av_*.png` | 各组织 HF 头像（ideogram-ai、CohereLabs、Nanbeige、GensPI、ACE-Music） |
| 图表与架构图 | Manim 按模型卡、技术报告、Open ASR / AA / Rapidata 公开数据与自抓 HF API 数据重绘，画面注明出处 |
| 字体 | Windows 渲染环境使用 Microsoft YaHei + Consolas |
| 配音 | MiniMax 中国站 `speech-2.8-hd`（经已登录 `mmx` CLI 调用），音色 `male-qn-jingying`，语速 1.1 |

## 安全声明
周热榜期全程为本地只读调研，未在本机执行陌生仓库代码、未加载 pickle 权重、未下载大模型权重。所有脚本、文档与产物均不含任何密钥或凭证信息。
