import subprocess, sys
from pathlib import Path

WORK = Path("/content/docling_bench")
WORK.mkdir(parents=True, exist_ok=True)

# Clean previous model caches
subprocess.run("rm -rf /content/kandinsky_bench /root/.cache/huggingface/hub/models--kandinskylab--*", shell=True)

print("Installing transformers>=5.23.0 + docling-core for Granite Docling V2 2B...", flush=True)
subprocess.run(
    'pip install -q --upgrade "transformers>=5.23.0" docling-core accelerate safetensors pillow huggingface_hub',
    shell=True, check=True,
)

worker_code = r'''
import json, subprocess, time
from pathlib import Path
import torch
from PIL import Image, ImageDraw
from transformers import AutoModelForImageTextToText, AutoProcessor

WORK = Path("/content/docling_bench")
OUT_JSON = WORK / "docling_bench_results.json"

def sh(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True).stdout.strip()

def get_vram_mib():
    try:
        return int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits").splitlines()[0])
    except Exception:
        return -1

results = {
    "env": {
        "gpu": sh("nvidia-smi --query-gpu=name,memory.total,driver_version,power.limit,compute_cap --format=csv,noheader"),
        "os": sh("grep PRETTY_NAME /etc/os-release"),
        "cpu": sh("lscpu | grep 'Model name' | head -1"),
        "nproc": int(sh("nproc")),
        "ram": sh("free -h | grep Mem"),
        "torch": f"{torch.__version__} (CUDA {torch.version.cuda})",
    },
    "load_s": 0,
    "idle_vram_mib": 0,
    "runs": [],
    "batch_runs": [],
}

# Generate 3 realistic synthetic document pages (1024x1400, ~144 DPI A4)
def make_doc_report(path):
    im = Image.new("RGB", (1024, 1400), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((60, 50), "QUARTERLY INFRASTRUCTURE BENCHMARK REPORT (2026 Q4)", fill=(15, 23, 42))
    d.line((60, 80, 960, 80), fill=(100, 116, 139), width=2)
    d.text((60, 110), "1. Executive Summary", fill=(15, 23, 42))
    d.text((60, 145), "This report evaluates local inference throughput on 24GB Ada Lovelace GPUs.", fill=(30, 41, 59))
    d.text((60, 175), "Key metrics include tokens per second, peak VRAM, and page conversion latency.", fill=(30, 41, 59))
    d.text((60, 230), "2. Benchmark Summary Table", fill=(15, 23, 42))
    # Table
    rows = [
        ["Model", "Params", "VRAM (GiB)", "Throughput"],
        ["Qwen4-35B-A3B", "35B-A3B", "12.86", "71.2 tok/s"],
        ["Unlimited-SVG", "3.3B-A0.5B", "8.40", "SVG/page"],
        ["Granite-Docling-V2", "2.2B", "5.80", "pages/sec"],
    ]
    y0 = 270
    col_x = [60, 320, 500, 700, 940]
    for r_idx, r in enumerate(rows):
        y = y0 + r_idx * 48
        fill = (241, 245, 249) if r_idx == 0 else (255, 255, 255)
        d.rectangle((60, y, 940, y + 48), fill=fill, outline=(148, 163, 184), width=2)
        for c_idx, val in enumerate(r):
            d.line((col_x[c_idx], y, col_x[c_idx], y + 48), fill=(148, 163, 184), width=1)
            d.text((col_x[c_idx] + 12, y + 16), val, fill=(15, 23, 42))
    d.text((60, 520), "3. Memory Bandwidth Formula", fill=(15, 23, 42))
    d.text((100, 565), "TPS_max = Bandwidth / (Active_Params * Bits / 8)", fill=(15, 23, 42))
    d.text((60, 640), "4. Deployment Notes", fill=(15, 23, 42))
    d.text((60, 675), "- Always set skip_special_tokens=False when decoding DocLang.", fill=(30, 41, 59))
    d.text((60, 705), "- Render PDF pages at 144 DPI using pypdfium2 for optimal accuracy.", fill=(30, 41, 59))
    im.save(path)

def make_doc_table(path):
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
    y0 = 100
    col_x = [60, 260, 430, 640, 800, 960]
    for r_idx, r in enumerate(rows):
        y = y0 + r_idx * 55
        fill = (226, 232, 240) if r_idx in (0, 5) else (255, 255, 255)
        d.rectangle((60, y, 960, y + 55), fill=fill, outline=(100, 116, 139), width=2)
        for c_idx, val in enumerate(r):
            d.line((col_x[c_idx], y, col_x[c_idx], y + 55), fill=(100, 116, 139), width=1)
            d.text((col_x[c_idx] + 12, y + 20), val, fill=(15, 23, 42))
    im.save(path)

def make_doc_code(path):
    im = Image.new("RGB", (1024, 1000), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((60, 50), "Appendix A: Python Inference Snippet", fill=(15, 23, 42))
    d.rectangle((60, 100, 960, 420), fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    code_lines = [
        "from docling_core.transforms.deserializer.doclang import DocLangDocDeserializer",
        "",
        "def parse_page(doclang_str: str) -> str:",
        "    doc = DocLangDocDeserializer().deserialize_str(doclang_str)",
        "    return doc.export_to_markdown()",
    ]
    for i, ln in enumerate(code_lines):
        d.text((80, 125 + i * 36), ln, fill=(15, 23, 42))
    d.text((60, 470), "Notice: Output preserves bounding box coordinates on a 512x512 grid.", fill=(30, 41, 59))
    im.save(path)

p_rep = WORK / "page_report.png"
p_tab = WORK / "page_table.png"
p_cod = WORK / "page_code.png"
make_doc_report(p_rep)
make_doc_table(p_tab)
make_doc_code(p_cod)

model_id = "ibm-granite/granite-docling-v2-2b"
print("Loading ibm-granite/granite-docling-v2-2b (BF16)...", flush=True)
t0 = time.time()
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="cuda").eval()
results["load_s"] = round(time.time() - t0, 2)
results["idle_vram_mib"] = get_vram_mib()
print(f"Loaded in {results['load_s']}s, idle VRAM {results['idle_vram_mib']} MiB", flush=True)

from docling_core.transforms.deserializer.doclang import DocLangDocDeserializer

def run_page(tag, img_path, prompt_text="<doclang>", max_new_tokens=4096):
    im = Image.open(img_path).convert("RGB")
    messages = [{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": prompt_text}]}]
    inputs = processor.apply_chat_template(messages, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt").to(model.device, dtype=torch.bfloat16)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    torch.cuda.synchronize()
    dt = time.time() - t0
    gen_ids = output[0, inputs["input_ids"].shape[1]:]
    ntok = int(gen_ids.shape[0])
    doclang = processor.decode(gen_ids, skip_special_tokens=False).removesuffix(processor.tokenizer.eos_token)
    peak_alloc = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
    smi = get_vram_mib()
    md_ok = False
    md_preview = ""
    try:
        doc = DocLangDocDeserializer().deserialize_str(doclang)
        md_preview = doc.export_to_markdown()[:400]
        md_ok = True
    except Exception as e:
        md_preview = f"ERR: {str(e)[:150]}"
    row = {
        "tag": tag,
        "prompt": prompt_text,
        "elapsed_s": round(dt, 3),
        "pages_per_s": round(1.0 / dt, 2) if dt > 0 else 0,
        "output_tokens": ntok,
        "tok_per_s": round(ntok / dt, 2) if dt > 0 else 0,
        "peak_alloc_mib": peak_alloc,
        "nvidia_smi_mib": smi,
        "doclang_valid": md_ok,
        "md_preview": md_preview,
        "doclang_preview": doclang[:350],
    }
    print("RUN:", json.dumps({k: v for k, v in row.items() if "preview" not in k}, ensure_ascii=False), flush=True)
    results["runs"].append(row)

# Warmup
run_page("warmup_code", p_cod, "<doclang>")
results["runs"].pop()

# 1. Full page parsing across 3 page types
run_page("report_full", p_rep, "<doclang>")
run_page("table_full", p_tab, "<doclang>")
run_page("code_full", p_cod, "<doclang>")

# 2. Task-specific prompts on report page (compare token & latency savings!)
run_page("report_table_only", p_rep, "<doclang> [<table>]")
run_page("report_ocr_only", p_rep, "<doclang> [<ocr>]")
run_page("report_ocr_layout", p_rep, "<doclang> [<ocr>, <layout>]")

# 3. Batch throughput test (batch=1 vs batch=4 on table page)
for bsz in [1, 4]:
    ims = [Image.open(p_tab).convert("RGB") for _ in range(bsz)]
    msgs = [[{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": "<doclang>"}]}] for im in ims]
    inputs = processor.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, padding=True, return_dict=True, return_tensors="pt").to(model.device, dtype=torch.bfloat16)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.inference_mode():
        out_b = model.generate(**inputs, max_new_tokens=2048, do_sample=False)
    torch.cuda.synchronize()
    dt = time.time() - t0
    tot_tok = sum(int((out_b[i, inputs["input_ids"].shape[1]:] != processor.tokenizer.pad_token_id).sum()) for i in range(bsz))
    brow = {
        "batch_size": bsz,
        "elapsed_s": round(dt, 3),
        "pages_per_s": round(bsz / dt, 2),
        "total_tok_per_s": round(tot_tok / dt, 2),
        "peak_alloc_mib": round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1),
        "nvidia_smi_mib": get_vram_mib(),
    }
    print("BATCH:", json.dumps(brow, ensure_ascii=False), flush=True)
    results["batch_runs"].append(brow)

OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("DOCLING BENCH DONE!", flush=True)
'''

wp = WORK / "worker_docling.py"
wp.write_text(worker_code, encoding="utf-8")
subprocess.run([sys.executable, str(wp)], check=True)
