"""MiniMax TTS client via logged-in mmx CLI. No secrets or key paths in code or logs."""
import json
import pathlib
import shutil
import subprocess
import time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

TONES_ALL = [
    "重新/(chong2)(xin1)", "执行/(zhi2)(xing2)", "重放/(chong2)(fang4)", "重跑/(chong2)(pao3)",
    "还是/(hai2)(shi4)", "还有/(hai2)(you3)", "还没/(hai2)(mei2)", "还能/(hai2)(neng2)",
    "还在/(hai2)(zai4)", "还带/(hai2)(dai4)", "还比较/(hai2)(bi3)(jiao4)", "还不能/(hai2)(bu4)(neng2)",
    "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)", "只有/(zhi3)(you3)", "只取/(zhi3)(qu3)",
    "只把/(zhi3)(ba3)", "只激活/(zhi3)(ji1)(huo2)", "只放出/(zhi3)(fang4)(chu1)",
    "量化/(liang4)(hua4)", "占比/(zhan4)(bi3)", "占了/(zhan4)(le5)", "落到/(luo4)(dao4)",
    "差不/(cha4)(bu4)", "差距/(cha1)(ju4)", "得先/(dei3)(xian1)", "调度/(diao4)(du4)",
    "调整/(tiao2)(zheng3)", "分片/(fen1)(pian4)", "单卡/(dan1)(ka3)", "多卡/(duo1)(ka3)",
    "一笔带过/(yi4)(bi3)(dai4)(guo4)", "长程/(chang2)(cheng2)", "超分/(chao1)(fen1)",
    "数倍/(shu4)(bei4)", "传/(chuan2)", "重绘/(chong2)(hui4)", "行/(hang2)",
    "GB/G B", "GiB/G i B", "MB/M B", "MiB/M i B", "KB/K B", "TB/T B",
    "Qwen4/Qwen four", "Qwen3.8/Qwen three point eight", "A3B/A three B",
    "Ergo/Ergo", "MXFP4/M X F P four", "MXFP8/M X F P eight", "BF16/B F sixteen",
    "INT8/int eight", "W4A8/W four A eight", "FP8/F P eight", "Q4_K_M/Q four K M",
    "SVG/S V G", "DeepEncoder/Deep Encoder", "DeepSeek-OCR/Deep Seek O C R",
    "Kandinsky/Kandinsky", "ImageSR/Image S R", "ConvRot/Conv Rot",
    "FLUX/Flux", "VAE/V A E", "DiT/D i T", "ComfyUI/Comfy U I",
    "Granite/Granite", "Docling/Doc ling", "DocLang/Doc Lang", "SigLIP2/Sig LIP two",
    "MTP/M T P", "vLLM/v L L M", "MLX/M L X", "llama.cpp/llama C P P",
    "Inkling/Ink ling", "Ternary Bonsai/Ternary Bonsai", "DeltaNet/Delta Net",
    "n-gram/n gram", "RTX/R T X", "5060/五零六零", "Ti/T I", "H100/H one hundred",
    "H200/H two hundred", "OTSL/O T S L", "NED/N E D", "CAD/C A D", "JSON/J S O N",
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
        "--model", MODEL,
        "--voice", voice,
        "--speed", str(speed),
        "--emotion", "calm",
        "--format", "flac",
        "--sample-rate", "32000",
        "--channels", "1",
        "--language", "Chinese",
        "--text-file", "-",
        "--out", str(out_flac),
        "--output", "json",
        "--no-color",
    ]
    for rule in tones:
        cmd.extend(["--pronunciation", rule])

    last_err = None
    for attempt in range(3):
        proc = subprocess.run(
            cmd,
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=180,
        )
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
    raise RuntimeError(f"mmx speech synthesize failed after 3 attempts:\n{last_err[:1200]}")
