import json, shutil, subprocess, sys, time
from pathlib import Path

# Free Strata cache to keep disk clean
shutil.rmtree("/root/.local/share/strata/Strata-data", ignore_errors=True)

WORK = Path("/content/docling_vllm")
WORK.mkdir(parents=True, exist_ok=True)

print("Installing vLLM + transformers>=5.23.0 for Granite Docling V2 2B...", flush=True)
subprocess.run(
    'pip install -q -U vllm "transformers>=5.23.0" docling-core pillow',
    shell=True, check=True,
)

worker_code = r'''
import json, subprocess, time
from pathlib import Path
from PIL import Image, ImageDraw
from transformers import AutoProcessor
from vllm import LLM, SamplingParams

WORK = Path("/content/docling_vllm")
OUT_JSON = WORK / "docling_vllm_results.json"

def sh(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True).stdout.strip()

def get_vram_mib():
    try:
        return int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits").splitlines()[0])
    except Exception:
        return -1

# Make realistic financial table page
p_tab = WORK / "page_table.png"
im = Image.new("RGB", (1024, 1000), (255, 255, 255))
d = ImageDraw.Draw(im)
d.text((60, 40), "FINANCIAL SUMMARY - FY2026 (USD MILLIONS)", fill=(15, 23, 42))
rows = [
    ["Quarter", "Revenue", "Operating Income", "Net Margin", "YoY Growth"],
    ["Q1 2026", "$1,240.5", "$310.2", "25.0%", "+18.4%"],
    ["Q2 2026", "$1,385.0", "$362.8", "26.2%", "+21.1%"],
    ["Q3 2026", "$1,512.4", "$408.3", "27.0%", "+24.5%"],
    ["Q4 2026", "$1,690.8", "$473.4", "28.0%", "+26.9%"],
    ["FY 2026 Total", "$5,828.7", "$1,554.7", "26.7%", "+22.8%"],
]
col_x = [60, 260, 430, 640, 800, 960]
for r_idx, r in enumerate(rows):
    y = 100 + r_idx * 55
    fill = (226, 232, 240) if r_idx in (0, 5) else (255, 255, 255)
    d.rectangle((60, y, 960, y + 55), fill=fill, outline=(100, 116, 139), width=2)
    for c_idx, val in enumerate(r):
        d.line((col_x[c_idx], y, col_x[c_idx], y + 55), fill=(100, 116, 139), width=1)
        d.text((col_x[c_idx] + 12, y + 20), val, fill=(15, 23, 42))
im.save(p_tab)

model_id = "ibm-granite/granite-docling-v2-2b"
processor = AutoProcessor.from_pretrained(model_id)
prompt = processor.apply_chat_template(
    [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "<doclang>"}]}],
    tokenize=False, add_generation_prompt=True,
)
params = SamplingParams(temperature=0.0, max_tokens=2048, skip_special_tokens=False)

out = {"vllm_runs": []}

for mode_name, spec_cfg in [
    ("vLLM_MTP_OFF", None),
    ("vLLM_MTP_ON_3", {"method": "mtp", "num_speculative_tokens": 3}),
]:
    print(f"=== Testing {mode_name} ===", flush=True)
    try:
        kw = dict(
            model=model_id,
            model_impl="transformers",
            max_model_len=8192,
            max_num_batched_tokens=8192,
            limit_mm_per_prompt={"image": 1},
            gpu_memory_utilization=0.75,
        )
        if spec_cfg:
            kw["speculative_config"] = spec_cfg
        llm = LLM(**kw)
        # Warmup
        _ = llm.generate([{"prompt": prompt, "multi_modal_data": {"image": Image.open(p_tab).convert("RGB")}}], params)
        vram = get_vram_mib()
        for bsz in [1, 8, 32]:
            reqs = [{"prompt": prompt, "multi_modal_data": {"image": Image.open(p_tab).convert("RGB")}} for _ in range(bsz)]
            t0 = time.time()
            outs = llm.generate(reqs, params)
            dt = time.time() - t0
            tot_tok = sum(len(o.outputs[0].token_ids) for o in outs)
            row = {
                "mode": mode_name,
                "batch_size": bsz,
                "elapsed_s": round(dt, 3),
                "pages_per_s": round(bsz / dt, 2),
                "tok_per_s": round(tot_tok / dt, 2),
                "vram_mib": vram,
            }
            print("VLLM RUN:", json.dumps(row), flush=True)
            out["vllm_runs"].append(row)
        del llm
        import gc, torch
        gc.collect()
        torch.cuda.empty_cache()
        time.sleep(3)
    except Exception as e:
        print(f"{mode_name} ERR:", str(e)[:500], flush=True)
        out["vllm_runs"].append({"mode": mode_name, "error": str(e)[:400]})

OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("DOCLING VLLM DONE!", flush=True)
'''

wp = WORK / "worker_docling_vllm.py"
wp.write_text(worker_code, encoding="utf-8")
subprocess.run([sys.executable, str(wp)], check=True)
