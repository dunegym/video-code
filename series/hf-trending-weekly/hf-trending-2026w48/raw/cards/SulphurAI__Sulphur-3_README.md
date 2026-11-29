---
library_name: minimax-h3
base_model:
- MiniMaxAI/MiniMax-H3
license: other
license_name: minimax-h3-community-license
license_link: LICENSE
---

**Sulphur 3**

An uncensored video generation model based on MiniMax H3.

Follow us on **[X](https://x.com/FusionCow11)**

Join our **[Discord](https://discord.gg/C3d56f39Ah)**

---

**Get Started:**

Download `s3.safetensors` and run it like any regular MiniMax H3 model. That's all you need, everything else in this repo is optional.

We also include lower vram options in `quantized/`

**Corrector (optional):**

This repo includes a corrector file which is OPTIONAL to use. You can literally just run s3 as a regular MiniMax H3 model, but if you do decide to use the corrector, `S3_ComfyUI.zip` has the necessary nodes and workflow. The corrector goes in `ComfyUI/models/h3_correctors/`. It also works with other H3 models.

**Alternative Models:**

Just to note, others have made checkpoints that include sulphur, I do go recommend you check them out. Prominently, I recommend [Tenstrip's Merges](https://huggingface.co/TenStrip).

---

**Files**

| File | What it is |
|---|---|
| `s3.safetensors` | Please use this one |
| `s3_raw.safetensors` | Sulphur 3 without the RL lora |
| `s3_ref2va.safetensors` | Ref2VA variant, not trained |
| `s3_raw_lora.safetensors` | `s3_raw` as a LoRA. |
| `s3_corrector.safetensors` | Optional corrector, see above. |
| `S3_ComfyUI.zip` | ComfyUI nodes and workflow for the corrector. |

**Experimental** (`experimental/`)

There's also a bunch of experimental files, you're welcome to try them out, though I'd recommend ignoring them.

---

**License**

Sulphur 3 is a derivative of MiniMax H3 and is released under the MiniMax H3 Community License. See `LICENSE`.
