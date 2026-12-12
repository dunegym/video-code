import gc
import json
import os
import platform
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

OUT_JSON = Path("/content/cohere_bench_results.json")
WORK = Path("/content/cohere_work")
WORK.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)


def gpu_vram_mb():
    r = run_cmd("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    try:
        return int(r.stdout.strip().splitlines()[0])
    except Exception:
        return -1


def hw_info():
    gpu = run_cmd("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader").stdout.strip()
    cuda = run_cmd("nvcc --version | grep release").stdout.strip()
    os_rel = run_cmd("grep PRETTY_NAME /etc/os-release | cut -d= -f2 | tr -d '\"'").stdout.strip()
    cpu = run_cmd("lscpu | grep 'Model name' | cut -d: -f2").stdout.strip()
    cores = os.cpu_count()
    ram_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024**3), 1)
    return {
        "gpu": gpu,
        "cuda": cuda,
        "os": os_rel,
        "cpu": cpu,
        "cpu_cores": cores,
        "ram_gb": ram_gb,
        "python": platform.python_version(),
    }


print("=== 1. Hardware & Installing Dependencies ===", flush=True)
info = hw_info()
print(json.dumps(info, ensure_ascii=False, indent=2), flush=True)

# Upgrade transformers to >=5.27.0 and install audio deps
inst = subprocess.run(
    [sys.executable, "-m", "pip", "install", "-q", "-U", "transformers[torch,audio]>=5.27.0", "soundfile", "librosa", "accelerate"],
    text=True, capture_output=True
)
if inst.returncode != 0:
    print("pip stderr:", inst.stderr[-1000:], flush=True)
    # Try without >=5.27.0 pinned if latest PyPI has another version
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers", "soundfile", "librosa", "accelerate"], check=True)

import numpy as np
import soundfile as sf
import torch
import transformers

info["torch"] = torch.__version__
info["transformers"] = transformers.__version__
print(f"torch={torch.__version__}, transformers={transformers.__version__}, cuda_avail={torch.cuda.is_available()}", flush=True)

from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

# Download test audio samples
SAMPLES = {
    "en_fleurs": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/fleurs_en_us_test_0346.wav",
    "en_weather": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/bcn_weather.mp3",
    "es_fleurs": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/fleur_es_sample.wav",
}
sample_paths = {}
for name, url in SAMPLES.items():
    ext = Path(url).suffix
    p = WORK / f"{name}{ext}"
    if not p.exists():
        urllib.request.urlretrieve(url, p)
    sample_paths[name] = str(p)

# Check if uploaded Chinese sample exists
zh_path = Path("/content/zh_sample.flac")
if zh_path.exists():
    sample_paths["zh_news"] = str(zh_path)

# Load en_fleurs and create 30s, 60s, 180s long audio + 10s silence at 16kHz
import librosa
en_wav, sr = librosa.load(sample_paths["en_fleurs"], sr=16000, mono=True)
print(f"en_fleurs duration: {len(en_wav)/16000:.2f}s", flush=True)

long_paths = {}
for dur_s in (30, 60, 180):
    reps = int(np.ceil(dur_s * 16000 / len(en_wav)))
    arr = np.tile(en_wav, reps)[: dur_s * 16000]
    p = WORK / f"en_{dur_s}s.wav"
    sf.write(p, arr, 16000)
    long_paths[dur_s] = str(p)

sil_p = WORK / "silence_10s.wav"
sf.write(sil_p, np.zeros(10 * 16000, dtype=np.float32), 16000)
sample_paths["silence_10s"] = str(sil_p)

results = {
    "hardware": info,
    "models": {},
    "qualitative": {},
}


def bench_model(tag, model_id, device="cuda", dtype=torch.bfloat16, run_qual=False):
    print(f"\n=== Benchmarking {tag} ({model_id} | {device} | {dtype}) ===", flush=True)
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
    base_vram = gpu_vram_mb()

    t0 = time.perf_counter()
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(
        model_id,
        dtype=dtype,
    ).to(device).eval()
    load_s = round(time.perf_counter() - t0, 2)
    idle_vram = gpu_vram_mb()
    n_params_m = round(sum(p.numel() for p in model.parameters()) / 1e6, 1)
    print(f"  Loaded in {load_s}s | params={n_params_m}M | vram={idle_vram} MB (base {base_vram} MB)", flush=True)

    # Warmup
    inp = processor.apply_transcription_request(sample_paths["en_fleurs"], language="en").to(device, dtype=dtype)
    with torch.inference_mode():
        _ = model.generate(**inp)
    if device == "cuda":
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()

    entry = {
        "model_id": model_id,
        "device": device,
        "dtype": str(dtype).replace("torch.", ""),
        "params_m": n_params_m,
        "load_s": load_s,
        "idle_vram_mb": idle_vram,
        "throughput": {},
        "modes": {},
    }

    # 1. Single-file duration scaling (30s, 60s, 180s on GPU; 30s on CPU)
    durs = (30, 60, 180) if device == "cuda" else (30,)
    for dur_s in durs:
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        inp = processor.apply_transcription_request(long_paths[dur_s], language="en").to(device, dtype=dtype)
        with torch.inference_mode():
            out = model.generate(**inp)
        if device == "cuda":
            torch.cuda.synchronize()
        elapsed = time.perf_counter() - t0
        rtfx = round(dur_s / elapsed, 1)
        peak_alloc = round(torch.cuda.max_memory_allocated() / (1024**2)) if device == "cuda" else 0
        smi_vram = gpu_vram_mb() if device == "cuda" else 0
        entry["throughput"][f"b1_{dur_s}s"] = {
            "audio_s": dur_s,
            "batch": 1,
            "elapsed_s": round(elapsed, 3),
            "rtfx": rtfx,
            "peak_alloc_mb": peak_alloc,
            "smi_vram_mb": smi_vram,
        }
        print(f"  [b1 {dur_s}s] {elapsed:.3f}s -> {rtfx} RTFx | alloc={peak_alloc}MB smi={smi_vram}MB", flush=True)

    # 2. Batch scaling on GPU (batch 4, 8 of 30s audio = 120s, 240s)
    if device == "cuda":
        for bs in (4, 8):
            try:
                torch.cuda.reset_peak_memory_stats()
                files = [long_paths[30]] * bs
                t0 = time.perf_counter()
                inp = processor.apply_transcription_request(files, language="en").to(device, dtype=dtype)
                with torch.inference_mode():
                    out = model.generate(**inp)
                torch.cuda.synchronize()
                elapsed = time.perf_counter() - t0
                tot_audio = 30 * bs
                rtfx = round(tot_audio / elapsed, 1)
                peak_alloc = round(torch.cuda.max_memory_allocated() / (1024**2))
                smi_vram = gpu_vram_mb()
                entry["throughput"][f"b{bs}_30s"] = {
                    "audio_s": tot_audio,
                    "batch": bs,
                    "elapsed_s": round(elapsed, 3),
                    "rtfx": rtfx,
                    "peak_alloc_mb": peak_alloc,
                    "smi_vram_mb": smi_vram,
                }
                print(f"  [b{bs} x 30s = {tot_audio}s] {elapsed:.3f}s -> {rtfx} RTFx | alloc={peak_alloc}MB smi={smi_vram}MB", flush=True)
            except Exception as e:
                print(f"  [b{bs}] err: {e}", flush=True)
                entry["throughput"][f"b{bs}_30s"] = {"error": str(e)[:200]}

    # 3. Modes on 60s audio (GPU only): 10ms alignment, 80ms CTC, Forced Alignment (encoder-only)
    if device == "cuda":
        # 10ms word timestamps
        try:
            t0 = time.perf_counter()
            inp = processor.apply_transcription_request(long_paths[60], language="en").to(device, dtype=dtype)
            with torch.inference_mode():
                out = model.generate(**inp, return_alignment_logits=True)
            tr = processor.decode(out.sequences, skip_special_tokens=True)
            ts = processor.align_word_timestamps(
                tr, out.alignment_logits, inp["attention_mask"],
                language="en", audio_chunk_index=inp["audio_chunk_index"]
            )
            torch.cuda.synchronize()
            elapsed = time.perf_counter() - t0
            n_words = len(ts[0]["chunks"]) if ts and isinstance(ts[0], dict) else 0
            entry["modes"]["ts_10ms_60s"] = {"elapsed_s": round(elapsed, 3), "rtfx": round(60 / elapsed, 1), "words": n_words}
            print(f"  [10ms TS 60s] {elapsed:.3f}s -> {60/elapsed:.1f} RTFx | words={n_words}", flush=True)
        except Exception as e:
            print(f"  [10ms TS] err: {e}", flush=True)
            entry["modes"]["ts_10ms_60s"] = {"error": str(e)[:200]}

        # 80ms CTC word timestamps
        try:
            t0 = time.perf_counter()
            inp = processor.apply_transcription_request(long_paths[60], language="en").to(device, dtype=dtype)
            with torch.inference_mode():
                out = model.generate(**inp, return_word_timestamp_logits=True)
            tr = processor.decode(out.sequences, skip_special_tokens=True)
            ts = processor.align_word_timestamps(
                tr, out.word_timestamp_logits, inp["attention_mask"],
                language="en", audio_chunk_index=inp["audio_chunk_index"]
            )
            torch.cuda.synchronize()
            elapsed = time.perf_counter() - t0
            n_words = len(ts[0]["chunks"]) if ts and isinstance(ts[0], dict) else 0
            entry["modes"]["ts_80ms_60s"] = {"elapsed_s": round(elapsed, 3), "rtfx": round(60 / elapsed, 1), "words": n_words}
            print(f"  [80ms TS 60s] {elapsed:.3f}s -> {60/elapsed:.1f} RTFx | words={n_words}", flush=True)
        except Exception as e:
            print(f"  [80ms TS] err: {e}", flush=True)
            entry["modes"]["ts_80ms_60s"] = {"error": str(e)[:200]}

        # Standalone Forced Alignment (encoder-only)
        try:
            inp_ref = processor.apply_transcription_request(long_paths[60], language="en").to(device, dtype=dtype)
            with torch.inference_mode():
                ref_out = model.generate(**inp_ref)
            ref_txt = processor.decode(ref_out, skip_special_tokens=True, audio_chunk_index=inp_ref["audio_chunk_index"])[0]
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            inp = processor.apply_transcription_request(long_paths[60], language="en").to(device, dtype=dtype)
            with torch.inference_mode():
                enc = model.model.encoder(inp["input_features"], attention_mask=inp["attention_mask"], output_hidden_states=True)
                al = model.get_alignment_logits(enc, inp["input_features"], inp["attention_mask"])
            ts = processor.align_word_timestamps(
                ref_txt, al, inp["attention_mask"],
                language="en", audio_chunk_index=inp["audio_chunk_index"]
            )
            torch.cuda.synchronize()
            elapsed = time.perf_counter() - t0
            n_words = len(ts["chunks"]) if isinstance(ts, dict) else 0
            entry["modes"]["forced_align_60s"] = {"elapsed_s": round(elapsed, 3), "rtfx": round(60 / elapsed, 1), "words": n_words}
            print(f"  [Forced Align 60s] {elapsed:.3f}s -> {60/elapsed:.1f} RTFx | words={n_words}", flush=True)
        except Exception as e:
            print(f"  [Forced Align] err: {e}", flush=True)
            entry["modes"]["forced_align_60s"] = {"error": str(e)[:200]}

    # 4. Qualitative checks (verbatim vs clean, silence, auto-lang, Spanish, Mandarin + Chinese word timestamps)
    if run_qual:
        qual = {}
        for mode in ("verbatim", "clean"):
            inp = processor.apply_transcription_request(sample_paths["en_weather"], language="en", transcript_mode=mode).to(device, dtype=dtype)
            with torch.inference_mode():
                out = model.generate(**inp)
            qual[f"en_weather_{mode}"] = processor.decode(out, skip_special_tokens=True)[0]
            print(f"  [weather {mode}]: {qual[f'en_weather_{mode}']}", flush=True)

        # Silence hallucination check
        inp = processor.apply_transcription_request(sample_paths["silence_10s"], language="en").to(device, dtype=dtype)
        with torch.inference_mode():
            out = model.generate(**inp)
        qual["silence_10s"] = processor.decode(out, skip_special_tokens=True)[0]
        print(f"  [silence_10s]: {repr(qual['silence_10s'])}", flush=True)

        # Auto language detect on Spanish
        inp = processor.apply_transcription_request(sample_paths["es_fleurs"], language=None).to(device, dtype=dtype)
        with torch.inference_mode():
            out = model.generate(**inp)
        qual["es_auto"] = processor.decode(out, skip_special_tokens=True)[0]
        print(f"  [es_auto]: {qual['es_auto']}", flush=True)

        # Mandarin Chinese + word timestamps check
        if "zh_news" in sample_paths:
            for lang_arg in ("zh", None):
                inp = processor.apply_transcription_request(sample_paths["zh_news"], language=lang_arg).to(device, dtype=dtype)
                with torch.inference_mode():
                    out = model.generate(**inp, return_alignment_logits=True)
                txt = processor.decode(out.sequences, skip_special_tokens=True)[0]
                ts = processor.align_word_timestamps(
                    [txt], out.alignment_logits, inp["attention_mask"],
                    language="zh", audio_chunk_index=inp["audio_chunk_index"]
                )
                chunks = ts[0]["chunks"] if ts and isinstance(ts[0], dict) else []
                joined_ts = "".join(c["text"] for c in chunks)
                k = "zh_explicit" if lang_arg == "zh" else "zh_auto"
                qual[k] = {
                    "transcript": txt,
                    "ts_chunk_count": len(chunks),
                    "ts_joined": joined_ts,
                    "unaligned": ts[0].get("unaligned_words", []) if ts and isinstance(ts[0], dict) else [],
                    "sample_chunks": chunks[:6],
                }
                print(f"  [{k}]: {txt}", flush=True)
                print(f"  [{k} ts_joined ({len(chunks)} chunks)]: {joined_ts}", flush=True)
        results["qualitative"][tag] = qual

    del model, processor
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    results["models"][tag] = entry


bench_model("2b_bf16_gpu", "CohereLabs/cohere-transcribe-2.0", "cuda", torch.bfloat16, run_qual=True)
bench_model("2b_fp16_gpu", "CohereLabs/cohere-transcribe-2.0", "cuda", torch.float16, run_qual=False)
bench_model("nano_bf16_gpu", "CohereLabs/cohere-transcribe-2.0-nano", "cuda", torch.bfloat16, run_qual=True)
bench_model("nano_fp32_cpu", "CohereLabs/cohere-transcribe-2.0-nano", "cpu", torch.float32, run_qual=False)
bench_model("2b_fp32_cpu", "CohereLabs/cohere-transcribe-2.0", "cpu", torch.float32, run_qual=False)

OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n=== DONE! Saved to", OUT_JSON, "===", flush=True)
