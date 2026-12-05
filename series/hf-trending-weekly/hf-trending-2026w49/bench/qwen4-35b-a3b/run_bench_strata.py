import json, os, shutil, subprocess, time, urllib.request
from pathlib import Path

WORK = Path("/content/strata_bench")
WORK.mkdir(parents=True, exist_ok=True)
OUT_JSON = WORK / "strata_results.json"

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

res = {"version": "", "serve_help": "", "bench_help": "", "runs": []}

print("Installing Strata...", flush=True)
sh("curl -fsSL --connect-timeout 15 --max-time 120 https://github.com/Niko1221/Strata/releases/latest/download/install.sh -o /tmp/strata_install.sh && sh /tmp/strata_install.sh", check=True)
strata = shutil.which("strata") or os.path.expanduser("~/.local/bin/strata")
res["version"] = sh(f"{strata} --version").stdout.strip()
res["serve_help"] = sh(f"{strata} serve --help").stdout
res["bench_help"] = sh(f"{strata} bench run --help").stdout
res["models_help"] = sh(f"{strata} models --help").stdout
print("VERSION:", res["version"], flush=True)
print("SERVE HELP:\n", res["serve_help"][:1200], flush=True)
print("BENCH HELP:\n", res["bench_help"][:1200], flush=True)
OUT_JSON.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
