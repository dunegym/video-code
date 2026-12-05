import json, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

WORK = Path("/content/qwen4_bench")
WORK.mkdir(parents=True, exist_ok=True)
OUT_JSON = WORK / "qwen4_bench_results.json"

def sh(cmd, check=False, timeout=None, env=None):
    p = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout, env=env)
    if check and p.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({p.returncode}): {cmd}\nSTDOUT:\n{p.stdout[-1500:]}\nSTDERR:\n{p.stderr[-1500:]}")
    return p

def get_vram_mib():
    p = sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    try:
        return int(p.stdout.strip().splitlines()[0])
    except Exception:
        return -1

results = {
    "env": {},
    "llama_cpp_version": "",
    "quants_bench": [],
    "param_fa": [],
    "param_batch": [],
    "param_kv": [],
    "context_128k": [],
    "vram_server": [],
    "mtp_and_quality": [],
    "strata": {},
}

# 1. Record environment
results["env"] = {
    "gpu": sh("nvidia-smi --query-gpu=name,memory.total,driver_version,power.limit,compute_cap --format=csv,noheader").stdout.strip(),
    "os": sh("grep PRETTY_NAME /etc/os-release").stdout.strip(),
    "cpu": sh("lscpu | grep 'Model name' | head -1").stdout.strip(),
    "nproc": int(sh("nproc").stdout.strip()),
    "ram": sh("free -h | grep Mem").stdout.strip(),
    "cuda": sh("nvcc --version | tail -1").stdout.strip(),
}
print("ENV:", json.dumps(results["env"], ensure_ascii=False))

# 2. Ensure hf_transfer + huggingface_hub
sh("pip install -q huggingface_hub hf_transfer openai requests", check=True)
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"

# 3. Build or fetch latest llama.cpp with CUDA sm_89
LLAMA_DIR = Path("/content/llama.cpp")
BIN_DIR = LLAMA_DIR / "build" / "bin"
if not (BIN_DIR / "llama-bench").exists():
    print("Cloning and building latest llama.cpp (CUDA sm_89)...")
    t0 = time.time()
    sh("rm -rf /content/llama.cpp && git clone --depth 1 https://github.com/ggml-org/llama.cpp /content/llama.cpp", check=True)
    sh(
        "cmake -S /content/llama.cpp -B /content/llama.cpp/build "
        "-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=89 -DLLAMA_CURL=OFF "
        "-DBUILD_SHARED_LIBS=OFF -DCMAKE_BUILD_TYPE=Release",
        check=True,
    )
    sh("cmake --build /content/llama.cpp/build --target llama-bench llama-server llama-cli -j 12", check=True)
    print(f"Built llama.cpp in {time.time()-t0:.1f}s")

LLAMA_BENCH = str(BIN_DIR / "llama-bench")
LLAMA_SERVER = str(BIN_DIR / "llama-server")
results["llama_cpp_version"] = sh(f"{LLAMA_BENCH} --version 2>&1 || true").stdout.strip()
print("llama.cpp version:", results["llama_cpp_version"])

# 4. Download Qwen4 GGUFs (share shard 2 IQ4_NL engram across quants!)
from huggingface_hub import hf_hub_download
REPO = "unsloth/Qwen4-35B-A3B-GGUF"
MDIR = WORK / "models"
MDIR.mkdir(exist_ok=True)

def dl(filename, local_subdir):
    dest_dir = MDIR / local_subdir
    dest_dir.mkdir(parents=True, exist_ok=True)
    p = hf_hub_download(repo_id=REPO, filename=filename, local_dir=str(MDIR))
    return Path(p)

print("Downloading shared engram shard 2 (11.52 GB) + 3 quant shard 1s + MTP...")
t0 = time.time()
# Download UD-IQ2_XXS shard 2 first (shared identical IQ4_NL engram)
s2_ref = dl("UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf", "UD-IQ2_XXS")
q_files = {}
for qname in ["UD-IQ1_S", "UD-IQ2_XXS", "UD-IQ3_XXS"]:
    s1 = dl(f"{qname}/Qwen4-35B-A3B-{qname}-00001-of-00002.gguf", qname)
    s2 = MDIR / qname / f"Qwen4-35B-A3B-{qname}-00002-of-00002.gguf"
    if not s2.exists():
        os.symlink(str(s2_ref), str(s2))
    q_files[qname] = {
        "path": str(s1),
        "shard1_gb": round(s1.stat().st_size / 1e9, 2),
        "shard2_gb": round(s2_ref.stat().st_size / 1e9, 2),
    }
mtp_path = dl("MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf", "MTP")
print(f"Downloads ready in {time.time()-t0:.1f}s:", q_files)

def run_bench(model_path, extra_args, label):
    cmd = f"{LLAMA_BENCH} -m {model_path} -ngl 99 -o json {extra_args}"
    print("RUN:", label, extra_args)
    p = sh(cmd, timeout=600)
    if p.returncode != 0:
        print("  ERR:", p.stderr[-400:])
        return {"label": label, "error": p.stderr[-400:]}
    try:
        rows = json.loads(p.stdout)
        out = []
        for r in rows:
            out.append({
                "n_prompt": r.get("n_prompt"),
                "n_gen": r.get("n_gen"),
                "n_depth": r.get("n_depth"),
                "n_batch": r.get("n_batch"),
                "n_ubatch": r.get("n_ubatch"),
                "flash_attn": r.get("flash_attn"),
                "type_k": r.get("type_k"),
                "type_v": r.get("type_v"),
                "avg_ts": round(r.get("avg_ts", 0), 2),
                "stddev_ts": round(r.get("stddev_ts", 0), 2),
            })
        print("  OK:", out)
        return {"label": label, "rows": out}
    except Exception as e:
        print("  PARSE ERR:", e, p.stdout[:300])
        return {"label": label, "error": str(e)}

# 5. Benchmark 3 quants (12GB / 16GB / 24GB tiers)
for qname in ["UD-IQ1_S", "UD-IQ2_XXS", "UD-IQ3_XXS"]:
    # Keep engram on CPU with -ot '.*engram.*=CPU' if needed; test default ngl=99 first
    res = run_bench(q_files[qname]["path"], "-fa 1 -p 512,2048 -n 128 -r 3", f"quant_{qname}")
    if "error" in res:
        res = run_bench(q_files[qname]["path"], "-fa 1 -ot '.*engram.*=CPU' -p 512,2048 -n 128 -r 3", f"quant_{qname}_cpu_engram")
    res["shard1_gb"] = q_files[qname]["shard1_gb"]
    res["shard2_gb"] = q_files[qname]["shard2_gb"]
    results["quants_bench"].append(res)

# Choose primary quant for sweeps (UD-IQ2_XXS if it worked, else UD-IQ1_S)
primary_q = "UD-IQ2_XXS"
primary_path = q_files[primary_q]["path"]
# Check if -ot engram=CPU was needed
ot_flag = "-ot '.*engram.*=CPU'" if any("cpu_engram" in r["label"] for r in results["quants_bench"]) else ""

# 6. Flash Attention sweep (d=4096)
for fa in [0, 1]:
    results["param_fa"].append(run_bench(primary_path, f"{ot_flag} -fa {fa} -d 4096 -p 2048 -n 128 -r 3", f"fa_{fa}"))

# 7. Batch / uBatch sweep
for b, ub in [(512, 256), (1024, 512), (2048, 512), (2048, 1024)]:
    results["param_batch"].append(run_bench(primary_path, f"{ot_flag} -fa 1 -b {b} -ub {ub} -p 2048 -n 0 -r 3", f"b{b}_ub{ub}"))

# 8. KV Cache quantization sweep (d=4096)
for kv in ["f16", "q8_0", "q4_0"]:
    results["param_kv"].append(run_bench(primary_path, f"{ot_flag} -fa 1 -ctk {kv} -ctv {kv} -d 4096 -p 0 -n 128 -r 3", f"kv_{kv}"))

# 9. Long context 0 -> 128K (131072) decay sweep
for d in [0, 4096, 16384, 32768, 65536, 131072]:
    results["context_128k"].append(run_bench(primary_path, f"{ot_flag} -fa 1 -ctk q8_0 -ctv q8_0 -d {d} -p 0 -n 128 -r 3", f"depth_{d}"))

# Save checkpoint before server tests
OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

# 10. llama-server VRAM tests (nvidia-smi) at 128K across quants, KV, np=1 vs np=4, and MTP
def start_server(model_path, extra_args, port=8091):
    cmd = f"{LLAMA_SERVER} -m {model_path} -ngl 99 {ot_flag} -fa on --port {port} --host 127.0.0.1 {extra_args}"
    logf = open(WORK / "server.log", "w")
    proc = subprocess.Popen(cmd, shell=True, stdout=logf, stderr=subprocess.STDOUT)
    for _ in range(90):
        if proc.poll() is not None:
            logf.close()
            return None, (WORK / "server.log").read_text(errors="replace")[-500:]
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                if r.status == 200:
                    time.sleep(2)
                    return proc, None
        except Exception:
            time.sleep(1)
    proc.terminate()
    logf.close()
    return None, "timeout"

vram_configs = [
    ("UD-IQ1_S_128K_q8_np1", q_files["UD-IQ1_S"]["path"], "-c 131072 -np 1 -ctk q8_0 -ctv q8_0"),
    ("UD-IQ2_XXS_128K_q4_np1", q_files["UD-IQ2_XXS"]["path"], "-c 131072 -np 1 -ctk q4_0 -ctv q4_0"),
    ("UD-IQ2_XXS_128K_q8_np1", q_files["UD-IQ2_XXS"]["path"], "-c 131072 -np 1 -ctk q8_0 -ctv q8_0"),
    ("UD-IQ2_XXS_128K_f16_np1", q_files["UD-IQ2_XXS"]["path"], "-c 131072 -np 1 -ctk f16 -ctv f16"),
    ("UD-IQ2_XXS_128K_q8_np4", q_files["UD-IQ2_XXS"]["path"], "-c 131072 -np 4 -ctk q8_0 -ctv q8_0"),
    ("UD-IQ3_XXS_128K_q8_np1", q_files["UD-IQ3_XXS"]["path"], "-c 131072 -np 1 -ctk q8_0 -ctv q8_0"),
    ("UD-IQ2_XXS_128K_q8_MTP", q_files["UD-IQ2_XXS"]["path"], f"-c 131072 -np 1 -ctk q8_0 -ctv q8_0 -md {mtp_path} --draft-max 3 --draft-p-min 0.1"),
]

for cname, mpath, cargs in vram_configs:
    print("VRAM TEST:", cname)
    proc, err = start_server(mpath, cargs)
    if proc is None:
        print("  FAIL:", err)
        results["vram_server"].append({"config": cname, "vram_mib": -1, "error": err})
    else:
        v = get_vram_mib()
        print(f"  VRAM: {v} MiB ({v/1024:.2f} GiB)")
        results["vram_server"].append({"config": cname, "vram_mib": v, "vram_gib": round(v / 1024, 2)})
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()
        time.sleep(2)

# 11. Quality & MTP speed tests on UD-IQ2_XXS (MTP OFF vs MTP ON)
from openai import OpenAI

tasks = [
    {
        "name": "tool_call",
        "messages": [{"role": "user", "content": "Check the current weather in Tokyo and convert the temperature to Fahrenheit. Call the get_weather tool."}],
        "tools": [{
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get current weather for a city",
                "parameters": {
                    "type": "object",
                    "properties": {"city": {"type": "string"}, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}},
                    "required": ["city"],
                },
            },
        }],
    },
    {
        "name": "python_coding",
        "messages": [{"role": "user", "content": "Write a concise Python class `LRUCache` with `get(key)` and `put(key, value)` in O(1) time without using OrderedDict. Keep explanation brief."}],
    },
    {
        "name": "math_reasoning",
        "messages": [{"role": "user", "content": "A server processes 35B MoE with 3B active params in 2-bit (~12 GB) at 300 GB/s memory bandwidth. Estimate the theoretical upper bound decode tok/s if bandwidth-bound and active weights are ~1.2 GB per token. Show exact calculation."}],
    },
    {
        "name": "zh_tech_qa",
        "messages": [{"role": "user", "content": "用三点简明解释 Qwen4-35B-A3B 为什么在 128K 长上下文下 KV 显存占用依然很小，以及 20B n-gram 词表放内存为什么不拖慢算力。"}],
    },
]

for mode_name, extra in [
    ("MTP_OFF", "-c 32768 -np 1 -ctk q8_0 -ctv q8_0"),
    ("MTP_ON_n3", f"-c 32768 -np 1 -ctk q8_0 -ctv q8_0 -md {mtp_path} --draft-max 3 --draft-p-min 0.1"),
]:
    print("QUALITY+SPEED MODE:", mode_name)
    proc, err = start_server(q_files["UD-IQ2_XXS"]["path"], extra, port=8092)
    if proc is None:
        results["mtp_and_quality"].append({"mode": mode_name, "error": err})
        continue
    client = OpenAI(base_url="http://127.0.0.1:8092/v1", api_key="EMPTY")
    mode_res = {"mode": mode_name, "vram_mib": get_vram_mib(), "tasks": []}
    for tk in tasks:
        t0 = time.time()
        kw = {"model": "qwen4", "messages": tk["messages"], "max_tokens": 512, "temperature": 0.2}
        if "tools" in tk:
            kw["tools"] = tk["tools"]
        try:
            resp = client.chat.completions.create(**kw)
            dt = time.time() - t0
            msg = resp.choices[0].message
            usage = resp.usage
            ctok = usage.completion_tokens if usage else 0
            tps = round(ctok / dt, 2) if dt > 0 else 0
            tcalls = [tc.function.model_dump() for tc in (msg.tool_calls or [])]
            mode_res["tasks"].append({
                "name": tk["name"],
                "completion_tokens": ctok,
                "elapsed_s": round(dt, 2),
                "tok_per_s": tps,
                "tool_calls": tcalls,
                "content_preview": (msg.content or "")[:600],
            })
            print(f"  {tk['name']}: {ctok} tok in {dt:.2f}s = {tps} tok/s | tools={tcalls}")
        except Exception as e:
            mode_res["tasks"].append({"name": tk["name"], "error": str(e)})
            print(f"  {tk['name']} ERR: {e}")
    results["mtp_and_quality"].append(mode_res)
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    time.sleep(2)

OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

# 12. Optional Strata engine test
print("Testing Strata engine...")
try:
    sh("curl -fsSL --connect-timeout 15 --max-time 120 https://github.com/Niko1221/Strata/releases/latest/download/install.sh -o /tmp/strata_install.sh && sh /tmp/strata_install.sh", check=True)
    strata_bin = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")
    sv = sh(f"{strata_bin} --version").stdout.strip()
    shelp = sh(f"{strata_bin} --help").stdout.strip()
    results["strata"]["version"] = sv
    results["strata"]["help"] = shelp[:800]
    print("Strata installed:", sv)
except Exception as e:
    results["strata"]["install_error"] = str(e)[:400]
    print("Strata install skipped/err:", e)

OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("ALL DONE! Saved to", OUT_JSON)
