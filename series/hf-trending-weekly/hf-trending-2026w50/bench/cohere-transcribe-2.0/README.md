# Cohere Transcribe 2.0 (+ 450M Nano) 本地部署与推理性能实测（2026 第 50 周）

成片：`hf_bench_cohere_transcribe_2_w50.mp4`（1920×1080，30fps，60px 字幕，-16 LUFS）+ `hf_bench_cohere_transcribe_2_w50.srt`
封面：`cover.png`（1920×1080）/ `cover_4x3.png`（1440×1080）/ `cover_3x4.png`（1080×1440）；视频简介：`description.txt`

## 测试环境
- GPU：NVIDIA L4（Ada Lovelace，24 GB 显存，300 GB/s 带宽，72W TDP），驱动 580.82.07
- CPU / 内存：12 核 Intel Xeon @ 2.20GHz，53.0 GB RAM
- 系统与框架：Ubuntu 24.04.5 LTS，CUDA 13.0，Python 3.13.18，PyTorch 2.14.1+cu130，Transformers 5.27.1

## 核心实测数据（`data.json`）
| 模型 / 配置 | 30s (b1) | 60s (b1) | 180s (b1) | b4×30s (120s) | b8×30s (240s) | 峰值显存 (nvidia-smi) |
|---|---:|---:|---:|---:|---:|---:|
| 2B BF16 GPU | 19.2 RTFx (1.565s) | 35.7 RTFx (1.683s) | 81.3 RTFx (2.213s) | 71.2 RTFx (1.686s) | **117.1 RTFx** (2.050s) | **6.45 GB** (b8) / 4.86 GB (b1) |
| 2B FP16 GPU | 16.5 RTFx (1.821s) | 30.3 RTFx (1.983s) | 73.8 RTFx (2.438s) | 59.9 RTFx (2.003s) | 99.9 RTFx (2.402s) | 6.46 GB (b8) |
| 450M Nano BF16 GPU | 36.7 RTFx (0.817s) | 64.4 RTFx (0.932s) | 152.4 RTFx (1.181s) | 125.8 RTFx (0.954s) | **217.2 RTFx** (1.105s) | **3.00 GB** (b8) / 1.41 GB (b1) |
| 450M Nano FP32 CPU | **16.7 RTFx** (1.799s) | — | — | — | — | 0 GB (纯 CPU) |
| 2B FP32 CPU | **5.9 RTFx** (5.111s) | — | — | — | — | 0 GB (纯 CPU) |

### 60 秒音频特殊模式对比（BF16 GPU）
| 模式 | 2B 耗时 / RTFx | Nano 耗时 / RTFx | 说明 |
|---|---:|---:|---|
| 纯转写 | 1.683s / 35.7× | 0.932s / 64.4× | 默认贪心解码 |
| +10ms 词级时间戳 | 1.961s / 30.6× | 0.975s / 61.6× | 仅增加 ~16% 耗时 |
| 仅强制对齐（跳过解码） | **0.214s / 280.4×** | **0.176s / 340.9×** | 提速近 8× |
| +80ms CTC 参数 | 报错（缺少 `word_timestamp_logits` 属性） | 同左 | Transformers 5.27.1 已知接口坑 |

## 效果抽检
- 英文 `verbatim` vs `clean`：精准保留/剔除 `uh` 及重复词 `go go`。
- 10 秒纯静音：2B 与 Nano 均输出 `""`（零幻觉）。
- 西语自动检测（`language=None`）：完整还原原文与标点。
- 真实中英混读音频：2B 与 Nano 在 `language="zh"` 与 `None` 下均 100% 准确还原；10ms 中文词级对齐 34 块拼接零漏字。

## 安全声明
全部权重加载与推理压测均在隔离的远程 GPU 实例中执行，未在本机加载陌生权重；文档与脚本不含任何密钥或凭证。
