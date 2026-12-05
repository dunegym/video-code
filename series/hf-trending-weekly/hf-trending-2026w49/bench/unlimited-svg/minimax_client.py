"""MiniMax TTS client via logged-in mmx CLI."""
import json, pathlib, shutil, subprocess, time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

TONES_ALL = [
    "重新/(chong2)(xin1)", "执行/(zhi2)(xing2)", "还是/(hai2)(shi4)", "还有/(hai2)(you3)",
    "还能/(hai2)(neng2)", "还在/(hai2)(zai4)", "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)",
    "只有/(zhi3)(you3)", "量化/(liang4)(hua4)", "占比/(zhan4)(bi3)", "单卡/(dan1)(ka3)",
    "超分/(chao1)(fen1)", "重绘/(chong2)(hui4)",
    "GB/G B", "GiB/G i B", "MB/M B", "MiB/M i B", "KB/K B", "TB/T B",
    "Unlimited-SVG/Unlimited S V G", "SVG/S V G", "XML/X M L", "BF16/B F sixteen",
    "DeepSeek-OCR/Deep Seek O C R", "vLLM/v L L M", "Xeon/至强", "CUDA/Cuda",
    "ElementTree/Element Tree", "trust_remote_code/trust remote code",
    "base_size/base size", "image_size/image size", "huggingface_hub/huggingface hub",
    "Kandinsky/Kandinsky", "ImageSR/Image S R", "Ada Lovelace/Ada Lovelace",
]

def tones_for(text: str):
    return [t for t in TONES_ALL if t.split("/")[0] in text]

def _mmx_bin():
    return shutil.which("mmx.cmd") or shutil.which("mmx") or "mmx"

def synthesize_sentence(text: str, out_flac: pathlib.Path, voice: str = VOICE, speed: float = SPEED):
    out_flac = pathlib.Path(out_flac)
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    tones = tones_for(text)
    cmd = [
        _mmx_bin(), "speech", "synthesize",
        "--model", MODEL, "--voice", voice, "--speed", str(speed),
        "--emotion", "calm", "--format", "flac", "--sample-rate", "32000",
        "--channels", "1", "--language", "Chinese", "--text-file", "-",
        "--out", str(out_flac), "--output", "json", "--no-color",
    ]
    for rule in tones:
        cmd.extend(["--pronunciation", rule])
    last_err = None
    for attempt in range(3):
        proc = subprocess.run(cmd, input=text.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        if proc.returncode == 0 and out_flac.exists() and out_flac.stat().st_size > 100:
            info = {}
            for line in proc.stdout.decode("utf-8", errors="replace").splitlines():
                line = line.strip()
                if line.startswith("{"):
                    try:
                        info.update(json.loads(line))
                    except Exception:
                        pass
            return info, tones
        last_err = proc.stderr.decode("utf-8", errors="replace") + "\n" + proc.stdout.decode("utf-8", errors="replace")
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"mmx speech synthesize failed:\n{last_err[:1200]}")
