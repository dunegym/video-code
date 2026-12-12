---
library_name: vidu-s3
pipeline_tag: image-to-video
license: other
license_name: vidu-s3-community-model-license-agreement
license_link: https://huggingface.co/GensPI/Vidu-S3/blob/main/LICENSE
tags:
  - avatar
  - video-editing
  - video-to-video
  - audio-to-video
  - video-generation
  - real-time
---

<div align="center">
  <img src="media/vidu-s3-orca.png" alt="Vidu S orca poster" width="100%">
</div>

# Vidu S3

<p align="center">
  <a href="https://arxiv.org/abs/2612.05429"><img src="https://img.shields.io/badge/Technical%20Report-arXiv-c34545?style=flat" height="20" alt="Vidu S3 technical report on arXiv"></a>
  <a href="https://github.com/shengshu-ai/Vidu-S3"><img src="https://img.shields.io/badge/Code-GitHub-181717?style=flat&amp;logo=github" height="20" alt="Vidu S3 inference code on GitHub"></a>
  <a href=“https://modelscope.cn/models/GensPI/Vidu-S3”><img src="https://img.shields.io/badge/Model-ModelScope-87249a?style=flat&amp;logo=modelscope" height="20" alt="ModelScope models (link pending)" title="ModelScope models (link pending)"></a>
  <br>
  <a href="https://www.vidu.com/vidu-stream/avatar"><img src="https://img.shields.io/badge/Avatar-Website-087db7?style=flat" height="20" alt="Vidu Avatar official website"></a>
  <a href="https://www.vidu.com/vidu-stream/editing"><img src="https://img.shields.io/badge/Editing-Website-087db7?style=flat" height="20" alt="Vidu Editing official website"></a>
  <a href="https://platform.vidu.com/vidu-stream/doc/s2-avatar/realtime/quick-start"><img src="https://img.shields.io/badge/Avatar-API-237a73?style=flat" height="20" alt="Vidu Avatar API documentation"></a>
  <a href="https://platform.vidu.com/vidu-stream/doc/s2-editing/quick-start"><img src="https://img.shields.io/badge/Editing-API-237a73?style=flat" height="20" alt="Vidu Editing API documentation"></a>
  <a href="https://huggingface.co/GensPI/Vidu-S3/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Vidu%20S3-72a728?style=flat" height="20" alt="Vidu S3 Community Model License Agreement"></a>
</p>

![Avatar follows spoken directions to read, take a red fan, and dance. Editing uses a reference blazer and a text prompt to change the speaker’s outfit, replace her microphone with a sunflower, and add a cracked-ice effect.](media/vidu-s3-overview.png)

## Key features

Vidu S3 offers two real-time video models. Both also support offline inference.

- **Avatar** generates a continuous live stream of an interactive character with lip sync and body movement. Talk to the character, direct its actions, or add reference images as the session unfolds.
- **Editing** transforms a live camera feed or recorded video in real time. Use text, reference images, or both to change the subject's appearance, props, or surroundings while following the source video's motion.
- **Real-time 1080p.** Both models can stream 1080p video on multiple consumer GPUs. See the [technical report](https://arxiv.org/abs/2612.05429) for the inference setup.

Each task has Pro and Mini backbones that share a task-specific refiner.

## Inputs and outputs

| Task | Real-time inputs in Studio | Offline inputs | Output |
| --- | --- | --- | --- |
| Avatar | A default or uploaded first frame, with spoken or typed directions and optional reference images added during the session | An initial portrait, driving audio, and a video prompt or prompt timeline. Optional reference images can take effect at specified times. | Character video with lip sync and body movement, synchronized to the driving audio |
| Editing | A camera feed or uploaded video, guided by text, one or two reference images, or both. Reference images can be replaced during the session. | A source video, an editing prompt, and one or two reference images | An edited video that follows the motion in the source video |

In Studio, S3-Director can provide driving speech and a video prompt for Avatar. For Editing, it generates an editing prompt from text, reference images, or both.

## Checkpoints

| Model | Backbone | Quantized export | Backbone directory | Shared refiner |
| --- | --- | --- | --- | --- |
| Avatar Pro | MoE, 133B total / 24B active | Calibrated W4A8 | `avatar-pro/backbone/quantized/` | `refiner/avatar/quantized/` |
| Avatar Mini | Dense, 19B | INT8 | `avatar-mini/backbone/quantized/` | `refiner/avatar/quantized/` |
| Editing Pro | MoE, 125B total / 16B active | Calibrated W4A8 | `editing-pro/backbone/quantized/` | `refiner/editing/quantized/` |
| Editing Mini | Dense, 12.8B | INT8 | `editing-mini/backbone/quantized/` | `refiner/editing/quantized/` |

Avatar Pro and Mini share a 13B INT8 refiner. Editing Pro and Mini share a 6B INT8 refiner. Each quantized directory contains the model configuration, export manifest, shard index, and weight shards. The available checkpoints are listed in the [model index](model_index.json).

All four models use the [LightVAE decoder](lightvae/README.md) provided here, alongside the upstream T5Gemma text encoder and Wan video encoder. Avatar also uses the included [Audio VAE](audio_vae/README.md) and Meta's wav2vec2 speech encoder.

## Weight access

Sign in to Hugging Face with an account that can access Vidu S3. Inference also uses T5Gemma, which requires accepting its [access terms](https://huggingface.co/google/t5gemma-9b-9b-prefixlm-it). See the [GitHub quick start](https://github.com/shengshu-ai/Vidu-S3#quick-start) for setup and running Studio or the [offline CLI](https://github.com/shengshu-ai/Vidu-S3#run-offline-with-the-cli).

To download the released weights, use the [Files and versions](https://huggingface.co/GensPI/Vidu-S3/tree/main) tab or the commands below. Each command downloads the selected backbone, its task-specific refiner, and the VAE weights provided in this repository. Set `variant=mini` to download Mini.

**Avatar**

```bash
variant=pro
hf download GensPI/Vidu-S3 --local-dir models --include \
  "avatar-${variant}/backbone/quantized/*" 'refiner/avatar/quantized/*' 'lightvae/*' 'audio_vae/*'
```

**Editing**

```bash
variant=pro
hf download GensPI/Vidu-S3 --local-dir models --include \
  "editing-${variant}/backbone/quantized/*" 'refiner/editing/quantized/*' 'lightvae/*'
```

## License

Vidu S3 is released under the [Vidu S3 Community Model License Agreement](https://huggingface.co/GensPI/Vidu-S3/blob/main/LICENSE), which includes the Acceptable Use Policy and usage requirements. See [Third-Party Notices](THIRD_PARTY_NOTICES.md) for upstream licenses.

## Community

| [Discord](https://discord.gg/JaW3SXgCdZ) | [Reddit](https://www.reddit.com/r/ViduS_Official/) | WeChat |
| :---: | :---: | :---: |
| <img src="media/discord-invite.png" width="180" alt="Scan to join the Vidu S Discord community"> | <img src="media/reddit-community.png" width="180" alt="Scan to join the Vidu S community on Reddit"> | <img src="media/wechat-group.jpg" width="180" alt="Scan to join the Vidu S WeChat group"> |

## Citation
If you find our work helpful, please cite:
```bib
@article{zhang2026vidus3,
  title={Vidu S3: Real-Time Interaction, Editing, and Code-Driven Gaming},
  author={Zhang, Jintao and Jiang, Kai and Chen, Jintao and Liu, Deyuan and Wang, Yaole and Wang, Xu and Li, Jungang and Guo, Zinan and Jia, Qi and Dai, Kunyan and others},
  journal={arXiv preprint arXiv:2612.05429},
  year={2026}
}

@article{zhang2026vidus2,
  title={Vidu s2: Real-time interactive, editable, and spatial video generation},
  author={Zhang, Jintao and Jiang, Kai and Chen, Jintao and Wang, Xu and Liu, Deyuan and Li, Jungang and Chen, Dechuang and Lin, Ming and Zhou, Jingjiang and Jin, Haopeng and others},
  journal={arXiv preprint arXiv:2609.11638},
  year={2026}
}

@article{zhang2026vidus1,
  title={Vidu S1: A Real-Time Interactive Video Generation Model},
  author={Zhang, Jintao and Jiang, Kai and Chen, Jintao and Wang, Xu and Luo, Yang and Wang, Yuji and Chen, Dechuang and Li, Jungang and Ye, Chengyang and Chen, Marco and others},
  journal={arXiv preprint arXiv:2607.03118},
  year={2026}
}
```