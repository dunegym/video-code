import subprocess, platform, json

def sh(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True).stdout.strip()

info = {
    "gpu": sh("nvidia-smi --query-gpu=name,memory.total,driver_version,power.limit,compute_cap --format=csv,noheader"),
    "os": sh("cat /etc/os-release | grep PRETTY_NAME"),
    "kernel": platform.release(),
    "cpu": sh("lscpu | grep 'Model name' | head -1"),
    "nproc": sh("nproc"),
    "ram": sh("free -h | grep Mem"),
    "disk": sh("df -h / | tail -1"),
    "nvcc": sh("nvcc --version | tail -1"),
    "python": platform.python_version(),
    "torch": sh("python3 -c 'import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())'"),
}
print(json.dumps(info, indent=2, ensure_ascii=False))
