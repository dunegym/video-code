"""MiniMax TTS client via logged-in mmx CLI with Chinese pronunciation calibration (subtitles keep Arabic digits)."""
import json
import pathlib
import shutil
import subprocess
import time

MODEL = "speech-2.8-hd"
VOICE = "male-qn-jingying"
SPEED = 1.1

# Ordered replacements applied ONLY to TTS input text; burned-in subtitles keep original Arabic digits & repo names.
TTS_REPLACEMENTS = [
    ("2026 年", "二零二六年"),
    ("2026年", "二零二六年"),
    ("2026", "二零二六"),
    ("Qwen4-35B-A3B", "千问四 三十五B A三B"),
    ("Qwen3-VL-8B-Instruct", "千问三 V L 八B Instruct"),
    ("Qwen3-VL-8B", "千问三 V L 八B"),
    ("Qwen3.5-2B", "千问三点五 二B"),
    ("Qwen3.5", "千问三点五"),
    ("Qwen4", "千问四"),
    ("Qwen", "千问"),
    ("Ideogram-4.6-dev", "Ideogram 四点六 dev"),
    ("Ideogram 4.6 Dev", "Ideogram 四点六 Dev"),
    ("Ideogram 4.6", "Ideogram 四点六"),
    ("Cohere Transcribe 2 Nano", "Cohere Transcribe 二 Nano"),
    ("Cohere Transcribe 2.0", "Cohere Transcribe 二点零"),
    ("Cohere Transcribe 2", "Cohere Transcribe 二"),
    ("cohere-transcribe-2.0", "cohere transcribe 二点零"),
    ("Nanbeige4.3-33B", "南北阁四点三 三十三B"),
    ("Nanbeige4.3-3B", "南北阁四点三 三B"),
    ("Nanbeige4.2-3B", "南北阁四点二 三B"),
    ("Nanbeige", "南北阁"),
    ("Vidu-S3", "Vidu S三"),
    ("Vidu S3", "Vidu S三"),
    ("ACE-Music-V1-Flash", "ACE Music V一 Flash"),
    ("ACE Music V1 Flash", "ACE Music V一 Flash"),
    ("ACE Music v1", "ACE Music V一"),
    ("Unlimited-SVG", "Unlimited S V G"),
    ("LTX-2.5", "L T X 二点五"),
    ("FLUX.2", "Flux 二"),
    ("T5Gemma", "T五 Gemma"),
    ("Mureka 9", "Mureka 九"),
    ("YuE2", "YuE 二"),
    ("Terminal-Bench 2.1", "Terminal Bench 二点一"),
    ("Terminal-Bench 4.1", "Terminal Bench 四点一"),
    ("SWE-bench Pro", "S W E bench Pro"),
    ("DeepSWE", "Deep S W E"),
    ("OfficeQA-Pro v2", "Office Q A Pro V二"),
    ("RefVIE-Bench", "Ref V I E Bench"),
    ("WildSongBench", "Wild Song Bench"),
    ("SwitchLingua", "Switch Lingua"),
    ("HushBench", "Hush Bench"),
    ("FA-Bench", "F A Bench"),
    ("133B-A24B", "一百三十三B A二十四B"),
    ("125B-A16B", "一百二十五B A十六B"),
    ("133B", "一百三十三B"),
    ("125B", "一百二十五B"),
    ("33B", "三十三B"),
    ("24B", "二十四B"),
    ("20B", "二十B"),
    ("19B", "十九B"),
    ("16B", "十六B"),
    ("15B", "十五B"),
    ("13B", "十三B"),
    ("12.8B", "十二点八B"),
    ("9.3B", "九点三B"),
    ("A24B", "A二十四B"),
    ("A16B", "A十六B"),
    ("A3B", "A三B"),
    ("4096×4096", "四零九六乘四零九六"),
    ("1080p", "一零八零P"),
    ("48 kHz", "四十八 K 赫兹"),
    ("16 kHz", "十六 K 赫兹"),
    ("10 ms", "十毫秒"),
    ("80 ms", "八十毫秒"),
    ("512K", "五百一十二K"),
    ("128K", "一百二十八K"),
    ("450M", "四百五十M"),
    ("9B", "九B"),
    ("8B", "八B"),
    ("6B", "六B"),
    ("4B", "四B"),
    ("3B", "三B"),
    ("2B", "二B"),
    ("RTX 5090", "R T X 五零九零"),
    ("M5 Max", "M五 Max"),
    ("H100", "H一百"),
    ("H200", "H两百"),
    ("W4A8", "W四A八"),
    ("INT8", "int八"),
    ("INT4", "int四"),
    ("BF16", "B F 十六"),
    ("FP16", "F P 十六"),
    ("FP8", "F P 八"),
    ("NF4", "N F 四"),
    ("MXFP8", "M X F P 八"),
    ("RTFx", "R T F x"),
    ("WER", "W E R"),
    ("CER", "C E R"),
    ("CTC", "C T C"),
    ("OPD", "O P D"),
    ("SFT", "S F T"),
    ("RL", "R L"),
    ("CFG", "C F G"),
    ("ASR", "A S R"),
    ("LoRA", "LoRA"),
    ("GGUF", "G G U F"),
    ("vLLM", "v L L M"),
    ("SGLang", "S G Lang"),
    ("llama.cpp", "llama C P P"),
    ("audio.cpp", "audio C P P"),
    ("ComfyUI", "Comfy U I"),
    ("ConvRot", "Conv Rot"),
    ("FastConformer", "Fast Conformer"),
    ("LightVAE", "Light V A E"),
    ("DSpark", "D Spark"),
    ("DiT", "D i T"),
    ("VAE", "V A E"),
    ("MoE", "M o E"),
    ("KV", "K V"),
    ("ABC", "A B C"),
    ("JSON", "J S O N"),
    ("XML", "X M L"),
    ("API", "A P I"),
    ("Elo", "Elo"),
]

TONES_ALL = [
    "值得/(zhi2)(de2)", "装得下/(zhuang1)(de5)(xia4)", "经得起/(jing1)(de5)(qi3)",
    "得先/(dei3)(xian1)", "都得/(dou1)(dei3)",
    "去重/(qu4)(chong2)", "重新/(chong2)(xin1)", "重跑/(chong2)(pao3)", "重绘/(chong2)(hui4)",
    "重度/(zhong4)(du4)", "重要/(zhong4)(yao4)",
    "调优/(tiao2)(you1)", "调试/(tiao2)(shi4)", "调整/(tiao2)(zheng3)",
    "调度/(diao4)(du4)", "调用/(diao4)(yong4)",
    "省掉/(sheng3)(diao4)", "省去/(sheng3)(qu4)",
    "还是/(hai2)(shi4)", "还有/(hai2)(you3)", "还没/(hai2)(mei2)", "还能/(hai2)(neng2)",
    "还在/(hai2)(zai4)", "还把/(hai2)(ba3)", "还带/(hai2)(dai4)", "还支持/(hai2)(zhi1)(chi2)",
    "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)", "只有/(zhi3)(you3)", "只激活/(zhi3)(ji1)(huo2)",
    "只占/(zhi3)(zhan4)", "只靠/(zhi3)(kao4)", "只看/(zhi3)(kan4)",
    "差距/(cha1)(ju4)", "差异/(cha1)(yi4)", "差不多/(cha4)(bu4)(duo1)",
    "单卡/(dan1)(ka3)", "多卡/(duo1)(ka3)", "卡片/(ka3)(pian4)",
    "执行/(zhi2)(xing2)", "命令行/(ming4)(ling4)(hang2)",
    "数量/(shu4)(liang4)", "数据/(shu4)(ju4)", "加载/(jia1)(zai4)",
    "压测/(ya1)(ce4)", "压轴/(ya1)(zhou4)", "占比/(zhan4)(bi3)", "占了/(zhan4)(le5)",
    "量化/(liang4)(hua4)", "分片/(fen1)(pian4)", "切分/(qie1)(fen1)",
    "一笔带过/(yi4)(bi3)(dai4)(guo4)", "长程/(chang2)(cheng2)", "长上下文/(chang2)(shang4)(xia4)(wen2)",
    "流式输出/(liu2)(shi4)(shu1)(chu1)", "准确率/(zhun3)(que4)(lv4)",
    "落到/(luo4)(dao4)", "打平/(da3)(ping2)",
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
            return info, tones
        last_err = proc.stderr.decode("utf-8", errors="replace") + "\n" + proc.stdout.decode("utf-8", errors="replace")
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"mmx speech synthesize failed:\n{last_err[:1200]}")
