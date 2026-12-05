"""MiniMax TTS client via logged-in mmx CLI. No secrets or key paths in code or logs.
支持字幕文本（阿拉伯数字）与语音合成文本（中文读音校准）分离：
- Qwen 统一读作“千问”
- 模型型号与格式中的数字统一为中文读音（如 A3B -> A三B，Qwen4 -> 千问四，V2 -> V二，BF16 -> B F 十六）
- 易误读数字（如 114GB、1,844 条、4,600 多、2048×2048）在合成前转为中文读音校准，字幕仍保留阿拉伯数字。
"""
import json
import pathlib
import re
import shutil
import subprocess
import time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

# 按顺序替换：将模型名、版本号、易误读数字转为标准中文朗读文本（仅用于 TTS，不影响字幕）
TTS_REPLACEMENTS = [
    ("Qwen4-35B-A3B", "千问四 三十五B A三B"),
    ("Qwen3.8 27B", "千问三点八 二十七B"),
    ("Qwen3.8", "千问三点八"),
    ("Qwen4", "千问四"),
    ("Qwen", "千问"),
    ("A3B", "A三B"),
    ("Inkling 2 Mini", "Ink ling 二 Mini"),
    ("FrontierSWE v2", "Frontier S W E v二"),
    ("Kimi K3.1 Pro", "Kimi K三点一 Pro"),
    ("ImageSR 2.0", "Image S R 二点零"),
    ("FLUX.1", "Flux 点一"),
    ("Granite Docling V2 2B", "Granite Doc ling V二 二B"),
    ("SigLIP2", "Sig LIP 二"),
    ("Granite 4.0", "Granite 四点零"),
    ("Apache 2.0", "Apache 二点零"),
    ("NL2Repo", "N L 二 Repo"),
    ("MXFP4", "M X F P 四"),
    ("MXFP8", "M X F P 八"),
    ("BF16", "B F 十六"),
    ("INT8", "int 八"),
    ("W4A8", "W 四 A 八"),
    ("FP8", "F P 八"),
    ("H100", "H 一百"),
    ("H200", "H 两百"),
    ("2048×2048", "二零四八 乘 二零四八"),
    ("1024 个", "一千零二十四个"),
    ("1024", "一零二四"),
    ("2 倍和 4 倍", "两倍和四倍"),
    ("4,600 多", "四千六百多"),
    ("1,844 条", "一千八百四十四条"),
    ("114GB", "一百一十四 GB"),
    ("626GB", "六百二十六 GB"),
    ("1.17TB", "一点一七 TB"),
    ("2.22TB", "二点二二 TB"),
    ("6.7GB", "六点七 GB"),
    ("8.13GB", "八点一三 GB"),
    ("7.39GiB", "七点三九 GiB"),
    ("9.35GiB", "九点三五 GiB"),
    ("5.38GB", "五点三八 GB"),
    ("1.75 亿", "一亿七千五百万"),
    ("100 万", "一百万"),
    ("2 万多页", "两万多页"),
    ("1 万 token", "一万 token"),
    ("2D", "二D"),
    ("1M", "一M"),
]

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
    "Ergo/Ergo", "SVG/S V G", "DeepEncoder/Deep Encoder", "DeepSeek-OCR/Deep Seek O C R",
    "Kandinsky/Kandinsky", "ConvRot/Conv Rot", "VAE/V A E", "DiT/D i T", "ComfyUI/Comfy U I",
    "Granite/Granite", "Docling/Doc ling", "DocLang/Doc Lang",
    "MTP/M T P", "vLLM/v L L M", "MLX/M L X", "llama.cpp/llama C P P",
    "Ternary Bonsai/Ternary Bonsai", "DeltaNet/Delta Net",
    "n-gram/n gram", "DeepSWE/Deep S W E", "OTSL/O T S L", "NED/N E D", "CAD/C A D", "JSON/J S O N",
]


def to_tts_text(text: str) -> str:
    s = text
    for src, dst in TTS_REPLACEMENTS:
        s = s.replace(src, dst)
    # 清理多余空格
    s = re.sub(r" {2,}", " ", s).strip()
    return s


def tones_for(text: str):
    return [t for t in TONES_ALL if t.split("/")[0] in text]


def _mmx_bin():
    return shutil.which("mmx.cmd") or shutil.which("mmx") or "mmx"


def synthesize_sentence(text: str, out_flac: pathlib.Path, voice: str = VOICE, speed: float = SPEED):
    out_flac = pathlib.Path(out_flac)
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    tts_text = to_tts_text(text)
    tones = tones_for(tts_text)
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
    for attempt in range(5):
        proc = subprocess.run(
            cmd,
            input=tts_text.encode("utf-8"),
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
            time.sleep(1.5)
            return info, tones
        last_err = proc.stderr.decode("utf-8", errors="replace") + "\n" + proc.stdout.decode("utf-8", errors="replace")
        time.sleep(12 * (attempt + 1))
    raise RuntimeError(f"mmx speech synthesize failed after 3 attempts:\n{last_err[:1200]}")
