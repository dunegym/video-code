import subprocess, sys
from pathlib import Path

WORK = Path("/content/svg_bench")
WORK.mkdir(parents=True, exist_ok=True)

# Pin exact versions compatible with Unlimited-SVG custom modeling code
subprocess.run(
    "pip install -q 'transformers==4.46.3' 'tokenizers==0.20.3' 'huggingface_hub==0.36.0' einops addict easydict accelerate safetensors pillow",
    shell=True, check=True,
)

worker_code = r'''
import json, os, re, subprocess, time
from pathlib import Path
from xml.etree import ElementTree
import torch
from PIL import Image, ImageDraw, ImageOps
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file
from transformers import AutoModel, AutoTokenizer

WORK = Path("/content/svg_bench")
OUT_JSON = WORK / "svg_bench_results.json"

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
    "load_time_s": 0,
    "idle_vram_mib": 0,
    "runs": [],
}

# Create 3 distinct test images
imgs = {}
im1 = Image.new("RGB", (800, 500), (255, 255, 255))
d1 = ImageDraw.Draw(im1)
d1.rounded_rectangle((40, 180, 220, 320), radius=16, fill=(47, 129, 247), outline=(20, 60, 140), width=4)
d1.rounded_rectangle((310, 180, 490, 320), radius=16, fill=(63, 185, 80), outline=(20, 100, 40), width=4)
d1.rounded_rectangle((580, 180, 760, 320), radius=16, fill=(240, 136, 62), outline=(150, 70, 20), width=4)
d1.line((220, 250, 310, 250), fill=(30, 30, 30), width=6)
d1.line((490, 250, 580, 250), fill=(30, 30, 30), width=6)
d1.polygon([(310, 250), (292, 238), (292, 262)], fill=(30, 30, 30))
d1.polygon([(580, 250), (562, 238), (562, 262)], fill=(30, 30, 30))
d1.text((85, 240), "INPUT", fill=(255, 255, 255))
d1.text((350, 240), "ENCODER", fill=(255, 255, 255))
d1.text((625, 240), "SVG OUT", fill=(255, 255, 255))
p1 = WORK / "test_diagram.png"
im1.save(p1)
imgs["diagram"] = p1

im2 = Image.new("RGB", (800, 500), (248, 250, 252))
d2 = ImageDraw.Draw(im2)
d2.line((80, 420, 740, 420), fill=(30, 41, 59), width=4)
d2.line((80, 60, 80, 420), fill=(30, 41, 59), width=4)
vals = [(140, 260, (47, 129, 247)), (260, 160, (63, 185, 80)), (380, 110, (227, 179, 65)), (500, 210, (163, 113, 247)), (620, 90, (248, 81, 73))]
for x, top, col in vals:
    d2.rectangle((x, top, x + 70, 420), fill=col, outline=(30, 41, 59), width=2)
p2 = WORK / "test_chart.png"
im2.save(p2)
imgs["chart"] = p2

im3 = Image.new("RGB", (800, 500), (135, 206, 235))
d3 = ImageDraw.Draw(im3)
d3.ellipse((600, 40, 720, 160), fill=(255, 215, 0), outline=(255, 165, 0), width=4)
d3.polygon([(0, 360), (220, 120), (440, 360)], fill=(70, 95, 120))
d3.polygon([(260, 360), (500, 150), (760, 360)], fill=(55, 80, 105))
d3.polygon([(170, 175), (220, 120), (270, 175)], fill=(245, 248, 252))
d3.rectangle((0, 360, 800, 500), fill=(40, 110, 180))
p3 = WORK / "test_scene.png"
im3.save(p3)
imgs["scene"] = p3

print("Downloading and loading baidu/Unlimited-SVG...", flush=True)
t0 = time.time()
model_path = snapshot_download("baidu/Unlimited-SVG")
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
options = {"low_cpu_mem_usage": True}
weights = list(Path(model_path).glob("model*.safetensors"))
if len(weights) == 1:
    with safe_open(weights[0], framework="pt", device="cpu") as shard:
        metadata = shard.metadata()
    if metadata is None:
        options = {"low_cpu_mem_usage": False, "state_dict": load_file(weights[0])}

model = AutoModel.from_pretrained(
    model_path, trust_remote_code=True, use_safetensors=True,
    torch_dtype=torch.bfloat16, attn_implementation="eager", **options,
).eval().cuda()
results["load_time_s"] = round(time.time() - t0, 2)
results["idle_vram_mib"] = get_vram_mib()
print(f"Loaded in {results['load_time_s']}s, idle VRAM: {results['idle_vram_mib']} MiB", flush=True)

orig_gen = model.generate

def run_one(img_name, img_path, base_size, temp, max_new_tokens=3072):
    torch.cuda.reset_peak_memory_stats()
    prep = WORK / f"prep_{img_name}_{base_size}.png"
    with Image.open(img_path) as im:
        ImageOps.pad(im.convert("RGB"), (base_size, base_size), method=Image.Resampling.BICUBIC, color=(127, 127, 127)).save(prep)

    def wrapped_gen(*args, **kwargs):
        kwargs.pop("temperature", None)
        if temp <= 0:
            kwargs.update(max_new_tokens=max_new_tokens, no_repeat_ngram_size=0, do_sample=False, repetition_penalty=1.0)
        else:
            kwargs.update(max_new_tokens=max_new_tokens, no_repeat_ngram_size=0, do_sample=True, temperature=temp, top_p=0.95, repetition_penalty=1.0)
        return orig_gen(*args, **kwargs)

    model.generate = wrapped_gen
    t0 = time.time()
    with torch.inference_mode():
        raw = model.infer(
            tokenizer, prompt="<image> SVG:", image_file=str(prep),
            output_path=str(WORK / "tmp_out"), base_size=base_size, image_size=base_size,
            crop_mode=False, eval_mode=True,
        )
    dt = time.time() - t0
    peak_alloc_mib = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
    peak_res_mib = round(torch.cuda.max_memory_reserved() / (1024 * 1024), 1)
    smi_mib = get_vram_mib()
    ntok = len(tokenizer.encode(raw))
    tps = round(ntok / dt, 2) if dt > 0 else 0
    m = re.search(r"<svg\b.*?</svg>", raw, re.DOTALL)
    valid_xml = False
    n_elems = 0
    svg_chars = 0
    if m:
        svg_txt = m.group()
        svg_chars = len(svg_txt)
        try:
            root = ElementTree.fromstring(svg_txt)
            valid_xml = True
            n_elems = sum(1 for _ in root.iter())
            (WORK / f"out_{img_name}_{base_size}_t{temp}.svg").write_text(svg_txt, encoding="utf-8")
        except Exception:
            pass
    row = {
        "image": img_name,
        "resolution": base_size,
        "temperature": temp,
        "elapsed_s": round(dt, 2),
        "output_tokens": ntok,
        "tok_per_s": tps,
        "peak_alloc_mib": peak_alloc_mib,
        "peak_reserved_mib": peak_res_mib,
        "nvidia_smi_mib": smi_mib,
        "valid_svg": valid_xml,
        "svg_elements": n_elems,
        "svg_chars": svg_chars,
    }
    print("RUN:", json.dumps(row, ensure_ascii=False), flush=True)
    results["runs"].append(row)

run_one("diagram", imgs["diagram"], 1024, 0.0, max_new_tokens=3072)
run_one("diagram", imgs["diagram"], 2048, 0.0, max_new_tokens=3072)
run_one("chart", imgs["chart"], 2048, 0.0, max_new_tokens=3072)
run_one("chart", imgs["chart"], 2048, 0.2, max_new_tokens=3072)
run_one("scene", imgs["scene"], 2048, 0.0, max_new_tokens=3072)
run_one("scene", imgs["scene"], 2048, 0.6, max_new_tokens=3072)

OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("SVG BENCH DONE!", flush=True)
'''

worker_path = WORK / "worker_svg.py"
worker_path.write_text(worker_code, encoding="utf-8")
proc = subprocess.run([sys.executable, str(worker_path)], check=True)
