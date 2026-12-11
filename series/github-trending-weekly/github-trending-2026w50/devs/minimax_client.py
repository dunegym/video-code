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
    # Chinese polyphones
    "重新/(chong2)(xin1)", "重排/(chong2)(pai2)", "重验/(chong2)(yan4)", "重用/(chong2)(yong4)",
    "重要/(zhong4)(yao4)", "重度/(zhong4)(du4)", "重型/(zhong4)(xing2)", "笨重/(ben4)(zhong4)",
    "执行/(zhi2)(xing2)", "行里/(hang2)(li3)", "一行/(yi4)(hang2)", "银行/(yin2)(hang2)",
    "还是/(hai2)(shi4)", "还有/(hai2)(you3)", "还没/(hai2)(mei2)", "还能/(hai2)(neng2)",
    "还把/(hai2)(ba3)", "还在/(hai2)(zai4)", "还要/(hai2)(yao4)", "还支持/(hai2)(zhi1)(chi2)",
    "还补上/(hai2)(bu3)(shang4)", "还顺带/(hai2)(shun4)(dai4)", "还附带/(hai2)(fu4)(dai4)",
    "只能/(zhi3)(neng2)", "只是/(zhi3)(shi4)", "只有/(zhi3)(you3)", "只用/(zhi3)(yong4)",
    "只读/(zhi3)(du2)", "只留/(zhi3)(liu2)", "只放/(zhi3)(fang4)", "只做/(zhi3)(zuo4)",
    "只盯/(zhi3)(ding1)", "只写/(zhi3)(xie3)", "只激活/(zhi3)(ji1)(huo2)", "只暴露/(zhi3)(bao4)(lu4)",
    "只开放/(zhi3)(kai1)(fang4)", "只跑/(zhi3)(pao3)",
    "调度/(diao4)(du4)", "调用/(diao4)(yong4)", "调优/(tiao2)(you1)", "调试/(tiao2)(shi4)",
    "校验/(jiao4)(yan4)", "卡片/(ka3)(pian4)", "卡住/(ka3)(zhu4)", "加载/(jia1)(zai4)",
    "星数/(xing1)(shu4)", "数量/(shu4)(liang4)", "数据/(shu4)(ju4)",
    "差距/(cha1)(ju4)", "差异/(cha1)(yi4)", "差/(cha1)",
    "铺展/(pu1)(zhan3)", "切分/(qie1)(fen1)", "省去/(sheng3)(qu4)", "省掉/(sheng3)(diao4)",
    "长在/(zhang3)(zai4)", "藏着/(cang2)(zhe5)", "得/(dei3)",
    # Repos w50 terms
    "thesysdev/thesys dev", "openui/Open U I", "OpenUI Lang/Open U I Lang",
    "Thesys/Thesys", "React/React", "Vue/Vue", "Svelte/Svelte", "Angular/Angular",
    "SwiftUI/Swift U I", "Jetpack Compose/Jetpack Compose",
    "Slack/Slack", "Teams/Teams", "Discord/Discord", "Telegram/Telegram", "WhatsApp/WhatsApp",
    "AG-UI/A G U I", "A2UI/A two U I", "JSON/J S O N", "TypeScript/TypeScript", "Python/Python",
    "magnitudedev/magnitude dev", "magnitude/Magnitude", "Rust/Rust",
    "MoE/M o E", "NVMe/N V M e", "KV/K V", "GPU/G P U", "CPU/C P U", "NVIDIA/NVIDIA",
    "AMD/A M D", "Intel/Intel", "Mac/Mac", "PC/P C",
    "jesdga95/jesdga ninety five", "basalt/Basalt", "Blackwell/Blackwell",
    "DGX Spark/D G X Spark", "CUDA 13/CUDA thirteen", "NVFP4/N V F P four", "MXFP8/M X F P eight",
    "Qwen4-35B-A3B/Qwen four thirty five B A three B", "Qwen4/Qwen four",
    "RTX 5090/R T X fifty ninety", "Unsloth/Un sloth", "OpenAI/Open A I", "Anthropic/Anthropic",
    "openworker/Open Worker", "Tauri/Tauri", "harness SDK/harness S D K",
    "OpenShell/Open Shell", "Docker/Docker", "Windows/Windows",
    "VoltAgent/Volt Agent", "awesome-design-md/awesome design M D",
    "DESIGN.md/design M D", "AGENTS.md/agents M D", "Google Stitch/Google Stitch",
    "Vibe Coding/Vibe Coding", "Figma/Figma", "Markdown/Markdown",
    # Devs w50 terms
    "Chimney/Chimney", "dsh-Go/D S H Go", "DeepSeek Harness/Deep Seek Harness", "DeepSeek/Deep Seek",
    "Flutter/Flutter", "Ubuntu/Ubuntu", "Node/Node", "PRoot/P Root", "Root/Root",
    "Termux/Termux", "SSH/S S H", "iOS/i O S",
    "Kim Morrison/Kim Morrison", "kim-em/kim e m", "lean-zip/lean zip", "Lean 4/Lean four", "Lean/Lean",
    "DeepMind/Deep Mind", "DEFLATE/deflate", "Zlib/Z lib", "Gzip/G zip", "miniz_oxide/miniz oxide",
    "DeepCold/Deep Cold", "botmux/bot mux", "macOS/mac O S", "Swift/Swift", "Linux/Linux", "PR/P R",
    "lauren/lauren", "poteto/poteto", "xAI/x A I", "React Compiler/React Compiler",
    "hiring-without-whiteboards/hiring without whiteboards", "brainmaxxing/brain maxing", "how/how",
    "David Nguyen/David Nguyen", "ePlus-DEV/e Plus dev", "google-ai/google A I",
    "Textual/Textual", "ADB/A D B", "Frida/Frida", "Google Play/Google Play", "Google AI/Google A I",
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
