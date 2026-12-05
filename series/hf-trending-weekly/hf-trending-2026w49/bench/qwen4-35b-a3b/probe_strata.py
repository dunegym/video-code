import json, os, shutil, subprocess, time, urllib.request
from pathlib import Path

WORK = Path("/content/strata_bench")
WORK.mkdir(parents=True, exist_ok=True)
strata = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")

def sh(cmd, check=False, timeout=None):
    p = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout)
    if check and p.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({p.returncode}): {cmd}\nSTDOUT:\n{p.stdout[-1500:]}\nSTDERR:\n{p.stderr[-1500:]}")
    return p

def get_vram_mib():
    try:
        return int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits").stdout.strip().splitlines()[0])
    except Exception:
        return -1

# Inspect strata commands to configure & run Qwen4-35B-A3B non-interactively
for sub in ["presets --help", "models --help", "install --help", "engine --help", "profile --help"]:
    print(f"=== strata {sub} ===", flush=True)
    print(sh(f"{strata} {sub}").stdout[:1000], flush=True)

# Check available engine/components and models
print("=== strata doctor ===", flush=True)
print(sh(f"{strata} doctor").stdout[:1000], flush=True)
print("=== strata components ===", flush=True)
print(sh(f"{strata} components --help").stdout[:600], flush=True)
print(sh(f"{strata} components").stdout[:1000], flush=True)
print("=== strata presets ===", flush=True)
print(sh(f"{strata} presets").stdout[:1000], flush=True)
