# Hugging Face 本周热榜 Top 5 · 2026 第 48 周（11 月 28 日）

成片：`hf_trending_top5_w48.mp4`（1920×1080，30fps，409.4 秒 ≈ 6:49，烧录 60px 字幕，整片约 -16 LUFS）+ `hf_trending_top5_w48.srt`
封面：`cover.png`（1920×1080）/ `cover_4x3.png`（1440×1080）/ `cover_3x4.png`（1080×1440），缩略预览在 `build_covers/`；视频描述：`description.txt`
榜单快照：`https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true`，2026-11-28 17:01:09（北京时间，UTC+8）= 2026-11-28 01:01:09 PST（`raw/snapshot_time.txt`、`raw/trending_models.json`）。

## 榜单（跳过近两周已讲并合并衍生项后）
| # | 原榜 | 模型 | 类型 | 点赞 / 30 天下载 / 热度分 |
|---:|---:|---|---|---|
| 1 | #3 | [SulphurAI/Sulphur-3](https://huggingface.co/SulphurAI/Sulphur-3) | 视频生成（MiniMax H3 去限制社区微调，含 RL LoRA 与校正器） | 1,392 / 539,421 / 588 |
| 2 | #4 | [prism-ml/Ternary-Bonsai-2.5-27B-GGUF](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF) | text-generation（1.76-bit 三值智能体模型，Apache-2.0） | 655 / 382,546 / 555 |
| 3 | #6 | [inworld/voice-isolator](https://huggingface.co/inworld/voice-isolator) | audio-to-audio（48 kHz 全频带人声分离，Apache-2.0） | 1,018 / 20,510 / 418 |
| 4 | #8 | [llamaindex/OCRia-nano-1](https://huggingface.co/llamaindex/OCRia-nano-1) | image-to-text（8.1M 纯 CPU / WASM 文档解析管线，LiteParse） | 371 / 626 / 267 |
| 5 | #9 | [nvidia/Nemotron-Labs-Image-30B-A3B](https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B) | text-to-image（30B-A3B 自回归文生图，NVIDIA 非商业许可） | 348 / 1,692 / 255 |

### 去重、合并与顺延记录
- **近两周已详细介绍，本周一笔带过并顺延**：
  - `thinkingmachines/Inkling-2-Mini`（原榜 #1，点赞 6,514，30 天下载 155,741）— w47 #1 已详细介绍；本周 Top 40 内并入其 6 个衍生仓库：`unsloth/Inkling-2-Mini-GGUF`（#2）、`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`（#5）、`ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF`（#10）、`strata-engine/Inkling-2-Mini-Strata`（#11）、`orcarouter/Inkling-2-Mini-abliterated-GGUF`（#19）、`OpenUncensored/Inkling-2-Mini-Uncensored`（#39）。
  - `Lightricks/LTX-2.5`（原榜 #7，点赞 13,758，30 天下载 3,080,701）— w46 #3、w47 #5 已连续详细介绍。
- **未合并判定**：
  - `SulphurAI/Sulphur-3`（#3）是基于 MiniMax-H3 视频模型的社区微调与 RL 版本；MiniMax-H3 视频原模型近两周未曾详细介绍（w46 为文生图 H3-Image，w47 为 Sentinel7 社区 LoRA 合集），独立入选。
  - `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`（#4）是 Prism ML 面向智能体任务优化的 1.76-bit 三值模型（含离线 Hadamard 旋转与 MTP 草稿头），不是常规 PTQ 量化封装，不并入 `Qwen/Qwen3.8-27B`。
  - `thinkingmachines/Inkling-2-Small`（#35）是同系列更大尺寸模型，不并入 Mini。
- **顺延的下一名**：`sand-ai/MAGI-2-preview`（原榜 #12，点赞 377，热度分 179）、`apple/DepthPro2`（#13）、`kandinskylab/Kandinsky-ImageSR-2.0`（#14）、`baidu/ERNIE-5.5-Flash-Preview`（#15）。
- **上周（w47）前五本周去向**：
  - `thinkingmachines/Inkling-2-Mini`：w47 #1 → 本周原榜 #1（点赞 1,101→6,514，30 天下载 136→155,741）
  - `higurashi-ai/Haru-4B`：w47 #2 → 本周原榜 #38（点赞 5,711→1,080，上周记录的展示数与列表 801 条不一致已回落修正；30 天下载 7,323→10,879）
  - `harness-hub/Qwen3.8-27B-pi-adapted`：w47 #3 → 本周原榜 #23（点赞 835→1,196，30 天下载 1,874→4,362）
  - `Sentinel7/h3`：w47 #4 → 本周原榜 #20（点赞 563→2,274，30 天下载仍为 0）
  - `Lightricks/LTX-2.5`：w47 #5 → 本周原榜 #7（点赞 12,843→13,758，30 天下载 3,000,544→3,080,701）

## 研究证据分层（画面中均已标注）
- **官方自报**：
  - `SulphurAI/Sulphur-3`：模型卡与 HF API 文件清单（`s3.safetensors` 40.23 GB、int8 20.95 GB、w4a8 11.43 GB、`s3_corrector.safetensors` 7.99 GB），无官方评测表。
  - `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`：模型卡与白皮书（xhigh 思考模式）：5 项工具调用均分 77.2 vs FP16 77.7（AppWorld 51.2→90.5）；编程代理达 FP16 的 90%（DeepSWE 0→27.0、SWE-bench Verified 60.8→75.6、Terminal-Bench 2.1 52.8→60.1）；MTP+内核在 RTX 5090/B200/H200 解码达 306–312 tok/s。
  - `inworld/voice-isolator`：模型卡与 GitHub `bench/README.md`：VIBE v0 全频带降噪分离线版 0.768、实时版 0.718、MossFormer2 0.695、resemble-enhance 0.646、DeepFilterNet3 0.510。官方明确披露 VIBE 由 Inworld 自建、5,502 条内部集未公开，且差距 <0.03 视为平手（实时版与 MossFormer2 打平）。
  - `llamaindex/OCRia-nano-1`：模型卡与技术报告：16 vCPU 吞吐 27.8 页/秒（单核 426 ms/页）；ParseBench-2 59.2（Indra 55.1、Marker 52.5、Tesseract 48.7），但图表仅 3.1，离 4B 教师模型 OCRia-1（87.0，图表 77.4）有明显差距。
  - `nvidia/Nemotron-Labs-Image-30B-A3B`：模型卡与论文：642M Leech 格分词器 PSNR 29.57 dB（Emu3.5 IBQ 26.08 dB），A100 编解码 41.3 / 37.1 ms；GenEval 92.86、LongTextBench 97.98、BizGenEval 86.0 为完整 VisualCreation 系统最佳配置，目前 Harness 与 VisionCode 尚在法务审批中。
- **外部 / 第三方与点赞复核**：
  - Artificial Analysis（2026-11-28 查询）：`Ternary-Bonsai-2.5-27B` 与 `Nemotron-Labs-Image-30B-A3B` 均返回 404（未收录）；其余三项不适用常规 LLM/图像总榜。
  - 公开点赞列表 `/api/models/<repo>/likers` 复核（2026-11-28）：五个入选模型页面点赞数与公开列表条数 **100% 一致**；2026 年 8 月及以后注册账号占比在 26.7%–36.5% 之间，未见异常集中。
- **社区讨论概述（非原话）**：
  - `Sulphur-3`：早期聚焦审批与捐赠获取，公开后关注商用边界与 int8/Ref2VA 变体。
  - `Ternary-Bonsai-2.5-27B-GGUF`：多位社区用户在 8–10 GB 消费卡（RTX 3070/3080、RX 6600、8GB 笔记本）跑通本地代理；已知需加 `-np 1` 防多槽 KV 爆显存，HF 的 Ollama 快捷链接误指 PQ2_0。
  - `voice-isolator`：社区确认参数量属实，另反馈强混响场景吃力与部分环境速度偏慢。
  - `OCRia-nano-1` / `Nemotron-Labs-Image-30B-A3B`：讨论区各有 1 条请求 Spaces 演示的帖子。

## 实测情况
本周未调用在线 Space，也未在本机或 Colab 加载大模型权重（`Sulphur-3` 40 GB 且含去限制内容；`Nemotron-Labs-Image-30B-A3B` 参考配置为 4×H100 80GB；其余模型无官方免费 Space）。画面图表与数据全部基于模型卡、技术文档、官方基准说明与自抓 HF API 数据重绘并注明出处。

## 素材来源与许可
| 素材 | 来源 / 许可 |
|---|---|
| 头像 `assets/proc/av_*.png` | 各组织 HF 头像（SulphurAI、prism-ml、inworld、llamaindex、nvidia）；Inworld 白色透明 Logo 叠于暗底 `#161B22` |
| 图表与架构图 | Manim 按模型卡、VIBE 基准 SVG/说明、HF API 文件清单与点赞列表重绘，画面注明出处 |
| 字体 | Windows 渲染环境使用 Microsoft YaHei + Consolas（备选 Linux 环境为 Noto Sans CJK SC，SIL OFL） |
| 配音 | MiniMax 中国站 `speech-2.8-hd`（经已登录 `mmx` CLI 调用），音色 `male-qn-jingying`，语速 1.1，未使用兜底 |

下载了但未直接嵌入成片的调研文件：`raw/cards/*_README.md`、`*_discussions.json`、`inworld_bench.md`、`inworld_board.svg`、`*_meta.json`。

## 安全声明
全程只读调研：未执行任何模型仓库代码，未加载 pickle 权重，未下载模型大权重；`minimax_client.py` 仅调用已登录 `mmx` CLI，代码、日志与文档均不含密钥、token 或凭据路径。`SulphurAI/Sulphur-3` 涉及去限制视频生成，本片仅说明仓库结构、量化文件与协议边界，不展示任何样例。

## 旁白、字幕与流水线
- `tts.py` 按句合成（`LEAD=0.25s`、`INTER_SENT=0.38s`、`TAIL=0.65s`），确保句间停顿清晰长于句内短语停顿；句内按标点断行并结合音频能量谷值对齐时间轴；多音字与英文名通过 `pronunciation_dict` 校正。
- 流水线：`build_data.py` → `data.json` → `script.py` → `tts.py`（`timing.json` + `audio/`）→ `prep_assets.py` → `scenes.py` + `render.sh`（Manim 1080p30）→ `sheet.py`（`build_chk/`）→ `assemble.py`（60px ASS 字幕 + `hf_trending_top5_w48.srt` + `-16 LUFS` + x264 crf20 faststart）→ `checkcut.py`（`build_chk_final/`）；封面 `make_covers.py .`。
- 环境：conda 环境 `video`（`E:\Runtime\anaconda\envs\video`，含 manim、Pillow、av、numpy），ffmpeg / ffprobe，mmx CLI。
