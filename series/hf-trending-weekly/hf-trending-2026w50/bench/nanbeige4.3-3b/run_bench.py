import gc
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

OUT_JSON = Path("/content/nanbeige_bench_results.json")
WORK = Path("/content/nanbeige_work")
WORK.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd, timeout=None):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout)


def gpu_vram_mb():
    r = run_cmd("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    try:
        return int(r.stdout.strip().splitlines()[0])
    except Exception:
        return -1


def hw_info():
    gpu = run_cmd("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader").stdout.strip()
    cuda = run_cmd("nvcc --version | grep release").stdout.strip()
    os_rel = run_cmd("grep PRETTY_NAME /etc/os-release | cut -d= -f2 | tr -d '\"'").stdout.strip()
    cpu = run_cmd("lscpu | grep 'Model name' | cut -d: -f2").stdout.strip()
    cores = os.cpu_count()
    ram_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024**3), 1)
    return {
        "gpu": gpu,
        "cuda": cuda,
        "os": os_rel,
        "cpu": cpu,
        "cpu_cores": cores,
        "ram_gb": ram_gb,
        "python": platform.python_version(),
    }


print("=== 1. Hardware & Setup ===", flush=True)
info = hw_info()
print(json.dumps(info, ensure_ascii=False, indent=2), flush=True)

# Install huggingface_hub
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "huggingface_hub"], check=True)
from huggingface_hub import hf_hub_download

# Build latest llama.cpp with CUDA (fast with ninja/cmake on 12 cores, ~90s)
LLAMA_DIR = Path("/content/llama.cpp")
LLAMA_BENCH = LLAMA_DIR / "build" / "bin" / "llama-bench"
LLAMA_CLI = LLAMA_DIR / "build" / "bin" / "llama-cli"
LLAMA_SRV = LLAMA_DIR / "build" / "bin" / "llama-server"

if not LLAMA_BENCH.exists():
    print("Cloning & building llama.cpp (CUDA sm_89)...", flush=True)
    if not LLAMA_DIR.exists():
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/ggml-org/llama.cpp.git", str(LLAMA_DIR)], check=True)
    r_cfg = subprocess.run([
        "cmake", "-B", str(LLAMA_DIR / "build"), "-S", str(LLAMA_DIR),
        "-DGGML_CUDA=ON", "-DCMAKE_CUDA_ARCHITECTURES=89", "-DLLAMA_BUILD_TESTS=OFF", "-DLLAMA_CURL=OFF"
    ], text=True, capture_output=True)
    if r_cfg.returncode != 0:
        print("cmake err:", r_cfg.stderr[-1000:], flush=True)
        sys.exit(1)
    r_bld = subprocess.run([
        "cmake", "--build", str(LLAMA_DIR / "build"), "--config", "Release",
        "--target", "llama-bench", "llama-cli", "llama-server", "-j", str(os.cpu_count() or 8)
    ], text=True, capture_output=True)
    if r_bld.returncode != 0:
        print("build err:", r_bld.stderr[-1500:], flush=True)
        sys.exit(1)

git_rev = run_cmd(f"git -C {LLAMA_DIR} rev-parse --short HEAD").stdout.strip()
info["llama_cpp_rev"] = git_rev
print(f"llama.cpp built cleanly at rev {git_rev}", flush=True)

# Download official GGUF tiers
GGUF_FILES = {
    "Q4_K_M": "Nanbeige4.3-3B-Q4_K_M.gguf",
    "Q6_K": "Nanbeige4.3-3B-Q6_K.gguf",
    "Q8_0": "Nanbeige4.3-3B-Q8_0.gguf",
    "BF16": "Nanbeige4.3-3B-BF16.gguf",
}
gguf_paths = {}
for tier, fname in GGUF_FILES.items():
    t0 = time.perf_counter()
    p = hf_hub_download("Nanbeige/Nanbeige4.3-3B-GGUF", fname, local_dir=str(WORK / "gguf"))
    sz_gb = round(Path(p).stat().st_size / 1e9, 2)
    gguf_paths[tier] = {"path": p, "size_gb": sz_gb}
    print(f"  Downloaded {tier}: {sz_gb} GB ({time.perf_counter()-t0:.1f}s)", flush=True)

results = {
    "hardware": info,
    "gguf_files": {k: {"filename": GGUF_FILES[k], "size_gb": v["size_gb"]} for k, v in gguf_paths.items()},
    "quant_ladder": {},
    "param_ablation": {},
    "context_scaling": {},
    "vram_matrix": {},
    "transformers_compare": {},
    "qualitative": {},
}


def run_llama_bench(model_path, extra_args=""):
    cmd = f"{LLAMA_BENCH} -m {model_path} -ngl 99 -o json -r 3 {extra_args}"
    r = run_cmd(cmd, timeout=600)
    if r.returncode != 0:
        return {"error": (r.stderr + r.stdout)[-400:]}
    try:
        rows = json.loads(r.stdout)
        return rows
    except Exception as e:
        return {"error": f"parse err: {e} | {r.stdout[:300]}"}


print("\n=== 2. Quantization Ladder (llama-bench pp512 / tg128, FA=1) ===", flush=True)
for tier in ("Q4_K_M", "Q6_K", "Q8_0", "BF16"):
    rows = run_llama_bench(gguf_paths[tier]["path"], "-fa 1 -p 512 -n 128")
    if isinstance(rows, list):
        pp = next((x["avg_ts"] for x in rows if x.get("n_prompt") == 512 and x.get("n_gen") == 0), None)
        tg = next((x["avg_ts"] for x in rows if x.get("n_gen") == 128 and x.get("n_prompt") == 0), None)
        results["quant_ladder"][tier] = {
            "size_gb": gguf_paths[tier]["size_gb"],
            "pp512_tps": round(pp, 2) if pp else None,
            "tg128_tps": round(tg, 2) if tg else None,
        }
        print(f"  {tier:6s} ({gguf_paths[tier]['size_gb']} GB): pp512={pp:.1f} tok/s | tg128={tg:.1f} tok/s", flush=True)
    else:
        results["quant_ladder"][tier] = rows
        print(f"  {tier}: {rows}", flush=True)

print("\n=== 3. Parameter Ablation on Q6_K (FA, Batch, KV Cache) ===", flush=True)
q6 = gguf_paths["Q6_K"]["path"]
ablations = [
    ("fa_off_f16", "-fa 0 -ctk f16 -ctv f16 -b 2048 -ub 512 -p 512 -n 128"),
    ("fa_on_f16", "-fa 1 -ctk f16 -ctv f16 -b 2048 -ub 512 -p 512 -n 128"),
    ("fa_on_q8_q5", "-fa 1 -ctk q8_0 -ctv q5_1 -b 2048 -ub 512 -p 512 -n 128"),
    ("fa_on_q8_q8", "-fa 1 -ctk q8_0 -ctv q8_0 -b 2048 -ub 512 -p 512 -n 128"),
    ("fa_on_q4_q4", "-fa 1 -ctk q4_0 -ctv q4_0 -b 2048 -ub 512 -p 512 -n 128"),
    ("fa_on_b512", "-fa 1 -ctk f16 -ctv f16 -b 512 -ub 256 -p 512 -n 128"),
]
for name, args in ablations:
    rows = run_llama_bench(q6, args)
    if isinstance(rows, list):
        pp = next((x["avg_ts"] for x in rows if x.get("n_prompt") == 512 and x.get("n_gen") == 0), None)
        tg = next((x["avg_ts"] for x in rows if x.get("n_gen") == 128 and x.get("n_prompt") == 0), None)
        results["param_ablation"][name] = {"pp512_tps": round(pp, 2) if pp else None, "tg128_tps": round(tg, 2) if tg else None}
        print(f"  {name:14s}: pp512={pp:.1f} tok/s | tg128={tg:.1f} tok/s", flush=True)
    else:
        results["param_ablation"][name] = rows
        print(f"  {name}: {rows}", flush=True)

print("\n=== 4. 128K Long Context Scaling (Q6_K, FA=1, KV q8_0/q5_1) ===", flush=True)
for depth in (0, 4096, 16384, 32768, 65536, 131072):
    rows = run_llama_bench(q6, f"-fa 1 -ctk q8_0 -ctv q5_1 -d {depth} -p 512 -n 64")
    if isinstance(rows, list):
        pp = next((x["avg_ts"] for x in rows if x.get("n_prompt") == 512 and x.get("n_gen") == 0), None)
        tg = next((x["avg_ts"] for x in rows if x.get("n_gen") == 64 and x.get("n_prompt") == 0), None)
        results["context_scaling"][str(depth)] = {"pp512_tps": round(pp, 2) if pp else None, "tg64_tps": round(tg, 2) if tg else None}
        print(f"  depth={depth:6d}: pp512={pp:.1f} tok/s | tg64={tg:.1f} tok/s", flush=True)
    else:
        results["context_scaling"][str(depth)] = rows
        print(f"  depth={depth:6d}: {rows}", flush=True)

print("\n=== 5. Consumer VRAM Redline via llama-server + nvidia-smi ===", flush=True)
vram_cases = [
    ("Q4_K_M_32K_q5", gguf_paths["Q4_K_M"]["path"], 32768, "q5_1", "q5_1", 1),
    ("Q4_K_M_128K_q5", gguf_paths["Q4_K_M"]["path"], 131072, "q5_1", "q5_1", 1),
    ("Q6_K_32K_f16", gguf_paths["Q6_K"]["path"], 32768, "f16", "f16", 1),
    ("Q6_K_128K_f16", gguf_paths["Q6_K"]["path"], 131072, "f16", "f16", 1),
    ("Q6_K_128K_q8q5", gguf_paths["Q6_K"]["path"], 131072, "q8_0", "q5_1", 1),
    ("Q6_K_128K_q8q5_np4", gguf_paths["Q6_K"]["path"], 131072, "q8_0", "q5_1", 4),
    ("Q8_0_128K_q8", gguf_paths["Q8_0"]["path"], 131072, "q8_0", "q8_0", 1),
    ("BF16_128K_f16", gguf_paths["BF16"]["path"], 131072, "f16", "f16", 1),
]
for label, mpath, ctx, ctk, ctv, np_slots in vram_cases:
    proc = subprocess.Popen(
        [str(LLAMA_SRV), "-m", mpath, "-ngl", "99", "-fa", "on", "-c", str(ctx),
         "-ctk", ctk, "-ctv", ctv, "-np", str(np_slots), "--port", "18080"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    ok = False
    vram = -1
    for _ in range(40):
        if proc.poll() is not None:
            break
        r = run_cmd("curl -s http://127.0.0.1:18080/health")
        if '"ok"' in r.stdout:
            ok = True
            vram = gpu_vram_mb()
            break
        time.sleep(0.5)
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
    time.sleep(0.8)
    results["vram_matrix"][label] = {"ctx": ctx, "ctk": ctk, "ctv": ctv, "np": np_slots, "ok": ok, "vram_mb": vram, "vram_gb": round(vram / 1024, 2) if vram > 0 else None}
    print(f"  {label:20s}: ok={ok} vram={vram} MB ({vram/1024:.2f} GB)", flush=True)

print("\n=== 6. Transformers BF16 Comparison (GPU) ===", flush=True)
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    t0 = time.perf_counter()
    tok = AutoTokenizer.from_pretrained("Nanbeige/Nanbeige4.3-3B", use_fast=False, trust_remote_code=True)
    mod = AutoModelForCausalLM.from_pretrained(
        "Nanbeige/Nanbeige4.3-3B", torch_dtype=torch.bfloat16, device_map="cuda", trust_remote_code=True
    ).eval()
    load_s = round(time.perf_counter() - t0, 2)
    idle_vram = gpu_vram_mb()
    prompt = tok.apply_chat_template([{"role": "user", "content": "Explain Looped Transformer in 3 bullet points."}], add_generation_prompt=True, enable_thinking=False, return_tensors="pt").to("cuda")
    # warmup
    with torch.inference_mode():
        _ = mod.generate(prompt, max_new_tokens=16, do_sample=False)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    with torch.inference_mode():
        out = mod.generate(prompt, max_new_tokens=128, do_sample=False)
    torch.cuda.synchronize()
    el = time.perf_counter() - t0
    gen_n = out.shape[-1] - prompt.shape[-1]
    tps = round(gen_n / el, 2)
    peak_vram = gpu_vram_mb()
    results["transformers_compare"] = {"load_s": load_s, "idle_vram_mb": idle_vram, "peak_vram_mb": peak_vram, "gen_tokens": int(gen_n), "elapsed_s": round(el, 3), "tg_tps": tps}
    print(f"  Transformers BF16: load={load_s}s | tg={tps} tok/s ({gen_n} tok / {el:.2f}s) | vram={peak_vram} MB", flush=True)
    del mod, tok
    gc.collect()
    torch.cuda.empty_cache()
except Exception as e:
    results["transformers_compare"] = {"error": str(e)[:300]}
    print("  Transformers err:", e, flush=True)

print("\n=== 7. Qualitative Spot Checks on Q6_K (via llama-server OpenAI API) ===", flush=True)
proc = subprocess.Popen(
    [str(LLAMA_SRV), "-m", q6, "-ngl", "99", "-fa", "on", "-c", "32768",
     "-ctk", "q8_0", "-ctv", "q5_1", "-np", "1", "--jinja", "--port", "18081"],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
)
for _ in range(40):
    if '"ok"' in run_cmd("curl -s http://127.0.0.1:18081/health").stdout:
        break
    time.sleep(0.5)

import urllib.request
def chat_q(prompt, enable_thinking=True, max_tokens=1024, temp=0.6):
    body = {
        "model": "nanbeige",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temp,
        "chat_template_kwargs": {"enable_thinking": enable_thinking},
    }
    req = urllib.request.Request(
        "http://127.0.0.1:18081/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=180) as r:
        res = json.loads(r.read().decode("utf-8"))
    el = round(time.perf_counter() - t0, 2)
    msg = res["choices"][0]["message"]
    usage = res.get("usage", {})
    return {
        "elapsed_s": el,
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "reasoning": (msg.get("reasoning_content") or "")[:400],
        "content": (msg.get("content") or "")[:600],
    }

TASKS = [
    ("math_thinking", "一个水池有进水管和出水管，单开进水管6小时注满，单开出水管9小时放空。若两管同时打开，多少小时注满空池？请给出简明步骤和最终数字。", True),
    ("math_nonthinking", "一个水池有进水管和出水管，单开进水管6小时注满，单开出水管9小时放空。若两管同时打开，多少小时注满空池？请给出简明步骤和最终数字。", False),
    ("code_python", "用 Python 写一个支持 O(1) get/put 的 LRU Cache（不使用 functools.lru_cache），附带 2 行核心测试。", False),
    ("powershell_cmd", "在 Windows PowerShell 5.1 中，如何递归查找当前目录下大于 50MB 的 .mp4 文件并按体积降序显示前 5 个？只给一条可直接运行的命令并简短解释。", False),
]
for tname, pr, think in TASKS:
    try:
        ans = chat_q(pr, enable_thinking=think)
        results["qualitative"][tname] = ans
        print(f"  [{tname}] {ans['elapsed_s']}s | tok={ans['completion_tokens']} | {ans['content'][:100].replace(chr(10), ' ')}", flush=True)
    except Exception as e:
        results["qualitative"][tname] = {"error": str(e)[:200]}
        print(f"  [{tname}] err: {e}", flush=True)

proc.terminate()
proc.wait(timeout=5)

OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n=== DONE! Saved to", OUT_JSON, "===", flush=True)
