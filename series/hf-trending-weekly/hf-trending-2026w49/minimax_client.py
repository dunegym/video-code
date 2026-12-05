"""MiniMax TTS client via logged-in mmx CLI with Chinese pronunciation calibration (subtitles keep Arabic digits)."""
import json, pathlib, re, shutil, subprocess, time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

# Ordered replacements applied ONLY to TTS input text; burned-in subtitles keep original Arabic digits & repo names.
TTS_REPLACEMENTS = [
    ("Qwen4-35B-A3B", "千问四 三十五B A三B"),
    ("Qwen3.8-27B", "千问三点八 二十七B"),
    ("Qwen3.8 27B", "千问三点八 二十七B"),
    ("Qwen3.8", "千问三点八"),
    ("Qwen4", "千问四"),
    ("Qwen", "千问"),
    ("35B-A3B", "三十五B A三B"),
    ("1.1T-A55B", "一点一T A五十五B"),
    ("A3B", "A三B"),
    ("A55B", "A五十五B"),
    ("UD-IQ1_S", "U D I Q 一 S"),
    ("UD-IQ2_XXS", "U D I Q 二 X X S"),
    ("UD-IQ3_XXS", "U D I Q 三 X X S"),
    ("IQ1_S", "I Q 一 S"),
    ("IQ2_XXS", "I Q 二 X X S"),
    ("IQ3_XXS", "I Q 三 X X S"),
    ("Granite Docling V2 2B", "Granite Doc ling V二 二B"),
    ("Granite Docling V2", "Granite Doc ling V二"),
    ("Granite 4.0", "Granite 四点零"),
    ("Kandinsky ImageSR 2.0", "Kandinsky Image S R 二点零"),
    ("ImageSR 2.0", "Image S R 二点零"),
    ("Unlimited-SVG", "Unlimited S V G"),
    ("Inkling 2 Mini", "Ink ling 二 Mini"),
    ("Inkling2 Mini", "Ink ling 二 Mini"),
    ("Ternary Bonsai 2.5", "Ternary Bonsai 二点五"),
    ("Kimi K3.1 Pro", "Kimi K 三点一 Pro"),
    ("GLM 5.3", "G L M 五点三"),
    ("DeepSeek-OCR", "Deep Seek O C R"),
    ("SigLIP2", "Sig LIP 二"),
    ("FLUX.1", "Flux 一"),
    ("FrontierSWE v2", "Frontier S W E V二"),
    ("DeepSWE v1.1", "Deep S W E V一点一"),
    ("Terminal-Bench 4.0", "Terminal Bench 四点零"),
    ("ParseBench 2", "Parse Bench 二"),
    ("MXFP4", "M X F P 四"),
    ("MXFP8", "M X F P 八"),
    ("W4A8", "W四A八"),
    ("INT8", "int八"),
    ("BF16", "B F 十六"),
    ("FP16", "F P 十六"),
    ("FP8", "F P 八"),
    ("Q8_0", "Q八零"),
    ("q8_0", "Q八零"),
    ("Q4_0", "Q四零"),
    ("q4_0", "Q四零"),
    ("f16", "F十六"),
    ("q8", "Q八"),
    ("q4", "Q四"),
    ("H100", "H一百"),
    ("H200", "H两百"),
    ("NVIDIA L4", "NVIDIA L四"),
    ("L4", "L四"),
    ("sm_89", "S M 八九"),
    ("128K", "一百二十八K"),
    ("32K", "三十二K"),
    ("64K", "六十四K"),
    ("16K", "十六K"),
    ("4K", "四K"),
    ("2K", "二K"),
    ("1M", "一M"),
    ("2D", "二D"),
    ("55B", "五十五B"),
    ("35B", "三十五B"),
    ("27B", "二十七B"),
    ("20B", "二十B"),
    ("3.3B", "三点三B"),
    ("2.2B", "二点二B"),
    ("0.5B", "零点五B"),
    ("3B", "三B"),
    ("2B", "二B"),
    ("kandinsky-image-sr 1.1.1", "kandinsky image S R 一点一点一"),
    ("Transformers 4.46.3", "Transformers 四点四六点三"),
    ("Transformers 5.23", "Transformers 五点二三"),
    ("Transformers 5.x", "Transformers 五点X"),
    ("huggingface_hub 0.36.0", "huggingface hub 零点三六点零"),
    ("Ubuntu 24.04", "Ubuntu 二四点零四"),
    ("CUDA 13.0", "Cuda 十三点零"),
    ("llama.cpp", "llama C P P"),
    ("torch.compile", "torch compile"),
    ("nvidia-smi", "nvidia S M I"),
    ("vLLM", "v L L M"),
    ("MLX", "M L X"),
    ("MTP", "M T P"),
    ("GGUF", "G G U F"),
    ("SVG", "S V G"),
    ("XML", "X M L"),
    ("JSON", "J S O N"),
    ("CAD", "C A D"),
    ("OCR", "O C R"),
    ("VAE", "V A E"),
    ("DiT", "D i T"),
    ("LRU", "L R U"),
    ("KV", "K V"),
    ("n-gram", "n gram"),
    ("ConvRot", "Conv Rot"),
    ("ComfyUI", "Comfy U I"),
    ("DocLang", "Doc Lang"),
    ("Docling", "Doc ling"),
    ("DeltaNet", "Delta Net"),
    ("DeepEncoder", "Deep Encoder"),
    ("Xeon", "至强"),
    ("spec-draft-n-max", "spec draft n max"),
    ("skip_special_tokens", "skip special tokens"),
    ("trust_remote_code", "trust remote code"),
    ("base_size", "base size"),
    ("image_size", "image size"),
    ("docling-core", "docling core"),
    ("ElementTree", "Element Tree"),
    ("O(1)", "O 一"),
]

TONES_ALL = [
    "重新/(chong2)(xin1)", "执行/(zhi2)(xing2)", "重放/(chong2)(fang4)", "重跑/(chong2)(pao3)",
    "还是/(hai2)(shi4)", "还有/(hai2)(you3)", "还没/(hai2)(mei2)", "还能/(hai2)(neng2)",
    "还在/(hai2)(zai4)", "还带/(hai2)(dai4)", "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)",
    "只有/(zhi3)(you3)", "只激活/(zhi3)(ji1)(huo2)", "量化/(liang4)(hua4)", "占比/(zhan4)(bi3)",
    "占了/(zhan4)(le5)", "落到/(luo4)(dao4)", "差距/(cha1)(ju4)", "得先/(dei3)(xian1)",
    "分片/(fen1)(pian4)", "单卡/(dan1)(ka3)", "多卡/(duo1)(ka3)", "一笔带过/(yi4)(bi3)(dai4)(guo4)",
    "长程/(chang2)(cheng2)", "超分/(chao1)(fen1)", "重绘/(chong2)(hui4)", "压轴/(ya1)(zhou4)",
    "栅格/(shan1)(ge2)",
    "GB/G B", "GiB/G i B", "MB/M B", "MiB/M i B", "KB/K B", "TB/T B",
]


def to_tts_text(text: str) -> str:
    out = text
    for src, dst in TTS_REPLACEMENTS:
        out = out.replace(src, dst)
    return out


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
        "--model", MODEL, "--voice", voice, "--speed", str(speed),
        "--emotion", "calm", "--format", "flac", "--sample-rate", "32000",
        "--channels", "1", "--language", "Chinese", "--text-file", "-",
        "--out", str(out_flac), "--output", "json", "--no-color",
    ]
    for rule in tones:
        cmd.extend(["--pronunciation", rule])

    last_err = None
    for attempt in range(3):
        proc = subprocess.run(cmd, input=tts_text.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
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
