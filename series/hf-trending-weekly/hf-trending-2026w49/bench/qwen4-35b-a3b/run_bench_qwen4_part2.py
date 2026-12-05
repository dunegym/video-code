import json, os, shutil, subprocess, time, urllib.request
from pathlib import Path
from openai import OpenAI

WORK = Path("/content/qwen4_bench")
MDIR = WORK / "models"
LLAMA_SERVER = "/content/llama.cpp/build/bin/llama-server"
OUT_JSON = WORK / "qwen4_part2_results.json"

def sh(cmd, timeout=None):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout)

def kill_servers():
    sh("pkill -9 -f llama-server || true")
    for _ in range(15):
        if get_vram_mib() < 500:
            break
        time.sleep(1)

def get_vram_mib():
    p = sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    try:
        return int(p.stdout.strip().splitlines()[0])
    except Exception:
        return -1

def start_server(args_list, port=8091):
    kill_servers()
    cmd = [LLAMA_SERVER, "-ngl", "99", "-fa", "on", "--port", str(port), "--host", "127.0.0.1"] + args_list
    logf = open(WORK / "server_p2.log", "w")
    proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT)
    for _ in range(90):
        if proc.poll() is not None:
            logf.close()
            return None, (WORK / "server_p2.log").read_text(errors="replace")[-600:]
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                if r.status == 200:
                    time.sleep(2)
                    return proc, None
        except Exception:
            time.sleep(1)
    proc.kill()
    logf.close()
    return None, "timeout"

p_iq1 = str(MDIR / "UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf")
p_iq2 = str(MDIR / "UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf")
p_iq3 = str(MDIR / "UD-IQ3_XXS/Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf")
p_mtp = str(MDIR / "MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf")

out = {"vram_server": [], "mtp_and_quality": [], "strata": {}}

# 1. Clean VRAM tests
vram_configs = [
    ("UD-IQ1_S_128K_q8_np1", ["-m", p_iq1, "-c", "131072", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]),
    ("UD-IQ2_XXS_128K_q4_np1", ["-m", p_iq2, "-c", "131072", "-np", "1", "-ctk", "q4_0", "-ctv", "q4_0"]),
    ("UD-IQ2_XXS_128K_q8_np1", ["-m", p_iq2, "-c", "131072", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]),
    ("UD-IQ2_XXS_128K_f16_np1", ["-m", p_iq2, "-c", "131072", "-np", "1", "-ctk", "f16", "-ctv", "f16"]),
    ("UD-IQ2_XXS_128K_q8_np4", ["-m", p_iq2, "-c", "131072", "-np", "4", "-ctk", "q8_0", "-ctv", "q8_0"]),
    ("UD-IQ3_XXS_128K_q8_np1", ["-m", p_iq3, "-c", "131072", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]),
    ("UD-IQ2_XXS_128K_q8_MTP", ["-m", p_iq2, "-c", "131072", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0", "-md", p_mtp, "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.1"]),
]

for cname, cargs in vram_configs:
    print("VRAM TEST:", cname)
    proc, err = start_server(cargs, port=8091)
    if proc is None:
        print("  FAIL:", err[-250:])
        out["vram_server"].append({"config": cname, "vram_mib": -1, "error": err[-300:]})
    else:
        v = get_vram_mib()
        print(f"  VRAM: {v} MiB ({v/1024:.2f} GiB)")
        out["vram_server"].append({"config": cname, "vram_mib": v, "vram_gib": round(v / 1024, 2)})
        kill_servers()

# 2. Quality & MTP speed tests on UD-IQ2_XXS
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
    ("MTP_OFF", ["-m", p_iq2, "-c", "32768", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]),
    ("MTP_ON_n3", ["-m", p_iq2, "-c", "32768", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0", "-md", p_mtp, "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.1"]),
]:
    print("QUALITY+SPEED MODE:", mode_name)
    proc, err = start_server(extra, port=8092)
    if proc is None:
        print("  FAIL:", err[-300:])
        out["mtp_and_quality"].append({"mode": mode_name, "error": err[-300:]})
        continue
    v = get_vram_mib()
    client = OpenAI(base_url="http://127.0.0.1:8092/v1", api_key="EMPTY")
    mode_res = {"mode": mode_name, "vram_mib": v, "vram_gib": round(v/1024, 2), "tasks": []}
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
                "content_preview": (msg.content or "")[:700],
            })
            print(f"  {tk['name']}: {ctok} tok in {dt:.2f}s = {tps} tok/s | tools={tcalls}")
        except Exception as e:
            mode_res["tasks"].append({"name": tk["name"], "error": str(e)})
            print(f"  {tk['name']} ERR: {e}")
    out["mtp_and_quality"].append(mode_res)
    kill_servers()

# 3. Quick Strata bench check
strata_bin = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")
if strata_bin and Path(strata_bin).exists():
    out["strata"]["bench_help"] = sh(f"{strata_bin} bench --help").stdout[:600]
    out["strata"]["doctor"] = sh(f"{strata_bin} doctor").stdout[:600]
    print("Strata bench help:", out["strata"]["bench_help"][:300])

OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("PART 2 DONE!")
