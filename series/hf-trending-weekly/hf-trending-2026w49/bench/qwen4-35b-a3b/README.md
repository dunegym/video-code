# Qwen4-35B-A3B · 12–16 GB 消费级显卡与 128K 推理性能实测（2026-12-05）

从 2026 第 49 周 Hugging Face 热榜（`hf-trending-2026w49`）挑选榜首 [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache-2.0），通过 [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) 在 **NVIDIA L4**（23,034 MiB 显存、Ada Lovelace `sm_89`、300 GB/s、72W TDP；12 核 Intel Xeon @ 2.20GHz、52 GiB 内存；Ubuntu 24.04.4 LTS / Linux 6.6 / CUDA 13.0 / 驱动 580.82.07）上使用最新版 `llama.cpp 1.1.1-dev`（提交 `0a06981`，CUDA `sm_89`）完成系统化压测。

## 产物清单
- 成片：`hf_bench_qwen4-35b-a3b_w49.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_qwen4-35b-a3b_w49.srt`
- 封面：`cover.png`（1920×1080）、`cover_4x3.png`（1440×1080）、`cover_3x4.png`（1080×1440）
- 数据与代码：`data.json`、`qwen4_bench_results.json`、`qwen4_part2_results.json`、`run_bench_qwen4.py`、`run_bench_qwen4_part2.py`、`script.py`、`scenes.py`、`description.txt`

## 实测数据汇总

### 1. 三档量化对照（`llama-bench`, `ngl=99, fa=1, r=3`；共享 11.52 GB IQ4_NL engram 常驻内存）
| 量化 | 主模型分片 | 128K q8 显存 | `pp512` (tok/s) | `pp2048` (tok/s) | `tg128` (tok/s) | 备注 |
|---|---:|---:|---:|---:|---:|---|
| `UD-IQ1_S` | 9.75 GB | **10.88 GiB** | 154.44 | 160.23 | 53.56 | 稳压 12 GB；预填充触发慢速路径 |
| `UD-IQ2_XXS` | 11.88 GB | **12.86 GiB** | **2,434.03** | **2,439.87** | **71.19** | **16 GB 最佳甜点**；命中高速 CUDA MMQ |
| `UD-IQ3_XXS` | 17.21 GB | **17.83 GiB** | 154.74 | 165.15 | 46.22 | 24 GB 档；预填充同样触发慢速路径 |

### 2. 参数调优与 0→128K 上下文衰减（`UD-IQ2_XXS`）
- **Flash Attention（`d=4096`）**：`pp2048` `1,441.88 → 2,359.08 tok/s`（**+63.6%**），`tg128` `48.91 → 68.12 tok/s`（**+39.3%**）。
- **Batch / uBatch（`pp2048`）**：`b512/ub256: 1,829.21` → `b1024/ub512: 2,378.15` → `b2048/ub512: 2,379.36` → **`b2048/ub1024: 2,536.27 tok/s`**。
- **KV Cache 量化（`d=4096`）**：`f16: 67.41` / `q8_0: 66.00` / `q4_0: 66.04 tok/s`（速度损耗 ~2%）。
- **0 → 128K 解码衰减（`q8_0` KV）**：`0: 69.04` → `4K: 66.51` → `16K: 46.98` → `32K: 43.44` → `64K: 38.14` → **`128K: 29.54 tok/s`**。

### 3. 128K 实测显存红线（`llama-server` + `nvidia-smi`）
- `UD-IQ1_S` 128K `q8_0` `np=1`：**10.88 GiB**（11,138 MiB）→ 稳压 12 GB
- `UD-IQ2_XXS` 128K `q4_0` `np=1`：**12.07 GiB**（12,364 MiB）→ 12 GB 极限边缘
- `UD-IQ2_XXS` 128K `q8_0` `np=1`：**12.86 GiB**（13,164 MiB）→ 16 GB 主力
- `UD-IQ2_XXS` 128K `q8_0` `np=4`：**12.95 GiB**（13,256 MiB）→ 多槽位显存增量极小
- `UD-IQ2_XXS` 128K `f16` `np=1`：**14.04 GiB**（14,382 MiB）→ `q8_0` 省 1.18 GiB
- `UD-IQ2_XXS` 128K `q8_0` + `MTP Q8_0 (2.01 GB)`：**15.32 GiB**（15,688 MiB）→ **16 GB 满配**
- `UD-IQ3_XXS` 128K `q8_0` `np=1`：**17.83 GiB**（18,254 MiB）→ 24 GB 档

### 4. 双引擎极限对比：`llama.cpp` vs `Strata 0.2.28`（开启 128K 上下文窗口，`max_tokens=2048`）
| 任务 | `llama.cpp` OFF | `llama.cpp` + MTP | `Strata` OFF (`14.06 GiB`) | **`Strata` + MTP (`14.06 GiB`)** | 质量核查 |
|---|---:|---:|---:|---:|---|
| 工具调用 | 14.38 | 37.35 | 35.35 | **62.62 (4.35×)** | PASS：精准调用 `get_weather(Tokyo, fahrenheit)` |
| Python 编码 | 50.06 | 63.51 | 79.84 | **85.01 (+69.8%)** | PASS：手写 `__slots__` 双向链表 O(1) `LRUCache` |
| 数学推理 | 50.44 | 53.79 | 71.41 | **73.63** | PASS（2048 预算完整输出；512 预算会被思考耗尽） |
| 中文技术问答 | 49.13 | 52.95 | 55.82 | **60.01** | PASS（2048 预算完整输出三点结论） |

## 推荐启动命令（16 GB 显卡满配 128K + MTP）
```bash
llama-server \
  -m Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf \
  -md mtp-Qwen4-35B-A3B-Q8_0.gguf \
  -ngl 99 -fa on -c 131072 -np 1 -ctk q8_0 -ctv q8_0 \
  --spec-draft-n-max 3 --spec-draft-p-min 0.1
```
（注：新版 `llama.cpp` 已移除 `--draft-max`，必须使用 `--spec-draft-n-max`；宿主机内存建议 ≥24 GB 承载 11.52 GB n-gram 词表。）

## 安全声明
全部实测均在隔离远程 GPU 沙盒中通过上游 `llama.cpp` 加载 GGUF 权重完成，未在本机执行陌生脚本，未包含任何密钥或账户信息。
