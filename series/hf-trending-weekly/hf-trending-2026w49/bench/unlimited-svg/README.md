# baidu/Unlimited-SVG · 分辨率显存红线与图转矢量性能实测（2026-12-05）

从 2026 第 49 周 Hugging Face 热榜（`hf-trending-2026w49`）挑选 #3 [`baidu/Unlimited-SVG`](https://huggingface.co/baidu/Unlimited-SVG)（6.69 GB BF16，0.5B 激活 MoE，MIT），在 **NVIDIA L4**（23,034 MiB 显存、Ada `sm_89`、72W TDP；12 核 Xeon、52 GiB 内存；Ubuntu 24.04.4 LTS / CUDA 13.0 / PyTorch 2.14.1）上完成实机部署与系统化压测。

## 产物清单
- 成片：`hf_bench_unlimited-svg_w49.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_unlimited-svg_w49.srt`
- 封面：`cover.png`（1920×1080）、`cover_4x3.png`（1440×1080）、`cover_3x4.png`（1080×1440）
- 数据与代码：`data.json`、`svg_bench_results.json`、`run_bench_svg.py`、`script.py`、`scenes.py`、`description.txt`

## 实测数据汇总（Transformers 4.46.3, BF16 eager, 空载显存 6.53 GiB）
| 测试项 | 分辨率 | 温度 | 耗时 (s) | 输出 tokens | 速率 (tok/s) | 实测总显存 (`nvidia-smi`) | SVG 元素数 | XML 有效 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 架构图 (`diagram`) | 1024² | 0.0 | 36.56 | 730 | 19.97 | **7.20 GiB**（7,374 MiB） | 19 | PASS |
| 架构图 (`diagram`) | 2048² | 0.0 | **20.47** | **498** | **24.33** | **13.38 GiB**（13,696 MiB） | 16 | PASS |
| 柱状图 (`chart`) | 2048² | 0.0 | 9.99 | 237 | 23.73 | 13.38 GiB | 11 | PASS |
| 柱状图 (`chart`) | 2048² | 0.2 | 9.95 | 233 | 23.42 | 13.38 GiB | 11 | PASS |
| 风景图 (`scene`) | 2048² | 0.0 | 9.87 | 234 | 23.70 | 13.38 GiB | 13 | PASS |
| 风景图 (`scene`) | 2048² | 0.6 | 10.16 | 234 | 23.02 | 13.38 GiB | 13 | PASS |

## 消费级显存红线与避坑要点
- **8 GB / 12 GB 消费卡**：将 `base_size=1024, image_size=1024`，峰值显存 **7.20 GiB**，稳跑不 OOM。
- **16 GB+ 消费卡**：开启官方默认 `2048×2048` 无切片全局模式，峰值 **13.38 GiB**，输出矢量更精简、耗时反而更短。
- **依赖与安全**：必须隔离虚拟环境并锁定 `transformers==4.46.3`、`tokenizers==0.20.3`、`huggingface_hub==0.36.0`；自定义模型代码需 `trust_remote_code=True` 且社区反馈含 `eval`，建议沙盒容器运行。
