# Ternary Bonsai 2.5 27B · Colab L4 消费级部署与推理性能实测（2026-11-28）

从 2026 第 48 周 Hugging Face 热榜视频（`hf-trending-2026w48`）挑选原榜 #4 / 去重 #2 的 [`prism-ml/Ternary-Bonsai-2.5-27B-GGUF`](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF)（1.76-bit 三值量化 27B 智能体，5.93 GB，Apache-2.0），在 Google Colab **NVIDIA L4**（23,034 MiB 显存、Ada Lovelace `sm_89`、300 GB/s 带宽、72W TDP）上进行真实部署与系统化性能压测。

## 产物清单
- 成片：`ternary_bonsai_2_5_27b_colab_l4.mp4`（1920×1080，30fps，烧录 60px ASS 字幕，-16 LUFS）+ `ternary_bonsai_2_5_27b_colab_l4.srt`
- 封面：`cover.png`（1920×1080）、`cover_4x3.png`（1440×1080）、`cover_3x4.png`（1080×1440）
- 数据与代码：`data.json`、`script.py`、`tts.py`、`scenes.py`、`assemble.py`、`sheet.py`、`checkcut.py`、`make_covers.py`、`description.txt`

## 实测数据汇总（NVIDIA L4 · CUDA 13.0 宿主机 + CUDA 12.8 预编译引擎）

### 1. 三种打包格式 × 两套推理引擎（`llama-bench`，`ngl=99, fa=1, r=5`）
| 引擎 | 打包格式 | 文件大小 | `pp512` (tok/s) | `pp2048` (tok/s) | `tg128` (tok/s) |
|---|---|---:|---:|---:|---:|
| PrismML fork (`prism-b12232`) | `PTQ1_0` (1.76 bpw) | 5.99 GB | 850.24 ± 5.83 | 836.63 ± 4.28 | **35.40 ± 0.12** |
| PrismML fork (`prism-b12232`) | `PQ2_0` (2.0 bpw) | 7.25 GB | 803.52 ± 6.24 | 807.10 ± 2.24 | 30.66 ± 0.09 |
| PrismML fork (`prism-b12232`) | `Q2_0` (std 2-bit) | 7.67 GB | 819.30 ± 6.46 | 814.66 ± 2.19 | 29.22 ± 0.01 |
| Upstream (`b12833`) | `Q2_0` (std 2-bit) | 7.67 GB | **859.78 ± 8.44** | **848.13 ± 1.85** | 27.95 ± 0.01 |

### 2. 推理参数调优（`PTQ1_0`）
- **Flash Attention（`d=4096`）**：`pp2048` 从 `709.89` 提升至 **`828.26 tok/s`（+16.7%）**，`tg128` 从 `33.28` 提升至 `34.44 tok/s`。
- **Batch / uBatch（`pp2048`）**：`b=512, ub=256` 达到 **`860.27 tok/s`**，优于 `b=1024, ub=512`（`837.43`）与 `b=2048, ub=512`（`828.58`）。
- **长上下文衰减（`tg128`）**：`d=0: 35.89` → `2K: 35.07` → `8K: 33.37` → `16K: 31.22 tok/s`（仅下降 **13.0%**）。
- **KV 缓存量化（`d=4096`）**：`f16: 34.26`、`q8_0: 34.50`、`q4_0: 34.79 tok/s`（速度影响 <1.5%）。

### 3. `llama-server` 显存占用（`nvidia-smi`）
- `PTQ1_0` 16K `f16` `np=1`：**6.86 GiB**（7,024 MiB）
- `PTQ1_0` 16K `f16` `np=4`：**7.29 GiB**（+438 MiB）
- `PTQ1_0-mtp` 16K `np=1`：**7.68 GiB**（7,868 MiB）
- `PTQ1_0` 32K `f16` / `q8_0` / `q4_0`（`np=1`）：**7.88 / 6.94 / 6.44 GiB**
- `Q2_0` 16K `f16` `np=1`：**8.35 GiB**（超出 8 GB 消费卡）

### 4. MTP 投机解码与效果抽检（`llama-server`, `PTQ1_0-mtp`）
| 任务 | MTP OFF (tok/s) | MTP `n=3, p=0.1` | MTP `n=5, p=0.05` | 质量复核 |
|---|---:|---:|---:|---|
| 工具调用 | 35.26 | **91.88 (2.61×, 100%)** | 81.33 (87.5%) | PASS：准确命中 `query_gpu_price` 与参数 |
| 数学思考模式 | 35.00 | **83.37 (2.38×, 84.9%)** | 72.50 (77.7%) | PASS：精确算出 274K / 548K |
| Python 编码 | 35.70 | **81.61 (2.29×, 82.9%)** | 67.74 (70.7%) | PASS：手写 `__slots__` 双向链表 LRU |
| 中文技术问答 | 35.70 | **55.84 (1.56×, 44.8%)** | 40.19 (34.0%) | NOTE：逻辑清晰，但权重体积误写为 4.7GB |

## 安全与环境声明
- 本次实测仅在隔离的 Colab 沙盒 GPU 运行预编译 `llama.cpp` 二进制并加载 GGUF 权重，未执行模型仓库任意脚本；代码与日志不含密钥、token 或凭据路径。
- 本地视频渲染环境：conda 环境 `video`（`E:\Runtime\anaconda\envs\video`），配音采用 MiniMax `speech-2.8-hd`（`male-qn-jingying`，经已登录 `mmx` CLI 调用）。
