# IBM Granite Docling V2 2B · 6 GB 显存红线与 DocLang 解析全实测（2026-12-05）

从 2026 第 49 周 Hugging Face 热榜（`hf-trending-2026w49`）挑选 #5 [`ibm-granite/granite-docling-v2-2b`](https://huggingface.co/ibm-granite/granite-docling-v2-2b)（5.38 GB BF16，Apache-2.0），在 **NVIDIA L4**（23,034 MiB 显存、Ada `sm_89`、72W TDP；12 核 Xeon、52 GiB 内存；Ubuntu 24.04.4 LTS / CUDA 13.0 / PyTorch 2.14.1）上使用 `transformers>=5.23.0` + `docling-core` 完成系统化压测。

## 产物清单
- 成片：`hf_bench_granite-docling-v2-2b_w49.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_granite-docling-v2-2b_w49.srt`
- 封面：`cover.png`（1920×1080）、`cover_4x3.png`（1440×1080）、`cover_3x4.png`（1080×1440）
- 数据与代码：`data.json`、`docling_bench_results.json`、`run_bench_docling.py`、`script.py`、`scenes.py`、`description.txt`

## 实测数据汇总（BF16 空载显存 5.13 GiB / 5,248 MiB）
| 测试项 | 提示词 | 耗时 (s) | 输出 tokens | 速率 (tok/s) | 总显存 (`nvidia-smi`) | DocLang 校验 |
|---|---|---:|---:|---:|---:|---|
| 综合报告页 | `<doclang>` | 10.09 | 288 | 28.54 | **5.15 GiB** | PASS |
| 财务表格页 | `<doclang>` | 6.86 | 199 | 29.01 | **5.15 GiB** | PASS（数值 100% 精准） |
| 代码片段页 | `<doclang>` | 4.09 | 116 | 28.39 | **5.15 GiB** | PASS（1 处漏点粘连） |
| 报告页仅抽表 | `<doclang> [<table>]` | **3.90** | **98** | 25.16 | **5.15 GiB** | PASS（提速 2.59×） |
| 报告页纯文本 | `<doclang> [<ocr>]` | 5.44 | 147 | 27.01 | **5.15 GiB** | PASS |
| 报告页文本+坐标 | `<doclang> [<ocr>, <layout>]` | 7.08 | 195 | 27.55 | **5.15 GiB** | PASS |

### 批处理与双引擎吞吐对比（财务表格页：Transformers vs vLLM）
| 引擎 | Batch Size | 耗时 (s) | 吞吐 (页/秒) | 总速率 (tok/s) | 总显存 (`nvidia-smi`) |
|---|---:|---:|---:|---:|---:|
| Transformers BF16 | 1 | 6.87 | 0.15 | 28.96 | **5.15 GiB** |
| Transformers BF16 | 4 | 7.74 | 0.52 (3.47×) | 102.82 | **5.31 GiB** |
| vLLM (stable) | 1 | 3.00 | 0.33 | 66.75 | 15.41 GiB (预分配 0.75) |
| vLLM (stable) | 8 | 3.27 | 2.45 | 489.59 | 15.41 GiB |
| **vLLM (stable)** | **32** | **4.19** | **7.64 (50.9×)** | **1,528.79** | 15.41 GiB |

（注：PyPI 稳定版 vLLM 暂报 `Unsupported speculative method: 'mtp'`，开启 3 层 MTP 投机需按官方说明安装 vLLM nightly 预发布版。）
