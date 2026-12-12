"""MiniMax TTS client for ACE-Music-V1-Flash benchmark video."""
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
    ("ACE-Music-V1-Flash", "ACE Music V一 Flash"),
    ("ACE Music V1 Flash", "ACE Music V一 Flash"),
    ("Qwen3.5-2B", "千问三点五 二B"),
    ("Ubuntu 24.04.5", "Ubuntu 二十四点零四点五"),
    ("Ubuntu 24.04", "Ubuntu 二十四点零四"),
    ("CUDA 13.0", "CUDA 十三点零"),
    ("NVIDIA L4", "NVIDIA L四"),
    ("L4", "L四"),
    ("RTX 4060 Ti", "R T X 四零六零 T I"),
    ("RTX 5060 Ti", "R T X 五零六零 T I"),
    ("RTX 4060", "R T X 四零六零"),
    ("RTX 5090", "R T X 五零九零"),
    ("5060", "五零六零"),
    ("4060", "四零六零"),
    ("5090", "五零九零"),
    ("Ti", "T I"),
    ("Xeon", "至强"),
    ("acemusic 0.1.0", "acemusic 零点一点零"),
    ("acemusic", "ACE Music"),
    ("48 kHz", "四十八 K 赫兹"),
    ("30.72", "三十点七二"),
    ("2B", "二B"),
    ("BF16", "B F 十六"),
    ("FP8", "F P 八"),
    ("INT8", "int八"),
    ("INT4", "int四"),
    ("vLLM", "v L L M"),
    ("DiT", "D i T"),
    ("DSpark", "D Spark"),
    ("RTFx", "R T F x"),
    ("Lo-fi", "Lo fi"),
    ("OOM", "O O M"),
    ("LTS", "L T S"),
    ("TDP", "T D P"),
    ("LM", "L M"),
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
    "长程/(chang2)(cheng2)", "落到/(luo4)(dao4)",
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
