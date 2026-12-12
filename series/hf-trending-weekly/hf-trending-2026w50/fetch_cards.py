import json
import pathlib
import urllib.request
import urllib.error

BASE = pathlib.Path(__file__).resolve().parent
RAW = BASE / "raw"
CARDS = RAW / "cards"
CARDS.mkdir(parents=True, exist_ok=True)

CANDIDATES = [
    ("ideogram", "ideogram-ai/Ideogram-4.6-dev"),
    ("ideogram_comfy", "ideogram-ai/Ideogram-4.6-dev-Comfy"),
    ("cohere", "CohereLabs/cohere-transcribe-2.0"),
    ("cohere_nano", "CohereLabs/cohere-transcribe-2.0-nano"),
    ("nanbeige", "Nanbeige/Nanbeige4.3-3B"),
    ("nanbeige_gguf", "Nanbeige/Nanbeige4.3-3B-GGUF"),
    ("vidu", "GensPI/Vidu-S3"),
    ("ltx25", "Lightricks/LTX-2.5"),
    ("acemusic", "ACE-Music/ACE-Music-V1-Flash"),
    ("magenta", "google/magenta-realtime-3"),
]

W49_EXITED = [
    "kandinskylab/Kandinsky-ImageSR-2.0",
    "ibm-granite/granite-docling-v2-2b",
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


for key, repo in CANDIDATES:
    print(f"=== {key}: {repo} ===")
    try:
        meta = json.loads(fetch(f"https://huggingface.co/api/models/{repo}?blobs=true"))
        (CARDS / f"{key}_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        tot_bytes = sum(s.get("size", 0) or 0 for s in meta.get("siblings", []))
        print(f"  created={meta.get('createdAt')} lastMod={meta.get('lastModified')} likes={meta.get('likes')} dl={meta.get('downloads')} files={len(meta.get('siblings', []))} totalGB={tot_bytes/1e9:.2f} gated={meta.get('gated')}")
    except Exception as e:
        print(f"  meta err: {e}")

    try:
        readme = fetch(f"https://huggingface.co/{repo}/raw/main/README.md").decode("utf-8", errors="replace")
        (CARDS / f"{key}_README.md").write_text(readme, encoding="utf-8")
        print(f"  README: {len(readme)} chars")
    except Exception as e:
        print(f"  README err: {e}")

    try:
        disc = json.loads(fetch(f"https://huggingface.co/api/models/{repo}/discussions?limit=30"))
        (CARDS / f"{key}_discussions.json").write_text(json.dumps(disc, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  discussions: {len(disc.get('discussions', []))}")
    except Exception as e:
        print(f"  disc err: {e}")

print("\n=== W49 EXITED STATUS ===")
w49_status = {}
for repo in W49_EXITED:
    try:
        meta = json.loads(fetch(f"https://huggingface.co/api/models/{repo}"))
        w49_status[repo] = {"likes": meta.get("likes"), "downloads": meta.get("downloads"), "trendingScore": meta.get("trendingScore")}
        print(f"  {repo}: likes={meta.get('likes')} dl={meta.get('downloads')} score={meta.get('trendingScore')}")
    except Exception as e:
        print(f"  {repo} err: {e}")
(RAW / "w49_exited_status.json").write_text(json.dumps(w49_status, ensure_ascii=False, indent=2), encoding="utf-8")
