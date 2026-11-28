"""生成 2026 第 48 周 Hugging Face 周热榜 data.json。"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "raw" / "trending_models.json"
SNAP = ROOT / "raw" / "snapshot_time.txt"

trd_list = json.loads(RAW.read_text(encoding="utf-8"))
trd = {m["id"]: (i + 1, m) for i, m in enumerate(trd_list)}

def meta(repo_id):
    pos, m = trd[repo_id]
    return {
        "trending_position": pos,
        "likes": m.get("likes", 0),
        "downloads_30d": m.get("downloads", 0),
        "trendingScore": m.get("trendingScore", 0),
        "createdAt": m.get("createdAt"),
        "pipeline_tag": m.get("pipeline_tag"),
    }

data = {
    "snapshot": {
        "time": SNAP.read_text(encoding="utf-8").strip(),
        "endpoint": "https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true",
        "dedup_policy": "近两周（w46、w47）已详细介绍的模型本周一笔带过，详细介绍名额向后顺延；同一模型的量化/GGUF/去审查等衍生仓库并入原模型，只介绍最靠前的一项。",
        "skipped_recent": [
            "thinkingmachines/Inkling-2-Mini（原榜 #1，点赞 6,514，近 30 天下载 155,741）— w47 #1 已详细介绍，本周一笔带过；Top 40 内并入其 6 个衍生仓库：unsloth GGUF (#2)、AtomicChat Uncensored GGUF (#5)、ISTA-DASLab GSQ-RCO GGUF (#10)、strata-engine Strata (#11)、orcarouter abliterated GGUF (#19)、OpenUncensored (#39)",
            "Lightricks/LTX-2.5（原榜 #7，点赞 13,758，近 30 天下载 3,080,701）— w46 #3、w47 #5 已连续详细介绍，本周一笔带过",
        ],
        "not_merged": [
            "SulphurAI/Sulphur-3（原榜 #3）是基于 MiniMax H3 视频模型的社区微调与 RL 衍生版，且 MiniMax-H3 视频原模型近两周未曾详细介绍（w46 为文生图 H3-Image，w47 为 Sentinel7 社区 LoRA 合集），独立入选",
            "prism-ml/Ternary-Bonsai-2.5-27B-GGUF（原榜 #4）是 Prism ML 针对智能体任务重新训练/压缩的 1.76-bit 三值模型（含 Hadamard 旋转与 MTP 草稿头），不是常规 PTQ 量化封装，不并入 Qwen/Qwen3.8-27B",
            "thinkingmachines/Inkling-2-Small（原榜 #35）是同系列更大尺寸模型，不并入 Inkling-2-Mini",
        ],
        "runners_up": [
            "sand-ai/MAGI-2-preview（原榜 #12，点赞 377，热度分 179）",
            "apple/DepthPro2（原榜 #13，点赞 1,369，热度分 170）",
            "kandinskylab/Kandinsky-ImageSR-2.0（原榜 #14，点赞 209，热度分 164）",
            "baidu/ERNIE-5.5-Flash-Preview（原榜 #15，点赞 394，热度分 113.5）",
        ],
        "w47_followup": [
            "thinkingmachines/Inkling-2-Mini：w47 #1 → 本周原榜 #1（点赞 1,101→6,514，30 天下载 136→155,741，衍生仓库占 Top 40 共 6 席）",
            "higurashi-ai/Haru-4B：w47 #2 → 本周原榜 #38（点赞 5,711→1,080，上周发现热榜计数与公开列表 801 条不符，本周计数已回落至正常区间；30 天下载 7,323→10,879）",
            "harness-hub/Qwen3.8-27B-pi-adapted：w47 #3 → 本周原榜 #23（点赞 835→1,196，30 天下载 1,874→4,362）",
            "Sentinel7/h3：w47 #4 → 本周原榜 #20（点赞 563→2,274，30 天下载仍为 0）",
            "Lightricks/LTX-2.5：w47 #5 → 本周原榜 #7（点赞 12,843→13,758，30 天下载 3,000,544→3,080,701）",
        ],
    },
    "items": {
        "sulphur": {
            "rank": 1,
            "name": "Sulphur-3",
            "org": "SulphurAI",
            "repo": "SulphurAI/Sulphur-3",
            "url": "https://huggingface.co/SulphurAI/Sulphur-3",
            "type": "视频生成 · MiniMax H3 去限制社区微调（含 RL LoRA 与 Corrector）",
            **meta("SulphurAI/Sulphur-3"),
            "merged": [],
            "facts": {
                "created": "2026-10-31 创建，2026-11-21 更新；早期经讨论区反馈曾需审批/捐赠获取，近期全面公开",
                "base": "MiniMaxAI/MiniMax-H3 视频与音频生成底座",
                "files": {
                    "s3.safetensors": "40.23 GB（主推，合并 RL LoRA）",
                    "s3_raw.safetensors": "40.23 GB（未合 RL LoRA）",
                    "s3_raw_lora.safetensors": "4.77 GB（可叠到其他 H3 模型）",
                    "s3_corrector.safetensors": "7.99 GB（可选画质/伪影校正，配 ComfyUI 节点）",
                    "quantized": "int8 20.95 GB / w4a8 11.43 GB",
                },
                "license": "MiniMax H3 Community License（承袭底座条款）",
                "safety_note": "仓库主打去审查视频生成，本片仅说明文件结构与热度机制，不展示任何样例。",
            },
            "likes_check": {
                "displayed_likes": 1392,
                "listed_total": 1392,
                "share_since_aug": 36.5,
                "share_since_nov": 27.5,
            },
            "self_reported": [],
            "third_party": {"Artificial Analysis": "未收录（社区去审查微调模型）"},
            "community": [
                "讨论区早期集中在审批周期与捐赠通道（#13、#15、#17–#19），公开后关注商用边界（#24）、int8 量化（#22）与 Ref2VA 变体（#21）。均为概述。"
            ],
            "sources": ["https://huggingface.co/SulphurAI/Sulphur-3"],
        },
        "bonsai": {
            "rank": 2,
            "name": "Ternary-Bonsai-2.5-27B-GGUF",
            "org": "prism-ml",
            "repo": "prism-ml/Ternary-Bonsai-2.5-27B-GGUF",
            "url": "https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF",
            "type": "text-generation · 1.76-bit 三值量化智能体模型（Apache-2.0）",
            **meta("prism-ml/Ternary-Bonsai-2.5-27B-GGUF"),
            "merged": [],
            "facts": {
                "created": "2026-11-24 发布，底座 Qwen3.8-27B 混合注意力架构（262K 上下文）",
                "format": "权重取值 {-1, 0, +1}，每 128 权重共享一个 FP16 缩放；离线分块 Hadamard 旋转，1.76 bits/weight，PTQ1_0 仅 5.93 GB（FP16 为 53.8 GB，压缩约 9×）",
                "packings": "PTQ1_0 (5.93 GB, PrismML fork 最快)、PQ2_0 (7.25 GB, Metal/MLX)、Q2_0 (7.67 GB, 上游原版 llama.cpp b11556+ 直接运行)",
                "mtp": "MTP 变体内置多 token 预测草稿头，NVIDIA GPU 解码提速 1.5–1.8×，H200/B200/RTX 5090 可达 300+ tok/s",
                "license": "Apache-2.0；另有 MLX 2-bit 文本版与可选视觉 mmproj 文件",
            },
            "likes_check": {
                "displayed_likes": 655,
                "listed_total": 655,
                "share_since_aug": 26.7,
                "share_since_nov": 16.9,
            },
            "self_reported": {
                "note": "全部来自模型卡与白皮书（官方自报，thinking 模式 xhigh，统一口径对比 FP16 与低比特 GGUF）",
                "tool_calling": {
                    "FP16 (53.8 GB)": 77.7,
                    "Bonsai 2.5 (5.93 GB)": 77.2,
                    "IQ3_XXS (10.1 GB)": 75.3,
                    "UD-IQ2_XS (7.6 GB)": 75.3,
                    "Bonsai 2 (5.93 GB)": 67.0,
                },
                "agentic_coding": {
                    "Terminal-Bench 2.1": {"FP16": 70.8, "Bonsai 2": 52.8, "Bonsai 2.5": 60.1},
                    "SWE-bench Verified": {"FP16": 80.6, "Bonsai 2": 60.8, "Bonsai 2.5": 75.6},
                    "DeepSWE": {"FP16": 30.1, "Bonsai 2": 0.0, "Bonsai 2.5": 27.0},
                },
                "appworld": {"FP16": 93.2, "Bonsai 2": 51.2, "Bonsai 2.5": 90.5},
                "general_avg": {"FP16": 84.32, "Bonsai 2.5": 82.12, "IQ3_XXS": 81.72, "Bonsai 2": 81.55},
                "speed_mtp_tok_s": {"RTX 5090": 312, "B200": 309, "H200": 306, "RTX 4090": 204, "M4 Pro": 29.2},
            },
            "third_party": {"Artificial Analysis": "未收录（2026-11-28 检查返回 404）"},
            "community": [
                "讨论区有多份消费级 8–10 GB 显卡实测：RTX 3070 8GB 64K 上下文约 42.7 tok/s（#20），RTX 3080 10GB 约 140 tok/s（#17），8GB 笔记本卡 PTQ1_0+MTP 跑通本地编程代理（#14）；需加 -np 1 避免多槽 KV 占满显存（#1）；有人反馈 HF 页面的 Ollama 快捷链接误指向 PQ2_0（#23）。均为社区自述概述。"
            ],
            "sources": [
                "https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF",
                "https://github.com/PrismML-Eng/Bonsai-demo",
            ],
        },
        "inworld": {
            "rank": 3,
            "name": "voice-isolator",
            "org": "inworld",
            "repo": "inworld/voice-isolator",
            "url": "https://huggingface.co/inworld/voice-isolator",
            "type": "audio-to-audio · 48 kHz 全频带人声分离（Apache-2.0）",
            **meta("inworld/voice-isolator"),
            "merged": [],
            "facts": {
                "created": "2026-11-14 发布，上周原榜 #8 候补，本周升至 #6（去重后 #3）",
                "arch": "48 kHz STFT（10 ms 帧）切 46 个不等宽频带（低频细、高频宽）；7 层双路径块交替排布：4 层时频注意力 + 3 层时频 Mamba（state 16）；输出有界复数掩码加残差",
                "checkpoints": "离线版 64.0M（每帧看整段 8s 块，2s 重叠）；实时流式版 58.2M（因果结构，20 ms 前瞻，算法延迟 63 ms）",
                "data": "约 10,000 小时多语种音频训练，目标只做降噪分离：去掉音乐、环境声与干扰人声，保留笑声、呼吸与原有音量，不凭空补全缺失频段（修复留到 v2）",
                "license": "Apache-2.0（代码与权重）",
            },
            "likes_check": {
                "displayed_likes": 1018,
                "listed_total": 1018,
                "share_since_aug": 28.8,
                "share_since_nov": 24.8,
            },
            "self_reported": {
                "note": "Inworld VIBE v0 全频带降噪榜（官方自报）：Inworld 维护榜单并据此挑检查点，5,502 条内部评测集未公开；差距 < 0.03 视为平手",
                "vibe_denoising": [
                    ["Inworld 离线版 (64M)", 0.768, True],
                    ["Inworld 实时版* (58M)", 0.718, True],
                    ["ClearerVoice MossFormer2", 0.695, False],
                    ["resemble-enhance", 0.646, False],
                    ["FastEnhancer-L 48k*", 0.589, False],
                    ["DeepFilterNet3*", 0.510, False],
                ],
            },
            "third_party": {"Artificial Analysis": "不适用（音频降噪模型，暂无公开独立第三方总榜）"},
            "community": [
                "讨论区有人核对了参数量准确（#2），也有用户反馈强混响场景吃力（#3）以及部分环境推理偏慢（#1）。均为概述。"
            ],
            "sources": [
                "https://huggingface.co/inworld/voice-isolator",
                "https://github.com/inworld-ai/voice-isolator/blob/main/bench/README.md",
            ],
        },
        "ocria": {
            "rank": 4,
            "name": "OCRia-nano-1",
            "org": "llamaindex",
            "repo": "llamaindex/OCRia-nano-1",
            "url": "https://huggingface.co/llamaindex/OCRia-nano-1",
            "type": "image-to-text · 8.1M 纯 CPU 文档解析管线（LiteParse）",
            **meta("llamaindex/OCRia-nano-1"),
            "merged": [],
            "facts": {
                "created": "2026-11-03 创建，从 4B 文档视觉模型 OCRia-1 蒸馏而来，参数仅 1/500（8.1M）",
                "pipeline": "OCR 栈 3.9M（0.08M 行检测 + 0.04M 语种路由 + 4 个 CTC 识别器：拉丁/中日韩/阿拉伯希伯来/17种世界文字）+ 4.27M LayoutNet（6 层文本单元 Transformer + CNN 图像分支，输出表格与 13 类版面）",
                "runtime": "作为 LiteParse 默认引擎运行在 ONNX Runtime（CLI/Python/Node）和浏览器 WebAssembly（tract）",
                "speed": "16 vCPU 达 27.8 页/秒，单核 426 ms/页（约 Tesseract 的 2 倍速）；WASM 单线程约 1–4 秒/页",
                "license": "LiteParse 为 Apache-2.0，但模型权重采用定制 Open RAIL-M：研究、个人及年营收与融资均低于 200 万美元的商业免费；超限或做竞品 OCR 服务需商业授权",
            },
            "likes_check": {
                "displayed_likes": 371,
                "listed_total": 371,
                "share_since_aug": 31.8,
                "share_since_nov": 27.2,
            },
            "self_reported": {
                "note": "技术报告评测（官方自报，16 vCPU 同机测试；ParseBench-2 为 LlamaIndex 自建基准，另含第三方 OmniParseBench 与 olmOCR-bench）",
                "parsebench2": [
                    ["LiteParse + OCRia-nano-1", 59.2, 27.8],
                    ["Indra 1.1.2 (CPU)", 55.1, 29.6],
                    ["Marker 2.2.0 fast (CPU)", 52.5, 24.7],
                    ["LiteParse + Tesseract", 48.7, 14.2],
                ],
                "teacher_gap": {
                    "Overall": [59.2, 87.0],
                    "Tables": [59.5, 89.9],
                    "Layout": [72.4, 89.2],
                    "Charts": [3.1, 77.4],
                },
            },
            "third_party": {"Artificial Analysis": "不适用（轻量 CPU OCR 管线，无 AA 页面）"},
            "community": ["讨论区目前仅有 1 条请求官方 Spaces 演示的帖子（#1）。"],
            "sources": [
                "https://huggingface.co/llamaindex/OCRia-nano-1",
                "https://github.com/run-llama/liteparse",
            ],
        },
        "nemotron": {
            "rank": 5,
            "name": "Nemotron-Labs-Image-30B-A3B",
            "org": "nvidia",
            "repo": "nvidia/Nemotron-Labs-Image-30B-A3B",
            "url": "https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B",
            "type": "text-to-image · 30B-A3B 自回归文生图（NVIDIA 非商许可）",
            **meta("nvidia/Nemotron-Labs-Image-30B-A3B"),
            "merged": [],
            "facts": {
                "created": "2026-09-24 创建，2026-11-25 更新，是 NVIDIA Pixel as Code（Nemotron-Labs-VisualCreation）框架中首个公开的图像生成权重",
                "arch": "从 Nemotron 3 Nano 初始化的自回归 MoE 图像生成器，总参 30B、激活 3B；配套 642M Leech-lattice 离散视觉分词器（16×16 patch，196,560 固定码本）",
                "train": "渐进式中期训练 + GRPO 强化学习提升语义对齐与文字渲染；直接预测离散视觉 token 而非扩散去噪",
                "release_scope": "当前仅开源 Image-30B-A3B 与视觉分词器（32 个 safetensors 分片，参考脚本用 4×H100 80GB）；智能体 Harness 与 VisionCode（30B/120B）仍在法务审批中",
                "license": "NVIDIA OneWay Noncommercial License（仅限非商业用途）",
            },
            "likes_check": {
                "displayed_likes": 348,
                "listed_total": 348,
                "share_since_aug": 33.3,
                "share_since_nov": 26.7,
            },
            "self_reported": {
                "note": "论文与模型卡评测（官方自报）：注意多任务大表对应完整 VisualCreation 系统最佳配置，非单模型裸跑结果",
                "benchmarks": {
                    "GenEval": {"VisualCreation": 92.86, "GPT Image 2": 89.0, "FLUX.2 Dev": 87.0},
                    "LongTextBench": {"VisualCreation": 97.98, "GPT Image 2": 96.0, "FLUX.2 Dev": 96.3},
                    "WISE Verified": {"VisualCreation": 91.5, "Nano Banana Pro": 87.6, "FLUX.2 Dev": 56.5},
                    "BizGenEval": {"VisualCreation": 86.0, "GPT Image 2": 83.2, "FLUX.2 Dev": 4.9},
                },
                "tokenizer": {
                    "PSNR_dB": [29.57, 26.08],
                    "SSIM": [0.834, 0.781],
                    "encode_ms_A100": [41.30, 294.53],
                    "decode_ms_A100": [37.10, 405.46],
                },
            },
            "third_party": {"Artificial Analysis": "未收录（2026-11-28 检查返回 404）"},
            "community": ["讨论区目前仅有 1 条请求 Spaces 演示的帖子（#1），官方提供静态 Gallery 展示页。"],
            "sources": [
                "https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B",
                "https://fuxiaoliu-nemotron-labs-visualcreation-gallery.static.hf.space/index.html",
            ],
        },
    },
}

out = ROOT / "data.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", out, "items:", list(data["items"].keys()))
