---
license: other
license_name: ace-music-v1-flash-community-license
license_link: LICENSE
library_name: ace-music
pipeline_tag: text-to-audio
base_model: Qwen/Qwen3.5-2B-Base
language:
  - en
  - zh
  - ja
  - ko
  - es
  - pt
  - fr
  - de
  - ru
  - it
  - th
  - vi
  - id
  - sv
  - pl
  - ms
  - uk
  - ro
  - tl
  - hu
  - tr
  - da
  - cs
  - hi
  - nl
  - sr
  - af
  - bg
  - no
  - el
tags:
  - music
  - music-generation
  - song-generation
  - text-to-music
  - looped-transformer
---

<p align="center"><img src="assets/flash-logo.jpg" alt="ACE Music v1 Flash" width="160"></p>
<h1 align="center">ACE Music V1 Flash</h1>
<h3 align="center">Loop Is All You Need for SOTA Music Generation</h3>
<p align="center">
    <a href="https://github.com/ACE-Music/ACE-Music-V1-Flash"><img src="https://img.shields.io/badge/GitHub-code-181717?logo=github&logoColor=white" alt="GitHub"></a>
    <a href="https://huggingface.co/spaces/ACE-Music/ACE-Music-V1-Flash"><img src="https://img.shields.io/badge/Hugging%20Face-Space-FFD21E?logo=huggingface&logoColor=black" alt="Hugging Face Space"></a>
    <a href="https://acemusic.ai"><img src="https://img.shields.io/badge/ACE%20Music-acemusic.ai-111111" alt="ACE Music"></a>
    <a href="https://acemusic.ai/acemusic-v1-flash/"><img src="https://img.shields.io/badge/Project-page-2EA44F" alt="Project page"></a>
    <a href="https://modelscope.cn/models/acemusic/ACE-Music-V1-Flash"><img src="https://img.shields.io/badge/ModelScope-model-624AFF?logo=modelscope&logoColor=white" alt="ModelScope"></a>
    <a href="https://discord.gg/PeWDxrkdj7"><img src="https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white" alt="Discord"></a>
</p>

**ACE Music v1 Flash** is the edition of ACE Music v1 trained specifically for local inference; ACE Music v1 is ranked first on [AA](https://artificialanalysis.ai/music/leaderboard/vocals). Flash combines fast inference with the highest scores for song quality and prompt adherence among the open-weight models we compared on [WSB](https://huggingface.co/datasets/m-a-p/WildSongBench) and [ASB](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/RESULTS.md#ace-song-bench-asb). It is built on [Qwen3.5 2B](https://huggingface.co/Qwen/Qwen3.5-2B-Base) modified into a **looped transformer**, and it streams whole songs on your own machine faster than they play. This repository holds the weights; the program that runs them is in the [code repository](https://github.com/ACE-Music/ACE-Music-V1-Flash). To try it without installing anything, go to [acemusic.ai](https://acemusic.ai/acemusic-v1-flash/).

<p align="center">
  <img src="assets/overview.png" alt="WildSongBench overall index against time to first audio for eleven systems: Flash is the fastest, and every system except Mureka 9 is both slower and lower" width="56%">
  <a href="https://artificialanalysis.ai/music/leaderboard/vocals"><img src="assets/aa-vocal-leaderboard.png" alt="Artificial Analysis vocal leaderboard, 3 December 2026: the hosted ACE Music v1 is first with Elo 1158" width="41%"></a>
</p>

- 🎤 **A whole song from one prompt.** Up to 10 minutes of 48 kHz stereo, sung in 30 languages or instrumental, from a description and optional lyrics.
- ⚡ **You hear it while it is written.** First audio after 4.4 s on an RTX 5090 and 10.7 s on an M5 Max; a 3 min 40 s song is finished in 55 s.
- 💻 **Your hardware is enough.** Apple silicon, NVIDIA, AMD, Vulkan or CPU, down to an 8 GB laptop GPU.
- 🎼 **The score is yours to edit.** Flash can write melody and chords in ABC notation first, follow your changes, and cover a song you give it.
- 🧰 **One program for every use.** `acemusic` is a desktop app, a web page, a command line, a background service with an HTTP API, and an agent skill.

## Quick start

**Download the app.** The [latest release](https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/latest) has installers for macOS, Windows and Linux. The first launch picks the configuration for your GPU and downloads the models from this repository.

**Or install from a terminal.** One line installs the program, its Python environment and the models for your GPU:

```sh
curl -fsSL https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/latest/download/install.sh | sh    # macOS (Apple silicon), Linux (x86-64)
```

```powershell
irm https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/latest/download/install.ps1 | iex         # Windows
```

Then make a song from one of the 200 built-in examples, or from your own description:

```sh
acemusic run --example 009 -o duet.flac
acemusic run "your description of the song" --lyrics-file lyrics.txt -o song.flac
```

The first run starts a background service. Open http://127.0.0.1:23765 for the page: it plays the song as it arrives, shows its score and keeps every version. The [install guide](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/INSTALL.md) covers what each machine needs (about 13 GB of disk, from 8 GB of GPU memory) and installing from source.

## Evaluation

<p align="center">
  <img src="assets/quality.svg" alt="SongBench mean on WildSongBench for ten open-weight models: Flash is highest at 6.582, then YuE2 at 6.494" width="49%">
  <img src="assets/control.svg" alt="Q3O prompt adherence on WildSongBench for ten open-weight models: Flash is highest at 4.791, then YuE2 at 4.682" width="49%">
</p>

- **Overall.** On WildSongBench, Flash has the fastest first audio and the highest overall index of any open-weight model: 83.28, averaging the quality and text-alignment indices computed as in the YuE2 paper. Only Mureka 9 scores higher (83.94), and it takes 16 s to start.
- **Quality.** On WildSongBench, the benchmark of the YuE2 paper, Flash has the highest SongBench score of the open-weight models: 6.582, ahead of YuE2 at 6.494.
- **Control.** Flash also follows its prompt most closely: 4.791 on Q3O, where Qwen3-Omni rates how well each song matches its description. No system in the YuE2 paper's tables, hosted or open, scores higher.
- **Speed.** Every machine we measured writes a song faster than it plays, from 8 times faster on an RTX 5090 to 1.2 times on a 16 GB Radeon.

**WildSongBench, 192 prompts** (94 Chinese, 98 English). Each model gets only the description and the lyrics; two songs per prompt, and the one with the lower phoneme error rate is scored, as in the YuE2 paper.

| Model | SongBench mus. | SongBench mean | SongEval mean | PQ | MuLan | AllMusicCaps | Q3O | PER ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flash | **5.743** | **6.582** | **4.291** | 8.205 | 0.449 | **0.433** | **4.791** | 0.0949 |
| Flash, with score | 5.659 | 6.517 | 4.273 | 8.218 | 0.452 | 0.431 | 4.729 | **0.0812** |
| YuE2, with score | 5.652 | 6.494 | 4.235 | **8.285** | **0.496** | 0.419 | 4.682 | 0.0830 |

[Results](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/RESULTS.md) has every table, including ACE Song Bench and all rows of the YuE2 paper. [Reproduce the results](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/REPRODUCE.md) lists the prompts, seeds and scorers.

## Architecture

**The looped transformer.** The language model is Qwen3.5 2B with its 24 layers used as 32, in the prelude–recurrent block–coda layout of Towards Looped Models Done Right. The middle 8 layers, the recurrent block, run twice per token by default; the same weights support one, two or three passes. Flash gets the depth of a larger model for the weights and memory of a smaller one, which is what lets it run on a laptop.

<p align="center"><img src="assets/loop.svg" alt="One token passes the eight prelude layers, the eight recurrent-block layers twice, and the eight coda layers" width="100%"></p>

**From a prompt to audio.** Three models run in a chain, and the audio is streamed while the song is still being written:

- **The looped language model** writes a plan, an optional score in ABC notation, then 25 music tokens per second.
- **DSpark**, a draft model, proposes several tokens at once; the language model keeps the ones it would have sampled.
- **A 2B DiT and a convolutional decoder** turn tokens into audio one 30.72 s window at a time.

<p align="center"><img src="assets/pipeline.svg" alt="Description and lyrics pass the language model, the DiT and the audio decoder; streamed windows overlap" width="100%"></p>

[How it works](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/HOW_IT_WORKS.md) has the details.

## Model files

This repository is laid out as the models folder the `acemusic` program reads, so a download can be passed to it as `--models` directly. `config.json` at the top lists the folders and what each one is for.

| Folder | Contents | Used by | Size |
| --- | --- | --- | --- |
| `lm/` | Language model (BF16), tokenizer and loop weights | Apple silicon (MLX quantizes it as it loads), AMD, NVIDIA with 24 GB or more | 3.9 GB |
| `lm-int8/` | The same language model with INT8 weights (group size 32) | vLLM on GPUs with 10 to 20 GB | 2.6 GB |
| `lm-int4/` | The same language model with INT4 weights (group size 32) | vLLM on GPUs with 8 GB or less | 1.9 GB |
| `lm-fp8/` | The same language model with FP8 weights | 8 GB RTX 40 series (vLLM) | 2.6 GB |
| `lm-mxfp8/` | The same language model with MXFP8 weights | 8 GB RTX 50 series (vLLM) | 2.6 GB |
| `drafter/` | Five-layer DSpark draft model that speeds up the language model | Apple silicon; optional on NVIDIA | 3.1 GB |
| `dit/` | DiT weights, config and text tokenizer | every configuration | 5.9 GB |
| `decoder/` | Audio decoder weights and description | every configuration | 0.8 GB |

One language-model folder is enough. The DiT and the decoder are shared by every precision. `acemusic` picks the precision that fits the GPU and falls back to another installed one when the one it wants is missing. The [service guide](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/skills/acemusic/references/service.md#launch-configuration-chosen-for-the-gpu) has the full table.

## Download

The installer and the app download the models for you. To fetch only what this computer's configuration loads, run:

```sh
acemusic download
```

With the Hugging Face CLI, everything:

```sh
hf download ACE-Music/ACE-Music-V1-Flash --local-dir models
```

or only what one configuration needs, for example INT4 on a smaller NVIDIA GPU:

```sh
hf download ACE-Music/ACE-Music-V1-Flash --local-dir models --include config.json "lm-int4/*" "dit/*" "decoder/*"
```

Then start the service on that folder:

```sh
acemusic service start --models ./models
```

On NVIDIA, drafting is optional: `acemusic setup --with-drafter` prepares the draft model for the installed language model and enables it at the next service start.

## License

The weights are released under the [ACE Music v1 Flash Community License Agreement](https://huggingface.co/ACE-Music/ACE-Music-V1-Flash/blob/main/LICENSE). The language model is derived from Qwen3.5-2B-Base, licensed under the [Apache License 2.0](LICENSE-APACHE-2.0.txt); see Exhibit B of the license. The code in the [code repository](https://github.com/ACE-Music/ACE-Music-V1-Flash) is licensed under the Apache License 2.0.

## Citation

```BibTeX
@misc{acemusic2026flash,
	title={ACE Music v1 Flash: Loop Is All You Need for SOTA Music Generation},
	author={Junmin Gong, Yulin Song, Wenxiao Zhao, Sen Wang, Shengyuan Xu, Jing Guo, Ruibin Yuan, Junyan Jiang},
	howpublished={\url{https://github.com/ACE-Music/ACE-Music-V1-Flash}},
	year={2026},
	note={GitHub repository}
}
```

Flash builds on looped transformers, Qwen3.5, DSpark, YuE2, εar-VAE2, SheetSage2, ACE-Step 1.5 and others: see [Acknowledgements and third-party code](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/main/docs/ACKNOWLEDGEMENTS.md).
