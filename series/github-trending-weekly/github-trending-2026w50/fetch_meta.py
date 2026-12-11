"""Fetch GitHub API metadata, READMEs, user profiles, releases, and avatars for w49 Top 5 repos & devs."""
import base64
import json
import pathlib
import urllib.request
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "raw"
RAW.mkdir(exist_ok=True)
(ROOT / "repos" / "assets" / "proc").mkdir(parents=True, exist_ok=True)
(ROOT / "devs" / "assets" / "proc").mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "github-trending-weekly-research/1.0",
    "Accept": "application/vnd.github+json",
}


def get_json(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_reason": str(e), "_url": url}
    except Exception as e:
        return {"_error": -1, "_reason": str(e), "_url": url}


def get_text(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "github-trending-weekly-research/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return None


def download_file(url: str, dest: pathlib.Path):
    if not url:
        return False
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as e:
        print(f"  [warn] download failed {url}: {e}")
        return False


def fetch_repo_bundle(full_repo: str):
    owner, repo = full_repo.split("/", 1)
    safe = f"{owner}_{repo}"
    meta = get_json(f"https://api.github.com/repos/{full_repo}")
    (RAW / f"meta_{safe}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # README via raw.githubusercontent or API
    default_branch = meta.get("default_branch", "main") if isinstance(meta, dict) else "main"
    readme = None
    for fname in ("README.md", "readme.md", "Readme.md", "README.MD"):
        readme = get_text(f"https://raw.githubusercontent.com/{full_repo}/{default_branch}/{fname}")
        if readme:
            break
    if not readme:
        rm_api = get_json(f"https://api.github.com/repos/{full_repo}/readme")
        if isinstance(rm_api, dict) and rm_api.get("content"):
            readme = base64.b64decode(rm_api["content"]).decode("utf-8", errors="replace")
    if readme:
        (RAW / f"README_{safe}.md").write_text(readme, encoding="utf-8")
    else:
        (RAW / f"README_{safe}.md").write_text("(README not found)\n", encoding="utf-8")

    # Latest releases (up to 5)
    rels = get_json(f"https://api.github.com/repos/{full_repo}/releases?per_page=5")
    (RAW / f"releases_{safe}.json").write_text(json.dumps(rels, ensure_ascii=False, indent=2), encoding="utf-8")

    return meta, len(readme or ""), len(rels) if isinstance(rels, list) else 0


def main():
    repos_data = json.loads((ROOT / "trending_repos_weekly.json").read_text(encoding="utf-8"))
    devs_data = json.loads((ROOT / "trending_devs_weekly.json").read_text(encoding="utf-8"))

    print("=== Fetching Top 5 Repos ===")
    for it in repos_data["items"][:5]:
        full = it["repo"]
        meta, rlen, nrel = fetch_repo_bundle(full)
        av_url = (meta.get("owner") or {}).get("avatar_url", "")
        if av_url:
            download_file(av_url + "&s=400" if "?" in av_url else av_url + "?s=400",
                          ROOT / "repos" / "assets" / f"avatar_{it['owner']}.png")
        lic = (meta.get("license") or {}).get("spdx_id") if isinstance(meta, dict) else None
        print(f"  #{it['page_rank']} {full} | created={meta.get('created_at','?')[:10]} | lic={lic} | readme={rlen}B | rels={nrel}")

    print("\n=== Fetching Top 5 Devs ===")
    for it in devs_data["items"][:5]:
        login = it["login"]
        user = get_json(f"https://api.github.com/users/{login}")
        (RAW / f"user_{login}.json").write_text(json.dumps(user, ensure_ascii=False, indent=2), encoding="utf-8")

        # Also fetch user's top repos by stars
        urepos = get_json(f"https://api.github.com/users/{login}/repos?sort=stars&direction=desc&per_page=8")
        (RAW / f"user_repos_{login}.json").write_text(json.dumps(urepos, ensure_ascii=False, indent=2), encoding="utf-8")

        av_url = user.get("avatar_url") or it.get("avatar_url", "")
        if av_url:
            download_file(av_url + "&s=400" if "?" in av_url else av_url + "?s=400",
                          ROOT / "devs" / "assets" / f"avatar_{login}.png")

        pop = it.get("popular_repo", "")
        if pop and "/" in pop:
            meta, rlen, nrel = fetch_repo_bundle(pop)
            lic = (meta.get("license") or {}).get("spdx_id") if isinstance(meta, dict) else None
            print(f"  #{it['page_rank']} {login} ({user.get('name')}) | pop={pop} | stars={meta.get('stargazers_count')} | lang={meta.get('language')} | lic={lic} | readme={rlen}B | rels={nrel}")
        else:
            print(f"  #{it['page_rank']} {login} ({user.get('name')}) | NO POP REPO")


if __name__ == "__main__":
    main()
