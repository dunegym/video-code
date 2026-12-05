# Kandinsky-ImageSR-2.0 · 4K 滑窗显存与编译加速全实测（2026-12-05）

从 2026 第 49 周 Hugging Face 热榜（`hf-trending-2026w49`）挑选 #4 [`kandinskylab/Kandinsky-ImageSR-2.0`](https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0)（8.13 GB BF16，MIT + FLUX.1 schnell VAE Apache-2.0），在 **NVIDIA L4**（23,034 MiB 显存、Ada `sm_89`、72W TDP；12 核 Xeon、52 GiB 内存；Ubuntu 24.04.4 LTS / CUDA 13.0 / PyTorch 2.14.1）上使用官方 `kandinsky-image-sr 1.1.1` 完成系统化压测。

## 产物清单
- 成片：`hf_bench_kandinsky-imagesr-2.0_w49.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_kandinsky-imagesr-2.0_w49.srt`
- 封面：`cover.png`（1920×1080）、`cover_4x3.png`（1440×1080）、`cover_3x4.png`（1080×1440）
- 数据与代码：`data.json`、`kandinsky_bench_results.json`、`run_bench_kandinsky.py`、`script.py`、`scenes.py`、`description.txt`

## 实测数据汇总（BF16 空载显存 8.04 GiB / 8,232 MiB）
| 配置 | 输入 → 输出 | 耗时 (s) | PyTorch 峰值分配 | `nvidia-smi` 总显存 | 备注 |
|---|---|---:|---:|---:|---|
| Eager ×1 (`c=4`) | 512 → 512 | 2.10 | 10.95 GiB | **12.40 GiB** | 单瓦片 |
| Eager ×2 (`c=4`) | 512 → 1024 | 2.12 | 10.95 GiB | **12.40 GiB** | 单瓦片 |
| Eager ×1 (`c=4`) | 1024 → 1024 | 2.15 | 10.95 GiB | **12.40 GiB** | 单瓦片 |
| Eager ×4 (`c=4`) | 512 → 2048 | 19.00 | 11.01 GiB | **12.40 GiB** | 2K 滑窗 |
| Eager ×2 (`c=4`) | 1024 → 2048 | 19.19 | 11.01 GiB | **12.40 GiB** | 2K 滑窗 |
| Eager ×4 (`c=4`) | 1024 → 4096 | **53.99** | 11.20 GiB | **12.40 GiB** | 4K 恒定不爆显存 |
| `torch.compile` ×1 | 1024 → 1024 | **1.76** | 10.95 GiB | 12.79 GiB | **-18.0%** 耗时 |
| `torch.compile` ×2 | 1024 → 2048 | **15.61** | 11.01 GiB | 12.79 GiB | **-18.7%** 耗时 |
| Creativity `c=0 / c=8` | 512 → 1024 | 2.18 / 2.18 | 10.95 GiB | 12.40 GiB | 零额外速度开销 |
