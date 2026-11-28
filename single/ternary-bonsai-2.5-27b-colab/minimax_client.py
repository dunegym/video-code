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
    "量化/(liang4)(hua4)", "占比/(zhan4)(bi3)", "占了/(zhan4)(le5)", "占三成/(zhan4)(san1)(cheng2)",
    "打平/(da3)(ping2)", "落到/(luo4)(dao4)", "差不/(cha4)(bu4)", "差距/(cha1)(ju4)",
    "得先/(dei3)(xian1)", "调度/(diao4)(du4)", "调整/(tiao2)(zheng3)", "分片/(fen1)(pian4)",
    "几分/(ji3)(fen1)", "九分之一/(jiu3)(fen1)(zhi1)(yi1)", "五百倍/(wu3)(bai3)(bei4)",
    "单核/(dan1)(he2)", "十六核/(shi2)(liu4)(he2)", "多槽/(duo1)(cao2)", "吃力/(chi1)(li4)",
    "行检测/(hang2)(jian3)(ce4)", "跨行/(kua4)(hang2)", "一行/(yi4)(hang2)",
    "一笔带过/(yi4)(bi3)(dai4)(guo4)", "长程/(chang2)(cheng2)", "强混响/(qiang2)(hun4)(xiang3)",
    "栅格/(shan1)(ge2)", "码本/(ma3)(ben3)",
    "Inkling/Ink ling", "SulphurAI/Sulphur A I", "Sulphur/Sulphur",
    "Prism ML/Prism M L", "Ternary Bonsai/Ternary Bonsai", "Hadamard/Hadamard",
    "Inworld/In world", "Mamba/Mamba", "MossFormer2/Moss Former two",
    "DeepFilterNet3/Deep Filter Net three", "VIBE/vibe",
    "LlamaIndex/Llama Index", "OCRia/O C R ia", "LiteParse/Lite Parse",
    "LayoutNet/Layout Net", "ParseBench/Parse Bench", "Tesseract/Tesseract",
    "Nemotron/Nemotron", "VisionCode/Vision Code", "Emu3.5/Emu three point five",
    "ComfyUI/Comfy U I", "W4A8/W four A eight", "PTQ1_0/P T Q one zero",
    "Q2_0/Q two zero", "MTP/M T P", "GRPO/G R P O", "Leech/Leech",
    "DeepSWE/Deep S W E", "GenEval/Gen Eval", "BizGenEval/Biz Gen Eval",
    "PQ2_0/P Q two zero", "CUDA/Cuda",
    "L4/L (si4)", "RTX/R T X", "4060/(si4)(ling2)(liu4)(ling2)", "4070/(si4)(ling2)(qi1)(ling2)",
    "Ti/T I", "LTS/L T S", "Xeon/(zhi4)(qiang2)", "llama.cpp/llama C P P",
    "GB/G B", "MB/M B", "GiB/G B", "MiB/M B", "KB/K B", "TB/T B",
    "Flash Attention/Flash Attention",
    "KV/K V", "GGUF/G G U F", "LRU/L R U", "VRAM/V RAM",
    "q8/Q eight", "q4/Q four", "f16/F sixteen", "cudart/cuda R T",
    "b12833/B one two eight three three", "slots/slots",
    "去重/(qu4)(chong2)", "重测/(chong2)(ce4)", "复测/(fu4)(ce4)",
    "压测/(ya1)(ce4)", "抽检/(chou1)(jian3)", "倒退/(dao4)(tui4)",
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
