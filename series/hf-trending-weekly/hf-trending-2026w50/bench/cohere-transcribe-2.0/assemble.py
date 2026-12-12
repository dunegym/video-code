"""合成：Cohere Transcribe 2.0 实测视频（60px 双排折行保护字幕 + SRT + -16 LUFS）。"""
import json
import os
import subprocess
from script import ORDER

tm = json.load(open("timing.json", encoding="utf-8"))
run = lambda *a: subprocess.run(list(a), check=True)
os.makedirs("build", exist_ok=True)
NAME = "hf_bench_cohere_transcribe_2_w50"
FONT_SUB = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"


def vw(s: str) -> float:
    return sum(1.0 if ord(c) > 0x2E80 else 0.55 for c in s)


def wrap_sub(s: str, maxw: float = 28.0, sep: str = r"\N") -> str:
    if vw(s) <= maxw:
        return s
    mid = len(s) // 2
    best, best_dist = None, 10**9
    for idx, ch in enumerate(s):
        if ch in ("、", "，", "；", "：", " "):
            d = abs(idx - mid)
            if d < best_dist and 4 <= idx <= len(s) - 4:
                best_dist = d
                best = idx + (0 if ch == " " else 1)
    if best is None:
        return s
    a, b = s[:best].strip(), s[best:].strip()
    return f"{a}{sep}{b}" if a and b else s


parts = []
for s in ORDER:
    out = f"build/{s}_av.mp4"
    if os.environ.get("SKIP_PARTS") and os.path.exists(out):
        parts.append(out)
        continue
    d = tm[s]["total"]
    run(
        "ffmpeg", "-y", "-v", "error",
        "-i", f"media/videos/scenes/1080p30/{s}.mp4", "-i", f"audio/{s}.wav",
        "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration=2,fps=30,trim=0:{d},setpts=PTS-STARTPTS,format=yuv420p[v];[1:a]atrim=0:{d},asetpts=PTS-STARTPTS[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", "30",
        "-c:a", "pcm_s16le", "-ar", "48000", "-t", str(d), out,
    )
    parts.append(out)

open("build/list.txt", "w", encoding="utf-8").write("".join(f"file '{p.split('/')[-1]}'\n" for p in parts))
run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/list.txt", "-c", "copy", "build/joined.mkv")


def ts_ass(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def ts_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


ev, off = [], 0.0
for s in ORDER:
    for c in tm[s]["subs"]:
        ev.append((off + c["start"], off + c["end"], c["text"].rstrip("、，。；："), "Sub"))
    off += float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"build/{s}_av.mp4"], capture_output=True, text=True, check=True).stdout)

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT_SUB},60,&H00F3EDE6,&H00FFFFFF,&H00110D0D,&H99000000,0,0,0,0,100,100,1,0,1,3.5,0,2,60,60,34,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open("subtitles.ass", "w", encoding="utf-8").write(
    head + "".join(f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},{st},,0,0,0,,{wrap_sub(t, 28.0, r'\N')}\n" for a, b, t, st in ev)
)
open(f"{NAME}.srt", "w", encoding="utf-8").write(
    "\n".join(f"{i}\n{ts_srt(a)} --> {ts_srt(b)}\n{wrap_sub(t, 28.0, chr(10))}\n" for i, (a, b, t, st) in enumerate(ev, 1))
)
run(
    "ffmpeg", "-y", "-v", "error", "-i", "build/joined.mkv", "-vf", "ass=subtitles.ass",
    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", f"{NAME}.mp4",
)
print("done", f"{NAME}.mp4", "total_s", round(off, 2))
