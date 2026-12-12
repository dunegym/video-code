# ACE-Music-V1-Flash 本地部署与推理性能实测（2026 第 50 周）

成片：`hf_bench_ace_music_v1_flash_w50.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_ace_music_v1_flash_w50.srt`
封面：`cover.png`（1920×1080）/ `cover_4x3.png`（1440×1080）/ `cover_3x4.png`（1080×1440）；视频简介：`description.txt`

## 测试环境
- GPU：NVIDIA L4（Ada Lovelace，24 GB 显存，300 GB/s 带宽，72W TDP），驱动 580.82.07
- CPU / 内存：12 核 Intel Xeon @ 2.20GHz，53.0 GB RAM
- 系统与运行时：Ubuntu 24.04.5 LTS，CUDA 13.0，官方 `acemusic 0.1.0`（vLLM + 2B DiT + 卷积音频解码器）

## 核心实测数据（`data.json`）

### 1. 模块磁盘体积
| 模块 | 体积 | 说明 |
|---|---:|---|
| `dit/` | 5.90 GB | 2B DiT（共享必装） |
| `decoder/` | 0.72 GB | 音频解码器（共享必装） |
| `lm/` (BF16) | 3.93 GB | 24 GB+ 显卡 |
| `lm-int8/` | 2.64 GB | 10–20 GB 显卡 |
| `lm-fp8/` | 2.56 GB | 推荐（Ada/Hopper 显卡） |
| `lm-int4/` | 1.98 GB | 低显存档位 |
| `drafter/` | 3.11 GB | 5 层 DSpark 草稿（可选） |

### 2. 配置与风格曲目实测（`--gpu-memory-utilization 0.30`）
| 配置 | 曲目 | 耗时 | 音频时长 | 实时倍率 (RTFx) | 净显存 (待机 / 峰值) |
|---|---|---:|---:|---:|---:|
| `vllm FP8 · Loop 2` | 英文合成器流行 | 27.39s | 39.44s | **1.44×** | 13.47 / **13.49 GB** |
| `vllm FP8 · Loop 2` | 中文民谣弹唱 | 26.93s | 42.00s | **1.56×** | 13.47 / **13.49 GB** |
| `vllm FP8 · Loop 2` | Lo-fi 纯器乐 | 76.95s | 122.32s | **1.59×** | 13.47 / **13.49 GB** |
| `vllm FP8 · Loop 3` | 英文合成器流行 | 20.66s | 26.56s | **1.29×** | 13.47 / **13.49 GB** |
| `vllm INT4 · --staged` | 英文合成器流行 | 91.52s | 42.88s | **0.47×** | **6.52** / 13.59 GB |
| `vllm FP8 · Loop 1` | — | 启动失败 | — | — | 预热遇 CUDA 碎片 OOM |
| `transformers · --staged` | — | >360s 超时 | — | — | 不推荐在 NVIDIA 上使用 |

## 实操踩坑与安全声明
- vLLM 后端务必指定 `--gpu-memory-utilization 0.30`（按显存余量调整），否则默认占比会挤占 DiT 空间导致启动失败。
- 全部权重加载与推理压测均在隔离的远程 GPU 实例中执行，完成后已停止实例并确认零残留；文档与脚本不含任何密钥或凭证。
