import json, os, re, shutil, subprocess, time, urllib.request
from pathlib import Path

WORK = Path("/content/strata_bench")
WORK.mkdir(parents=True, exist_ok=True)
OUT_JSON = WORK / "strata_qwen4_results.json"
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

res = {"version": sh(f"{strata} --version").stdout.strip(), "install_help": "", "install_out": "", "models_list": "", "serve_tests": [], "bench_smoke": ""}

h = sh(f"{strata} install -- --help")
res["install_help"] = (h.stdout + "\n" + h.stderr)[:2500]
print("=== INSTALL HELP ===\n", res["install_help"][:1500], flush=True)

# Try to detect family/model flags from help output
# Look for qwen4 family name in help
fam = "qwen4-35b-a3b"
if "qwen4" in res["install_help"].lower():
    for m in re.findall(r"qwen4[a-z0-9_-]*", res["install_help"], re.I):
        fam = m
        break
print("Trying strata install with --yes...", flush=True)
# Try standard Strata install invocation
candidates = [
    f"{strata} install -- --family qwen4-35b-a3b --model Compact --yes",
    f"{strata} install -- --family qwen4 --model Compact --yes",
    f"{strata} install -- --model Compact --yes",
]
installed = False
for cmd in candidates:
    print("TRY:", cmd, flush=True)
    p = sh(cmd, timeout=900)
    print("  rc=", p.returncode, "out=", p.stdout[-400:], "err=", p.stderr[-400:], flush=True)
    if p.returncode == 0:
        res["install_cmd"] = cmd
        res["install_out"] = p.stdout[-1500:]
        installed = True
        break

ml = sh(f"{strata} models list --json")
if ml.returncode != 0:
    ml = sh(f"{strata} models list")
res["models_list"] = ml.stdout
print("=== MODELS LIST ===\n", res["models_list"][:1000], flush=True)

OUT_JSON.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print("DONE STEP 1!", flush=True)
