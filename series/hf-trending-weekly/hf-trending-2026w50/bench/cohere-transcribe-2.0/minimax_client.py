"""MiniMax TTS client for Cohere Transcribe 2 benchmark video."""
import json
import pathlib
import shutil
import subprocess
import time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

TTS_REPLACEMENTS = [
    ("2026 年", "二零二六年"),
    ("2026年", "二零二六年"),
    ("2026", "二零二六"),
    ("Cohere Transcribe 2.0 Nano", "Cohere Transcribe 二点零 Nano"),
    ("Cohere Transcribe 2.0", "Cohere Transcribe 二点零"),
    ("Cohere Transcribe 2 Nano", "Cohere Transcribe 二 Nano"),
    ("Cohere Transcribe 2", "Cohere Transcribe 二"),
    ("cohere-transcribe-2.0-nano", "cohere transcribe 二点零 nano"),
    ("cohere-transcribe-2.0", "cohere transcribe 二点零"),
    ("Transformers 5.27.1", "Transformers 五点二十七点一"),
    ("PyTorch 2.14.1", "PyTorch 二点十四点一"),
    ("Ubuntu 24.04.5", "Ubuntu 二十四点零四点五"),
    ("Ubuntu 24.04", "Ubuntu 二十四点零四"),
    ("CUDA 13.0", "CUDA 十三点零"),
    ("NVIDIA L4", "NVIDIA L四"),
    ("L4", "L四"),
    ("RTX 30、40、50", "R T X 三零、四零、五零"),
    ("RTX 4060", "R T X 四零六零"),
    ("RTX 4070", "R T X 四零七零"),
    ("RTX 5060", "R T X 五零六零"),
    ("RTX 5090", "R T X 五零九零"),
    ("5060", "五零六零"),
    ("4060", "四零六零"),
    ("4070", "四零七零"),
    ("5090", "五零九零"),
    ("Ti", "T I"),
    ("H100", "H一百"),
    ("Xeon", "至强"),
    ("455.9M", "四百五十五点九M"),
    ("450M", "四百五十M"),
    ("2147.1M", "两千一百四十七点一M"),
    ("2B", "二B"),
    ("16 kHz", "十六 K 赫兹"),
    ("10 ms", "十毫秒"),
    ("80 ms", "八十毫秒"),
    ("BF16", "B F 十六"),
    ("FP16", "F P 十六"),
    ("FP32", "F P 三十二"),
    ("RTFx", "R T F x"),
    ("WER", "W E R"),
    ("CTC", "C T C"),
    ("ASR", "A S R"),
    ("VRAM", "V RAM"),
    ("LTS", "L T S"),
    ("CPU", "C P U"),
    ("GPU", "G P U"),
    ("TDP", "T D P"),
    ("vLLM", "v L L M"),
    ("FastConformer", "Fast Conformer"),
    ("HushBench", "Hush Bench"),
    ("FA-Bench", "F A Bench"),
    ("nvidia-smi", "nvidia S M I"),
    ("verbatim", "verbatim"),
    ("clean", "clean"),
]

TONES_ALL = [
    "值得/(zhi2)(de2)", "装得下/(zhuang1)(de5)(xia4)", "经得起/(jing1)(de5)(qi3)",
    "得先/(dei3)(xian1)", "都得/(dou1)(dei3)",
    "重新/(chong2)(xin1)", "重跑/(chong2)(pao3)",
    "调优/(tiao2)(you1)", "调试/(tiao2)(shi4)", "调整/(tiao2)(zheng3)",
    "调度/(diao4)(du4)", "调用/(diao4)(yong4)",
    "省掉/(sheng3)(diao4)", "省去/(sheng3)(qu4)",
    "还是/(hai2)(shi4)", "还有/(hai2)(you3)", "还没/(hai2)(mei2)", "还能/(hai2)(neng2)",
    "还在/(hai2)(zai4)", "还带/(hai2)(dai4)", "还支持/(hai2)(zhi1)(chi2)",
    "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)", "只有/(zhi3)(you3)",
    "只占/(zhi3)(zhan4)", "只靠/(zhi3)(kao4)", "只跑/(zhi3)(pao3)",
    "差距/(cha1)(ju4)", "差异/(cha1)(yi4)", "差不多/(cha4)(bu4)(duo1)",
    "单卡/(dan1)(ka3)", "多卡/(duo1)(ka3)", "卡片/(ka3)(pian4)",
    "执行/(zhi2)(xing2)", "命令行/(ming4)(ling4)(hang2)",
    "数量/(shu4)(liang4)", "数据/(shu4)(ju4)", "加载/(jia1)(zai4)",
    "压测/(ya1)(ce4)", "占比/(zhan4)(bi3)", "占了/(zhan4)(le5)",
    "量化/(liang4)(hua4)", "分片/(fen1)(pian4)", "切分/(qie1)(fen1)",
    "长程/(chang2)(cheng2)", "准确率/(zhun3)(que4)(lv4)", "落到/(luo4)(dao4)",
    "显存占用/(xian3)(cun2)(zhan4)(yong4)", "CUDA/(ku1)(da5)",
    "GB/G B", "MB/M B", "KB/K B", "TB/T B",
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
