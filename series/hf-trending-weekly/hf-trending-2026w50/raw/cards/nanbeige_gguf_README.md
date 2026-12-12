---
license: apache-2.0
language:
- en
- zh
pipeline_tag: text-generation
base_model: Nanbeige/Nanbeige4.3-3B
base_model_relation: quantized
tags:
- gguf
- llama.cpp
- ollama
- quantization
- qat
- llm
- nanbeige
- agent
---

<div align="center">
<img src="figures/logo_nanbeige.png" width="220" alt="Nanbeige Logo">
</div>

<div align="center" style="line-height: 1;">
  <a href="https://huggingface.co/Nanbeige" target="_blank" style="margin: 2px;">
    <img alt="Hugging Face" src="https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Nanbeige-ffc107?color=ffc107&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
  <a href="https://modelscope.cn/organization/nanbeige" target="_blank" style="margin: 2px;">
    <img alt="ModelScope" src="https://img.shields.io/badge/%F0%9F%A4%96%20ModelScope-Nanbeige-624AFF?logo=modelscope&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
  <a href="https://github.com/Nanbeige/" target="_blank" style="margin: 2px;">
    <img alt="GitHub" src="https://img.shields.io/badge/GitHub-Nanbeige-181717?logo=github&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
</div>

<div align="center" style="line-height: 1;">
  <a href="https://x.com/nanbeige" target="_blank" style="margin: 2px;">
    <img alt="Twitter" src="https://img.shields.io/badge/Twitter-Nanbeige-000000?logo=x&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
  <a href="https://discord.gg/H6pNjbt8Ad" target="_blank" style="margin: 2px;">
    <img alt="Discord" src="https://img.shields.io/badge/Discord-Join%20Chat-5865F2?logo=discord&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
  <a href="https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/figures/wechat.png" target="_blank" style="margin: 2px;">
    <img alt="WeChat" src="https://img.shields.io/badge/WeChat-Nanbeige-brightgreen?logo=wechat&logoColor=white" style="display: inline-block; vertical-align: middle;"/>
  </a>
</div>

<p align="center">
  <a href="https://ollama.com/nanbeige/Nanbeige4.3-3B"><b>Ollama</b></a>
</p>

# <span id="Introduction">1. Introduction</span>

This repository contains the official **GGUF** weights of **[Nanbeige4.3-3B](https://huggingface.co/Nanbeige/Nanbeige4.3-3B)** for local deployment with **Ollama**, **llama.cpp**, and **LM Studio**.

The `Q6_K` and `Q4_K_M` checkpoints are quantized with sensitivity-aware mixed precision and **QAD + Online RL-QAT** under quantized KV cache (`q8_0 / q5_1` for `Q6_K` and `q5_1 / q5_1` for `Q4_K_M`), while `Q8_0` is verified with `q8_0 / q8_0` KV cache. Standard FP16 KV cache is used by default; KV cache quantization can be enabled for long-context or memory-constrained deployments.

- **Base Model**: [Nanbeige/Nanbeige4.3-3B](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) (3B non-embedding parameters, up to 512K context)
- **Other Formats**: [BF16](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) · [FP8](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-FP8) · [INT8](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-INT8) · [INT4](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-INT4) · **GGUF** · [DFlash2](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-Dflash2)

# <span id="Files">2. Available Files</span>

| File | Precision | Size | Method | Quantized KV Target | Suggested Use |
|---|---|---:|---|---|---|
| `Nanbeige4.3-3B-BF16.gguf` | `BF16` | 7.77 GiB | Full-precision conversion | — | >=16 GB RAM/VRAM; reference or re-quantization |
| `Nanbeige4.3-3B-Q8_0.gguf` | `Q8_0` | 4.13 GiB | 8-bit quantization | `K: q8_0, V: q8_0` | >=16 GB RAM/VRAM; highest-precision local tier |
| `Nanbeige4.3-3B-Q6_K.gguf` | `Q6_K` | 3.47 GiB | QAD + RL-QAT | `K: q8_0, V: q5_1` | **Recommended**: 8-16 GB devices; balanced quality and speed |
| `Nanbeige4.3-3B-Q4_K_M.gguf` | `Q4_K_M` | 2.60 GiB | Sensitivity-aware mixed-precision + QAD | `K: q5_1, V: q5_1` | 8 GB devices or longer context windows |

# <span id="Inference-Settings">3. Inference Settings</span>

The chat template supports the following options:

- `enable_thinking`: controls whether the model generates reasoning traces (`True` by default; set to `False` for fast non-thinking mode).
- `preserve_thinking`: controls whether reasoning from earlier assistant turns is kept across multi-turn conversations (`False` for general chat/QA; `True` for multi-turn tool use, office tasks, and coding agents).
- `tools` / `tool_call_format`: pass `tools` to enable tool calling (`"xml"` recommended; `"json"` is also supported).

Context length: up to **524,288 tokens (512K)**.

| Scenario | Temperature | Top_p | Top_k | Max New Tokens | `preserve_thinking` |
|---|---:|---:|---:|---:|---|
| Agentic and tool-use tasks | 1.0 | 0.95 | 20 | 65,536 | `True` |
| Reasoning and chat tasks | 0.6 | 0.95 | 20 | 131,072 | `False` |

# <span id="Quickstart">4. Quickstart</span>

## Ollama

All four tiers are available on Ollama ([nanbeige/Nanbeige4.3-3B](https://ollama.com/nanbeige/Nanbeige4.3-3B)):

```bash
# Recommended tier (Q6_K)
ollama run nanbeige/Nanbeige4.3-3B:q6_k

# Other tiers
ollama run nanbeige/Nanbeige4.3-3B:bf16
ollama run nanbeige/Nanbeige4.3-3B:q8_0
ollama run nanbeige/Nanbeige4.3-3B:q4_k_m

# Or pull directly from Hugging Face
ollama run hf.co/Nanbeige/Nanbeige4.3-3B-GGUF:Q6_K
```

For long-context or memory-constrained deployments, 8-bit KV cache can be enabled in Ollama:

```bash
export OLLAMA_FLASH_ATTENTION=1
export OLLAMA_KV_CACHE_TYPE=q8_0
ollama serve
```

## llama.cpp

Requires **`llama.cpp >= v0.4.0`** (with `nanbeige` architecture support).

### CLI (`llama-cli`)

```bash
# Reasoning / chat (Thinking mode, default)
llama-cli \
  -hf Nanbeige/Nanbeige4.3-3B-GGUF:Q6_K \
  --jinja \
  -ngl 99 \
  -fa on \
  -c 65536 \
  --temp 0.6 --top-p 0.95 --top-k 20
```

```bash
# Fast Non-Thinking mode
llama-cli \
  -hf Nanbeige/Nanbeige4.3-3B-GGUF:Q6_K \
  --jinja \
  --chat-template-kwargs '{"enable_thinking": false}' \
  -ngl 99 \
  -fa on \
  -c 65536 \
  --temp 0.6 --top-p 0.95 --top-k 20
```

For agentic / tool-use tasks, set `--temp 1.0 --top-p 0.95 --top-k 20`. To run a local file, replace `-hf ...` with `-m ./Nanbeige4.3-3B-Q6_K.gguf`. Adjust `-c` to fit device memory (up to `524288`).

### OpenAI-Compatible Server (`llama-server`)

```bash
llama-server \
  -hf Nanbeige/Nanbeige4.3-3B-GGUF:Q6_K \
  --host 0.0.0.0 --port 8080 \
  --jinja \
  --reasoning-format deepseek \
  -ngl 99 \
  -fa on \
  -c 65536 \
  --temp 0.6 --top-p 0.95 --top-k 20
```

```bash
curl http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Nanbeige4.3-3B",
    "messages": [{"role": "user", "content": "Which number is bigger, 9.11 or 9.8?"}],
    "temperature": 0.6,
    "top_p": 0.95,
    "top_k": 20,
    "chat_template_kwargs": {"enable_thinking": true}
  }'
```

### Quantized KV Cache (Long Context / Low Memory)

Standard FP16 KV cache is recommended by default. When running long contexts or on memory-constrained devices, append `-fa on` together with `-ctk` / `-ctv` in `llama-cli` or `llama-server`:

| Checkpoint | Quantized KV Target | Recommended `-ctk` / `-ctv` Options |
|---|---|---|
| `BF16` | — | `-ctk q8_0 -ctv q8_0` |
| `Q8_0` | `K: q8_0, V: q8_0` | `-ctk q8_0 -ctv q8_0` |
| `Q6_K` | `K: q8_0, V: q5_1` | `-ctk q8_0 -ctv q8_0` or `-ctk q8_0 -ctv q5_1` |
| `Q4_K_M` | `K: q5_1, V: q5_1` | `-ctk q8_0 -ctv q8_0` or `-ctk q5_1 -ctv q5_1` |

Use `-ctk q8_0 -ctv q8_0` for broad backend compatibility (including Ollama and LM Studio). For lower KV memory usage in `llama.cpp`, `Q6_K` and `Q4_K_M` also support their trained KV targets (`-ctk q8_0 -ctv q5_1` and `-ctk q5_1 -ctv q5_1`, respectively).

## LM Studio

1. Update **LM Studio** to the latest version (supporting `llama.cpp >= v0.4.0`), then search for `Nanbeige/Nanbeige4.3-3B-GGUF`.
2. Download `Q6_K` (recommended), `Q8_0`, or `Q4_K_M`.
3. In model load settings, enable **Flash Attention**. For long-context or memory-constrained setups, you can also set **KV Cache Quantization** to `Q8_0`.
4. Set sampling parameters according to [Section 3](#Inference-Settings).

## Download a Single File

```bash
pip install -U huggingface_hub
hf download Nanbeige/Nanbeige4.3-3B-GGUF \
  --include "Nanbeige4.3-3B-Q6_K.gguf" \
  --local-dir ./Nanbeige4.3-3B-GGUF
```

# <span id="Contact">5. Contact</span>

For questions or feedback, please join [Discord](https://discord.gg/H6pNjbt8Ad). For business inquiries, please submit your request through the [Google Form](https://forms.gle/HMSqwCx2oQB3Q1MUA) or [Feishu Form](https://my.feishu.cn/share/base/form/shrcn3QJSh2NWh5fjzYJ0DE8Jpe).

# <span id="Citation">6. Citation</span>

If you find our model useful or would like to use it in your own work, please cite this project:

```bibtex
  @misc{nanbeige43_3b_2026,
      title        = {Nanbeige4.3-3B},
      author       = {Nanbeige Team},
      year         = {2026},
      publisher    = {Hugging Face},
      howpublished = {\url{https://huggingface.co/Nanbeige/Nanbeige4.3-3B}}
    }
```
