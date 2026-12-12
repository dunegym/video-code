import subprocess
print("=== HELP ===")
print(subprocess.run("/root/.local/bin/acemusic service start --help", shell=True, text=True, capture_output=True).stdout)
print("=== NVIDIA-SMI ===")
print(subprocess.run("nvidia-smi", shell=True, text=True, capture_output=True).stdout)
print("=== LOG TAIL ===")
print(open("/root/.config/acemusic/service.log").read()[-3000:])
