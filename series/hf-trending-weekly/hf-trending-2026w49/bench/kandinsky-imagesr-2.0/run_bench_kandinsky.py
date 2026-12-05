import subprocess, sys
from pathlib import Path

WORK = Path("/content/kandinsky_bench")
WORK.mkdir(parents=True, exist_ok=True)

# Clean previous model cache to keep disk fresh
subprocess.run("rm -rf /content/svg_bench /root/.cache/huggingface/hub/models--baidu--Unlimited-SVG", shell=True)

print("Installing kandinsky-image-sr runtime...", flush=True)
subprocess.run(
    'pip install -q "kandinsky-image-sr @ https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0-GGUF/resolve/main/python/kandinsky_image_sr-1.1.1-py3-none-any.whl" diffusers accelerate safetensors pillow',
    shell=True, check=True,
)

worker_code = r'''
import json, subprocess, time
from pathlib import Path
import torch
from PIL import Image, ImageDraw
from kandinsky_image_sr import KandinskyImageSRPipeline

WORK = Path("/content/kandinsky_bench")
OUT_JSON = WORK / "kandinsky_bench_results.json"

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
    "variants": [],
    "runs": [],
}

# Create 2 synthetic test images (512x512 and 1024x1024) with sharp text, fine stripes, and gradients
def make_test_img(size, path):
    im = Image.new("RGB", (size, size), (24, 30, 42))
    d = ImageDraw.Draw(im)
    # Gradient sky + fine grid + crisp text/numbers to test hallucination vs fidelity
    for y in range(0, size // 2):
        c = int(30 + 90 * y / (size // 2))
        d.line((0, y, size, y), fill=(c // 2, c, min(255, c + 60)))
    for x in range(0, size, max(8, size // 32)):
        d.line((x, size // 2, x, size), fill=(60, 80, 110), width=1)
    d.ellipse((size // 8, size // 8, size // 3, size // 3), fill=(255, 210, 40), outline=(255, 160, 20), width=3)
    d.rounded_rectangle((size // 10, int(size * 0.58), int(size * 0.9), int(size * 0.88)), radius=16, fill=(245, 247, 250), outline=(47, 129, 247), width=4)
    d.text((size // 6, int(size * 0.65)), "SERIAL: KND-2026-8491", fill=(15, 23, 42))
    d.text((size // 6, int(size * 0.75)), "RESOLUTION TEST 1234567890", fill=(47, 129, 247))
    im.save(path)

p512 = WORK / "in_512.png"
p1024 = WORK / "in_1024.png"
make_test_img(512, p512)
make_test_img(1024, p1024)

print("Loading BF16 Kandinsky-ImageSR-2.0...", flush=True)
t0 = time.time()
pipe = KandinskyImageSRPipeline.from_pretrained("kandinskylab/Kandinsky-ImageSR-2.0", dtype=torch.bfloat16).to("cuda")
load_s = round(time.time() - t0, 2)
idle_vram = get_vram_mib()
results["variants"].append({"name": "BF16", "load_s": load_s, "idle_vram_mib": idle_vram})
print(f"Loaded BF16 in {load_s}s, idle VRAM {idle_vram} MiB", flush=True)

# Warmup
_ = pipe(str(p512), upscale_factor=1, creativity=4).images[0]
torch.cuda.synchronize()

def bench_run(tag, img_path, scale, creativity, repeats=2):
    times = []
    torch.cuda.reset_peak_memory_stats()
    out_im = None
    for _ in range(repeats):
        torch.cuda.synchronize()
        t0 = time.time()
        out_im = pipe(str(img_path), upscale_factor=scale, creativity=creativity).images[0]
        torch.cuda.synchronize()
        times.append(round(time.time() - t0, 3))
    peak_alloc = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
    peak_res = round(torch.cuda.max_memory_reserved() / (1024 * 1024), 1)
    smi = get_vram_mib()
    med = sorted(times)[len(times) // 2]
    row = {
        "tag": tag,
        "input_size": Image.open(img_path).size[0],
        "output_size": out_im.size[0],
        "scale": scale,
        "creativity": creativity,
        "times_s": times,
        "median_s": med,
        "peak_alloc_mib": peak_alloc,
        "peak_reserved_mib": peak_res,
        "nvidia_smi_mib": smi,
    }
    print("RUN:", json.dumps(row, ensure_ascii=False), flush=True)
    results["runs"].append(row)

# 1. Scale matrix at 512x512 (x1, x2, x4)
for sc in [1, 2, 4]:
    bench_run(f"BF16_512_x{sc}_c4", p512, sc, 4, repeats=2)

# 2. Scale matrix at 1024x1024 (x1, x2, x4) - directly comparable to official H100 table!
for sc in [1, 2, 4]:
    bench_run(f"BF16_1024_x{sc}_c4", p1024, sc, 4, repeats=2)

# 3. Creativity sweep on 512x512 x2 (c=0, c=4, c=8)
for cr in [0, 8]:
    bench_run(f"BF16_512_x2_c{cr}", p512, 2, cr, repeats=2)

# 4. Try torch.compile on transformer for x1 and x2 at 1024
try:
    print("Compiling transformer with torch.compile...", flush=True)
    pipe.transformer = torch.compile(pipe.transformer, mode="reduce-overhead")
    _ = pipe(str(p512), upscale_factor=1, creativity=4).images[0]
    torch.cuda.synchronize()
    bench_run("BF16_compiled_1024_x1_c4", p1024, 1, 4, repeats=2)
    bench_run("BF16_compiled_1024_x2_c4", p1024, 2, 4, repeats=2)
except Exception as e:
    print("torch.compile skipped:", e, flush=True)
    results["compile_error"] = str(e)[:300]

OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("KANDINSKY BENCH DONE!", flush=True)
'''

wp = WORK / "worker_kandinsky.py"
wp.write_text(worker_code, encoding="utf-8")
subprocess.run([sys.executable, str(wp)], check=True)
