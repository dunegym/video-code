import json, os, shutil, subprocess, time, urllib.request
from pathlib import Path
from openai import OpenAI

WORK = Path("/content/strata_bench")
CFG = Path("/root/.local/share/strata/install/strata-qwen4-35b-a3b-compact.json")
CFG_MTP = WORK / "strata-qwen4-35b-a3b-compact-mtp.json"
OUT_JSON = WORK / "strata_qwen4_mtp_bench.json"
strata = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")

def sh(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)

def get_vram_mib():
    try:
        return int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits").stdout.strip().splitlines()[0])
    except Exception:
        return -1

cfg = json.loads(CFG.read_text(encoding="utf-8"))
cfg["drafting"] = "mtp"
CFG_MTP.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

out = {"drafting": "mtp", "vram_mib": -1, "tasks": []}
logf = open(WORK / "strata_mtp.log", "w")
proc = subprocess.Popen([strata, "serve", "--profile", str(CFG_MTP), "--host", "127.0.0.1", "--port", "8096"], stdout=logf, stderr=subprocess.STDOUT)

ready = False
for _ in range(120):
    if proc.poll() is not None:
        logf.close()
        break
    try:
        with urllib.request.urlopen("http://127.0.0.1:8096/v1/models", timeout=2) as r:
            if r.status == 200:
                ready = True
                time.sleep(3)
                break
    except Exception:
        time.sleep(2)

if ready:
    out["vram_mib"] = get_vram_mib()
    out["vram_gib"] = round(out["vram_mib"] / 1024, 2)
    print(f"STRATA+MTP READY! VRAM = {out['vram_mib']} MiB ({out['vram_gib']} GiB)", flush=True)
    client = OpenAI(base_url="http://127.0.0.1:8096/v1", api_key="EMPTY")
    model_id = client.models.list().data[0].id
    _ = client.chat.completions.create(model=model_id, messages=[{"role": "user", "content": "Hi"}], max_tokens=16, temperature=0.0)
    tasks = [
        ("tool_call", [{"role": "user", "content": "Check the current weather in Tokyo and convert the temperature to Fahrenheit. Call the get_weather tool."}], [{
            "type": "function",
            "function": {"name": "get_weather", "description": "Get weather", "parameters": {"type": "object", "properties": {"city": {"type": "string"}, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}}, "required": ["city"]}}
        }]),
        ("python_coding", [{"role": "user", "content": "Write a concise Python class `LRUCache` with `get(key)` and `put(key, value)` in O(1) time without OrderedDict."}], None),
        ("math_reasoning", [{"role": "user", "content": "A server processes 35B MoE with 3B active params at 300 GB/s memory bandwidth, reading ~1.2 GB of active weights per token. Estimate the theoretical upper bound decode tok/s. Show exact calculation concisely."}], None),
        ("zh_tech_qa", [{"role": "user", "content": "用三点简明解释 Qwen4-35B-A3B 在开启 128K 上下文窗口时为什么 KV 显存占用依然很小，以及 20B n-gram 词表放内存为什么不拖慢算力。"}], None),
    ]
    for name, msgs, tools in tasks:
        t0 = time.time()
        kw = {"model": model_id, "messages": msgs, "max_tokens": 2048, "temperature": 0.2}
        if tools:
            kw["tools"] = tools
        resp = client.chat.completions.create(**kw)
        dt = time.time() - t0
        msg = resp.choices[0].message
        u = resp.usage
        ctok = u.completion_tokens if u else 0
        tps = round(ctok / dt, 2) if dt > 0 else 0
        row = {"name": name, "completion_tokens": ctok, "elapsed_s": round(dt, 2), "tok_per_s": tps, "content_preview": (msg.content or "")[:400]}
        out["tasks"].append(row)
        print(f"STRATA+MTP {name}: {ctok} tok in {dt:.2f}s = {tps} tok/s", flush=True)
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    logf.close()
else:
    proc.kill()
    logf.close()
    out["error"] = (WORK / "strata_mtp.log").read_text(errors="replace")[-1200:]
    print("STRATA+MTP ERR:", out["error"][-500:], flush=True)

OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("STRATA+MTP DONE!", flush=True)
