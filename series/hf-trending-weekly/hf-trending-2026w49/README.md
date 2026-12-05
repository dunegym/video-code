# Hugging Face 本周热榜 Top 5 · 2026 第 49 周（12 月 5 日）

成片：`hf_trending_top5_w49.mp4`（1920×1080，30fps，烧录 60px 字幕，整片约 -16 LUFS）+ `hf_trending_top5_w49.srt`
封面：`cover.png`（1920×1080）/ `cover_4x3.png`（1440×1080）/ `cover_3x4.png`（1080×1440）；视频描述：`description.txt`
榜单快照：`https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true`，2026-12-05 17:01:47（北京时间，UTC+8）= 2026-12-05 01:01:47 PST（`raw/snapshot_time.txt`、`raw/trending_models.json`）。

## 榜单（跳过近两周已讲并合并衍生项后）
| # | 原榜 | 模型 | 类型 | 点赞 / 30 天下载 / 热度分 |
|---:|---:|---|---|---|
| 1 | #1 | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | image-text-to-text（35B-A3B 混合线性/稀疏注意 + 20B n-gram，Apache-2.0） | 4,605 / 33,535 / 4,157 |
| 2 | #2 | [Amazon-FMR/Ergo](https://huggingface.co/Amazon-FMR/Ergo) | text-generation（1.1T-A55B 代码与智能体 MoE，MXFP4 626 GB，定制开源商用许可） | 2,278 / 17,772 / 1,876 |
| 3 | #3 | [baidu/Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG) | image-text-to-text（基于 DeepSeek-OCR 的 0.5B 激活图转 SVG，6.69 GB，MIT） | 1,844 / 23,118 / 1,533 |
| 4 | #7 | [kandinskylab/Kandinsky-ImageSR-2.0](https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0) | image-to-image（无提示词 ×1/×2/×4 扩散超分，8.13 GB，MIT + FLUX VAE Apache-2.0） | 729 / 8,980 / 436 |
| 5 | #8 | [ibm-granite/granite-docling-v2-2b](https://huggingface.co/ibm-granite/granite-docling-v2-2b) | image-text-to-text（2.2B 端到端 DocLang 文档解析 + 3 层 MTP，5.38 GB，Apache-2.0） | 517 / 9,540 / 400 |

### 去重、合并与顺延记录
- **同模型衍生仓库合并**：
  - `Qwen/Qwen4-35B-A3B`（#1）合并 Top 40 内 7 个衍生仓：`unsloth/Qwen4-35B-A3B-GGUF`（#4）、`Qwen/Qwen4-35B-A3B-FP8`（#10）、`AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF`（#14）、`orcarouter/Qwen4-35B-A3B-abliterated-GGUF`（#17）、`OpenUncensored/Qwen4-35B-A3B-Uncensored`（#23）、`OBLITERATUS/Qwen4-35B-A3B-OBLITERATED`（#35）、`strata-engine/Qwen4-35B-A3B-Strata`（#38）。
  - `Amazon-FMR/Ergo`（#2）合并 `OpenUncensored/Ergo-Uncensored`（#29）。
- **近两周已详细介绍，本周一笔带过并顺延**：
  - `thinkingmachines/Inkling-2-Mini`（原榜 #5，点赞 3,982，合并 #21/#25）— w47 #1 已详细介绍。
  - `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`（原榜 #6，点赞 1,250，30 天下载 1,053,547）— w48 #2 已详细介绍且已完成独立上机实测。
- **顺延的下一名**：`google/cellgemma-e4b`（原榜 #9，点赞 529，热度分 373）、`google/medgemma-2-26B-A4B-it`（#12）、`alesha-pro/Looped-Qwen3.8-Flash-Next`（#13）、`openbmb/MiniCPM5-15B-A2.5B`（#15）。
- **上周（w48）前五本周去向**：
  - `SulphurAI/Sulphur-3`：w48 #1（原榜 #3）→ 本周原榜 #28（点赞 1,392→1,448，30 天下载 539,421→1,239,801）
  - `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`：w48 #2（原榜 #4）→ 本周原榜 #6（点赞 655→1,250，30 天下载 382,546→1,053,547）
  - `inworld/voice-isolator`：w48 #3（原榜 #6）→ 退出 Top 40（当前点赞 910，30 天下载 46,059）
  - `llamaindex/OCRia-nano-1`：w48 #4（原榜 #8）→ 退出 Top 40（当前点赞 506，30 天下载 26,021）
  - `nvidia/Nemotron-Labs-Image-30B-A3B`：w48 #5（原榜 #9）→ 本周原榜 #36（点赞 348→537，30 天下载 1,692→4,168）

## 本周本地部署实测队列与排除原因
| 模型 | 是否纳入实测 | 理由 / 实测方向 |
|---|---|---|
| `Qwen/Qwen4-35B-A3B` | **纳入**（`bench/qwen4-35b-a3b/`） | Apache-2.0，社区已有 Unsloth GGUF / Strata 量化，单卡 16–24 GB 可跑；实测多档 GGUF、引擎对比、KV 量化、128K 长上下文衰减与 12/16/24 GB 显存红线 |
| `Amazon-FMR/Ergo` | **排除** | 1.1T 总参数（55B 激活），MXFP4 权重即达 626 GB（BF16 2.22 TB），官方推荐 8×H200 节点，远超消费级单卡（12–24 GB）部署门槛 |
| `baidu/Unlimited-SVG` | **纳入**（`bench/unlimited-svg/`） | 6.69 GB BF16（0.5B 激活 MoE，MIT），12–16 GB 单卡轻松部署；实测 Transformers vs vLLM 速度/显存、不同温度与图类矢量化效果 |
| `kandinskylab/Kandinsky-ImageSR-2.0` | **纳入**（`bench/kandinsky-imagesr-2.0/`） | 8.13 GB BF16（MIT）且有官方量化/ComfyUI 节点，12–16 GB 单卡可跑；实测 ×1/×2/×4 耗时、编译/量化对比、显存峰值与 Creativity 0/4/8 效果 |
| `ibm-granite/granite-docling-v2-2b` | **纳入**（`bench/granite-docling-v2-2b/`） | 5.38 GB BF16（Apache-2.0），8–12 GB 单卡即可运行；实测 Transformers vs vLLM、MTP 3-token 投机加速、多任务提示与真实中英/表格/公式解析效果 |

## 研究证据分层（画面中均已标注）
- **官方自报**：
  - `Qwen/Qwen4-35B-A3B`：40 层 `10×(3×Gated DeltaNet + 1×Qwen Sparse Attention)`，35B-A3B + 20B n-gram + 2B MTP，原生 1M 上下文；官方图 DeepSWE v1.1 61.8、NL2Repo 51.7、Work360 42.9、Chartography 27.8、VideoIndex 52.9。
  - `Amazon-FMR/Ergo`：1.1T-A55B（256 路由+1 共享专家），MXFP4 626 GB / MXFP8 1.17 TB / BF16 2.22 TB；官方表 DeepSWE 74.2、FrontierSWE v2 31.5、Terminal-Bench 4.0 46.2；Bedrock >400 tok/s（$1/$3 per 1M）。
  - `baidu/Unlimited-SVG`：基于 DeepSeek-OCR，DeepEncoder 将 2048×2048 压缩为 1,024 视觉 token，12 层 64 专家 MoE 激活 0.5B；无官方定量基准表。
  - `kandinskylab/Kandinsky-ImageSR-2.0`：7.39 GiB BF16 DiT + FLUX.1-schnell VAE，预烘焙零文本条件与 26 步视觉调制；H100 80GB 1024² 输入编译后 ×1 0.172s / ×2 1.46s / ×4 4.04s（峰值 9.35 GiB）。
  - `ibm-granite/granite-docling-v2-2b`：SigLIP2 (414M) + Granite 4.0 (1.46B) + 3 层 MTP (208M)；10 基准 20,502 页 DocLang 重标真值综合 1−NED 95.8%，H100 vLLM + MTP 10.1 页/秒（无 MTP 6.8 页/秒）。
- **外部 / 第三方与点赞复核**：
  - Artificial Analysis（2026-12-05 查询）：`Qwen4-35B-A3B (Xhigh)` 智能指数 25.0（4B–40B 开源中位数 11），AutomationBench-AA 57.9%，但总输出 175M token（中位 95.9M）偏长；`Amazon Ergo` 智能指数 38（v5.0.2），位居美系开源前列。其余三款垂类模型未收录于 AA 通用榜。
  - 公开点赞列表 `/api/models/<repo>/likers` 复核（2026-12-05）：五款入选模型页面点赞数与公开列表条数 100% 一致，2026 年 9 月及以后注册账号占比 18.4%–25.9%，无异常集中。
- **社区讨论概述（非原话）**：
  - `Qwen4-35B-A3B`：讨论区已有单卡 16GB RTX 5060 Ti 跑 40+ tok/s 与纯 CPU 24–32 tok/s 报告，也有反馈部分小语种回退和 `</parameter>` 截断 bug。
  - `Amazon-FMR/Ergo`：关注 8×H200 部署教程、2-bit 391 GiB 压缩极限，及安全测试与剪枝诉求。
  - `baidu/Unlimited-SVG`：称赞 2D 背景生成，同时有复杂图质量一般评价与代码使用 `eval` 的安全提醒。
  - `kandinskylab/Kandinsky-ImageSR-2.0`：关注 GGUF/ComfyUI 支持、低显存 tiling 及高 Creativity 改变文字细节的取舍。
  - `ibm-granite/granite-docling-v2-2b`：讨论区请求 llama.cpp GGUF 转换，并报告倾斜书页扫描偶发漏字与连字符断词偏差。

## 素材来源与许可
| 素材 | 来源 / 许可 |
|---|---|
| 头像 `assets/proc/av_*.png` | 各组织 HF 头像（Qwen、Amazon-FMR、baidu、kandinskylab、ibm-granite） |
| 图表与架构图 | Manim 按模型卡、技术报告、AA 评测与自抓 HF API 数据重绘，画面注明出处 |
| 字体 | Windows 渲染环境使用 Microsoft YaHei + Consolas |
| 配音 | MiniMax 中国站 `speech-2.8-hd`（经已登录 `mmx` CLI 调用），音色 `male-qn-jingying`，语速 1.1 |

## 安全声明
周热榜期全程为本地只读调研，未在本机执行陌生仓库代码、未加载 pickle 权重、未下载大模型权重。所有脚本、文档与产物均不含任何密钥或凭证信息。
