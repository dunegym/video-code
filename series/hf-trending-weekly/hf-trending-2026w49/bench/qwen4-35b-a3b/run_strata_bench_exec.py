import json, os, shutil, subprocess, time, urllib.request
from pathlib import Path

WORK = Path("/content/strata_bench")
WORK.mkdir(parents=True, exist_ok=True)
OUT_JSON = WORK / "strata_qwen4_bench.json"
strata = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")
CFG = "/root/.local/share/strata/install/strata-qwen4-35b-a3b-compact.json"

def sh(cmd, timeout=None):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout)

def get_vram_mib():
    try:
        return int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits").stdout.strip().splitlines()[0])
    except Exception:
        return -1

# Inspect config first
cfg_txt = Path(CFG).read_text(encoding="utf-8")
print("CONFIG:", cfg_txt[:800], flush=True)

sh("pip install -q openai requests")
from openai import OpenAI

out = {"version": sh(f"{strata} --version").stdout.strip(), "config": json.loads(cfg_txt), "vram_mib": -1, "tasks": [], "prefill_test": {}}

logf = open(WORK / "strata_serve.log", "w")
proc = subprocess.Popen([strata, "serve", "--profile", CFG, "--host", "127.0.0.1", "--port", "8095"], stdout=logf, stderr=subprocess.STDOUT)

ready = False
for i in range(180):
    if proc.poll() is not None:
        logf.close()
        print("STRATA EXITED EARLY:\n", (WORK / "strata_serve.log").read_text(errors="replace")[-1200:], flush=True)
        break
    try:
        with urllib.request.urlopen("http://127.0.0.1:8095/v1/models", timeout=2) as r:
            if r.status == 200:
                ready = True
                time.sleep(3)
                break
    except Exception:
        time.sleep(2)

if ready:
    out["vram_mib"] = get_vram_mib()
    out["vram_gib"] = round(out["vram_mib"] / 1024, 2)
    print(f"STRATA READY! VRAM = {out['vram_mib']} MiB ({out['vram_gib']} GiB)", flush=True)
    client = OpenAI(base_url="http://127.0.0.1:8095/v1", api_key="EMPTY")
    models = client.models.list().data
    model_id = models[0].id if models else "qwen4"
    out["served_model"] = model_id
    print("Served model:", model_id, flush=True)

    # Warmup
    _ = client.chat.completions.create(model=model_id, messages=[{"role": "user", "content": "Hi"}], max_tokens=16, temperature=0.0)

    # 1. Measure TTFT + decode speed on a ~2048-token prompt (streaming)
    long_text = ("The Qwen4-35B-A3B architecture combines Gated DeltaNet linear attention with Qwen Sparse Attention and a 20B n-gram embedding table. " * 90)
    t0 = time.time()
    ttft = None
    chunks = 0
    stream = client.chat.completions.create(
        model=model_id,
        messages=[{"role": "user", "content": long_text + "\n\nSummarize the architecture in 5 bullet points."}],
        max_tokens=256, temperature=0.2, stream=True, stream_options={"include_usage": True},
    )
    usage = None
    for ch in stream:
        if ch.choices and (getattr(ch.choices[0].delta, "content", None) or getattr(ch.choices[0].delta, "reasoning_content", None) or getattr(ch.choices[0].delta, "reasoning", None)):
            if ttft is None:
                ttft = time.time() - t0
            chunks += 1
        if getattr(ch, "usage", None):
            usage = ch.usage
    total_dt = time.time() - t0
    ptok = usage.prompt_tokens if usage else 2000
    ctok = usage.completion_tokens if usage else chunks
    gen_dt = max(0.01, total_dt - (ttft or 0))
    out["prefill_test"] = {
        "prompt_tokens": ptok,
        "completion_tokens": ctok,
        "ttft_s": round(ttft or 0, 3),
        "prefill_tps": round(ptok / max(ttft or 0.01, 0.01), 2),
        "decode_tps": round(ctok / gen_dt, 2),
        "e2e_tps": round(ctok / total_dt, 2),
        "total_s": round(total_dt, 2),
    }
    print("PREFILL+DECODE:", json.dumps(out["prefill_test"]), flush=True)

    # 2. Run 4 tasks with max_tokens=2048 so thinking completes cleanly!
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
        tcalls = [tc.function.model_dump() for tc in (msg.tool_calls or [])]
        row = {
            "name": name,
            "completion_tokens": ctok,
            "elapsed_s": round(dt, 2),
            "tok_per_s": tps,
            "tool_calls": tcalls,
            "content_preview": (msg.content or "")[:500],
        }
        out["tasks"].append(row)
        print(f"TASK {name}: {ctok} tok in {dt:.2f}s = {tps} tok/s | content_len={len(msg.content or '')} | tools={tcalls}", flush=True)

    # Also grab server log tail for any Strata telemetry (MTP acceptance etc.)
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    logf.close()
    out["log_tail"] = (WORK / "strata_serve.log").read_text(errors="replace")[-1500:]
    out["vram_after_peak_mib"] = out["vram_mib"]
else:
    proc.kill()
    logf.close()
    out["error"] = (WORK / "strata_serve.log").read_text(errors="replace")[-1500:]

OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("STRATA BENCH DONE!", flush=True)
