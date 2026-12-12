import gc
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

# Free any cached CUDA memory in the persistent kernel from prior runs
try:
    import torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
except Exception:
    pass

OUT_JSON = Path("/content/acemusic_bench_results.json")
WORK = Path("/content/acemusic_work")
WORK.mkdir(parents=True, exist_ok=True)
MODELS_DIR = WORK / "models"


def run_cmd(cmd, timeout=None, env=None):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout, env=env)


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


class VRAMMonitor:
    def __init__(self, interval=0.3):
        self.interval = interval
        self.peak = 0
        self._stop = False
        self._t = threading.Thread(target=self._loop, daemon=True)

    def _loop(self):
        while not self._stop:
            v = gpu_vram_mb()
            if v > self.peak:
                self.peak = v
            time.sleep(self.interval)

    def start(self):
        self.peak = gpu_vram_mb()
        self._t.start()

    def stop(self):
        self._stop = True
        self._t.join(timeout=2)
        return self.peak


def audio_duration_s(path):
    r = run_cmd(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{path}'")
    try:
        return round(float(r.stdout.strip()), 2)
    except Exception:
        return None


env = os.environ.copy()
env["PATH"] = f"{Path.home()}/.local/bin:{Path.home()}/.acemusic/bin:" + env.get("PATH", "")
acemusic_bin = "/root/.local/bin/acemusic"

# Kill any stale acemusic workers first
run_cmd(f"{acemusic_bin} service stop", env=env)
run_cmd("pkill -f acemusic || true", env=env)
time.sleep(2)

info = hw_info()
info["acemusic_version"] = run_cmd(f"{acemusic_bin} --version", env=env).stdout.strip()
base_vram = gpu_vram_mb()
print(f"=== ACE-Music-V1-Flash Bench | base_vram={base_vram} MB ===", flush=True)
# Also print lm.log from previous attempt just for diagnostic visibility
lm_log = Path("/root/.local/share/acemusic/outputs/logs/lm.log")
if lm_log.exists():
    print("Prev lm.log tail:", lm_log.read_text(errors="replace")[-600:], flush=True)

folder_sizes = {}
for sub in ("lm", "lm-int8", "lm-fp8", "lm-int4", "drafter", "dit", "decoder"):
    p = MODELS_DIR / sub
    if p.exists():
        folder_sizes[sub] = round(sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e9, 2)

results = {
    "hardware": info,
    "base_vram_mb": base_vram,
    "folder_sizes_gb": folder_sizes,
    "configs": {},
}

# Check if vllm works or if transformers/nanovllm backend is needed
def bench_cfg(name, extra_flags, run_qual=False):
    print(f"\n=== Config: {name} | flags: {extra_flags} ===", flush=True)
    run_cmd(f"{acemusic_bin} service stop", env=env)
    run_cmd("pkill -f 'acemusic/runtime' || true", env=env)
    time.sleep(2)

    t0 = time.perf_counter()
    st = run_cmd(f"{acemusic_bin} service start --models '{MODELS_DIR}' {extra_flags}", timeout=360, env=env)
    start_s = round(time.perf_counter() - t0, 2)
    if st.returncode != 0:
        err_tail = (st.stderr + st.stdout)[-400:]
        lml = lm_log.read_text(errors="replace")[-400:] if lm_log.exists() else ""
        print(f"  start FAILED ({start_s}s): {err_tail}", flush=True)
        print(f"  lm.log: {lml}", flush=True)
        results["configs"][name] = {"flags": extra_flags, "error": err_tail, "lm_log": lml}
        return

    idle_vram = gpu_vram_mb()
    print(f"  started in {start_s}s | idle_vram={idle_vram} MB (delta={idle_vram - base_vram} MB)", flush=True)

    entry = {
        "flags": extra_flags,
        "start_s": start_s,
        "idle_vram_mb": idle_vram,
        "delta_vram_mb": idle_vram - base_vram,
        "runs": {},
    }

    cases = [
        ("pop_en", "upbeat synth-pop track, bright arpeggios, crisp drums, female vocals, 118 bpm", "[Verse]\nCity lights are waking up tonight\nNeon reflections glowing bright\n[Chorus]\nDancing through the midnight rain\nFeeling the rhythm once again"),
    ]
    if run_qual:
        cases.extend([
            ("zh_ballad", "Mandarin acoustic folk ballad, warm guitar fingerpicking, gentle cello, expressive male vocal, 78 bpm", "[主歌]\n微风吹过老街的屋檐\n夕阳把影子拉得很远\n[副歌]\n写一首歌给未完的夏天\n把思念藏在琴弦里面"),
            ("lofi_inst", "relaxing lo-fi hip hop instrumental, dusty vinyl crackle, warm Rhodes electric piano, mellow bass, no vocals, 82 bpm", ""),
        ])

    for cname, desc, lyrics in cases:
        out_f = WORK / f"{name}_{cname}.flac"
        lyr_f = WORK / f"{cname}.txt"
        cmd = f"{acemusic_bin} run '{desc}' -o '{out_f}'"
        if lyrics:
            lyr_f.write_text(lyrics, encoding="utf-8")
            cmd += f" --lyrics-file '{lyr_f}'"
        mon = VRAMMonitor()
        mon.start()
        t0 = time.perf_counter()
        rr = run_cmd(cmd, timeout=360, env=env)
        elapsed = round(time.perf_counter() - t0, 2)
        peak_vram = mon.stop()
        if rr.returncode == 0 and out_f.exists():
            dur = audio_duration_s(out_f)
            rtfx = round(dur / elapsed, 2) if dur and elapsed > 0 else None
            sz_mb = round(out_f.stat().st_size / 1e6, 2)
            entry["runs"][cname] = {
                "elapsed_s": elapsed,
                "audio_dur_s": dur,
                "rtfx": rtfx,
                "peak_vram_mb": peak_vram,
                "delta_peak_mb": peak_vram - base_vram,
                "file_mb": sz_mb,
            }
            print(f"  [{cname}] {elapsed}s -> audio={dur}s ({rtfx}x) | peak_vram={peak_vram} MB (delta={peak_vram-base_vram} MB)", flush=True)
        else:
            entry["runs"][cname] = {"elapsed_s": elapsed, "peak_vram_mb": peak_vram, "error": (rr.stderr + rr.stdout)[-350:]}
            print(f"  [{cname}] ERR: {(rr.stderr + rr.stdout)[-250:]}", flush=True)

    run_cmd(f"{acemusic_bin} service stop", env=env)
    time.sleep(2)
    results["configs"][name] = entry


# Test transformers backend and vllm/cpp backends with --staged and non-staged
# First probe vllm fp8 with explicit gpu-memory-utilization 0.35 (so DiT + decoder also fit alongside base_vram!)
bench_cfg("vllm_fp8_loop2", "--lm-backend vllm --precision fp8 --loop-depth 2 --gpu-memory-utilization 0.30 --draft-text 0 --draft-music 0", run_qual=True)
bench_cfg("vllm_fp8_loop1", "--lm-backend vllm --precision fp8 --loop-depth 1 --gpu-memory-utilization 0.30 --draft-text 0 --draft-music 0", run_qual=False)
bench_cfg("vllm_fp8_loop3", "--lm-backend vllm --precision fp8 --loop-depth 3 --gpu-memory-utilization 0.30 --draft-text 0 --draft-music 0", run_qual=False)
bench_cfg("vllm_int4_staged", "--lm-backend vllm --precision int4 --loop-depth 2 --staged --gpu-memory-utilization 0.30 --draft-text 0 --draft-music 0", run_qual=False)
bench_cfg("tf_bf16_staged", "--lm-backend transformers --loop-depth 2 --staged --draft-text 0 --draft-music 0", run_qual=False)
bench_cfg("cpp_int4_loop2", "--lm-backend cpp --backend pytorch --bits 4 --loop-depth 2 --draft-text 0 --draft-music 0", run_qual=False)

OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n=== DONE! Saved to", OUT_JSON, "===", flush=True)
