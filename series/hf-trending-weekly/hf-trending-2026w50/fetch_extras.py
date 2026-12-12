import json
import pathlib
import re
import urllib.request
from collections import Counter

BASE = pathlib.Path(__file__).resolve().parent
RAW = BASE / "raw"
CARDS = RAW / "cards"
AV_DIR = BASE / "assets" / "raw_av"
AV_DIR.mkdir(parents=True, exist_ok=True)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


# 1. Fetch Ideogram HTML model card text (publicly viewable even when gated=auto)
for key, repo in [("ideogram", "ideogram-ai/Ideogram-4.6-dev"), ("ideogram_comfy", "ideogram-ai/Ideogram-4.6-dev-Comfy")]:
    try:
        html = fetch(f"https://huggingface.co/{repo}").decode("utf-8", errors="replace")
        (CARDS / f"{key}_page.html").write_text(html, encoding="utf-8")
        # Extract readable text from model-card prose section
        m = re.search(r'<div class="prose[^"]*"[^>]*>(.*?)</div>\s*</section>', html, re.S)
        if not m:
            m = re.search(r'<article[^>]*>(.*?)</article>', html, re.S)
        body = m.group(1) if m else html[:40000]
        txt = re.sub(r'<script.*?</script>|<style.*?</style>', '', body, flags=re.S)
        txt = re.sub(r'<[^>]+>', '\n', txt)
        txt = re.sub(r'\n{3,}', '\n\n', txt).strip()
        (CARDS / f"{key}_README.md").write_text(txt, encoding="utf-8")
        print(f"{key} page extracted: {len(txt)} chars")
    except Exception as e:
        print(f"{key} page err: {e}")

# 2. Fetch organization avatars via HF API
ORGS = [
    ("ideogram", "ideogram-ai"),
    ("cohere", "CohereLabs"),
    ("nanbeige", "Nanbeige"),
    ("vidu", "GensPI"),
    ("acemusic", "ACE-Music"),
]
for key, org in ORGS:
    try:
        info = json.loads(fetch(f"https://huggingface.co/api/organizations/{org}/overview"))
        av_url = info.get("avatarUrl")
        if av_url and av_url.startswith("/"):
            av_url = "https://huggingface.co" + av_url
        if av_url:
            img_bytes = fetch(av_url)
            (AV_DIR / f"{key}.png").write_bytes(img_bytes)
            print(f"avatar {key} ({org}): {len(img_bytes)} bytes from {av_url}")
        else:
            print(f"avatar {key} ({org}): no avatarUrl in overview")
    except Exception as e:
        print(f"avatar {key} ({org}) err: {e}")

# 3. Likers registration check
TOP5 = [
    ("ideogram", "ideogram-ai/Ideogram-4.6-dev"),
    ("cohere", "CohereLabs/cohere-transcribe-2.0"),
    ("nanbeige", "Nanbeige/Nanbeige4.3-3B"),
    ("vidu", "GensPI/Vidu-S3"),
    ("acemusic", "ACE-Music/ACE-Music-V1-Flash"),
]
likers_summary = {}
for key, repo in TOP5:
    try:
        lst = json.loads(fetch(f"https://huggingface.co/api/models/{repo}/likers"))
        recent = 0
        for u in lst:
            # Check createdAt or _id timestamp (MongoDB ObjectId first 8 hex chars = unix timestamp)
            oid = u.get("_id", "")
            if len(oid) >= 8:
                ts = int(oid[:8], 16)
                # 2026-09-01 UTC = 1788220800
                if ts >= 1788220800:
                    recent += 1
        pct = (recent / len(lst) * 100) if lst else 0
        likers_summary[key] = {"repo": repo, "count": len(lst), "recent_since_2026_09": recent, "recent_pct": round(pct, 1)}
        print(f"likers {key}: count={len(lst)}, since_2026-09={recent} ({pct:.1f}%)")
    except Exception as e:
        print(f"likers {key} err: {e}")
(RAW / "likers_summary.json").write_text(json.dumps(likers_summary, ensure_ascii=False, indent=2), encoding="utf-8")
