"""Download and normalize official visual assets for w49 repos and devs episodes."""
import pathlib
import shutil
import urllib.request
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
W48_PROC = ROOT.parent / "github-trending-2026w48" / "ai" / "assets" / "proc"

REPOS_ASSETS = ROOT / "repos" / "assets"
REPOS_PROC = REPOS_ASSETS / "proc"
REPOS_RAW = REPOS_ASSETS / "raw"
REPOS_PROC.mkdir(parents=True, exist_ok=True)
REPOS_RAW.mkdir(parents=True, exist_ok=True)

DEVS_ASSETS = ROOT / "devs" / "assets"
DEVS_PROC = DEVS_ASSETS / "proc"
DEVS_RAW = DEVS_ASSETS / "raw"
DEVS_PROC.mkdir(parents=True, exist_ok=True)
DEVS_RAW.mkdir(parents=True, exist_ok=True)


def download(url: str, dest: pathlib.Path) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as e:
        print(f"  [warn] failed {url}: {e}")
        return False


def to_png(src: pathlib.Path, dst: pathlib.Path, max_w: int = 1600):
    im = Image.open(src).convert("RGBA")
    if im.width > max_w:
        nh = int(im.height * max_w / im.width)
        im = im.resize((max_w, nh), Image.LANCZOS)
    im.save(dst, "PNG")


def normalize_avatars(assets_dir: pathlib.Path, proc_dir: pathlib.Path):
    for p in assets_dir.glob("avatar_*.png"):
        im = Image.open(p).convert("RGBA").resize((400, 400), Image.LANCZOS)
        im.save(p, "PNG")
        im.save(proc_dir / p.name, "PNG")
        print(f"  avatar ok: {p.relative_to(ROOT)}")


def main():
    print("=== Normalizing avatars ===")
    normalize_avatars(REPOS_ASSETS, REPOS_PROC)
    normalize_avatars(DEVS_ASSETS, DEVS_PROC)

    print("\n=== Fetching/preparing REPOS visuals ===")
    repo_urls = {
        "ocr-highlights.png": "https://raw.githubusercontent.com/alibaba/open-code-review/main/imgs/highlights-en.png",
        "ocr-benchmark.png": "https://raw.githubusercontent.com/alibaba/open-code-review/main/imgs/benchmark-en.png",
        "nod-call-brief.webp": "https://raw.githubusercontent.com/n8n-io/nod/main/docs/src/assets/readme/call-brief.webp",
        "nod-approval.webp": "https://raw.githubusercontent.com/n8n-io/nod/main/docs/src/assets/readme/approval.webp",
        "nod-price-watch.webp": "https://raw.githubusercontent.com/n8n-io/nod/main/docs/src/assets/readme/price-watch.webp",
    }
    for fn, url in repo_urls.items():
        raw_p = REPOS_RAW / fn
        if download(url, raw_p):
            out_p = REPOS_PROC / (pathlib.Path(fn).stem + ".png")
            to_png(raw_p, out_p)
            print(f"  repo asset ok: {out_p.name}")

    # Copy verified official website screenshots from w48 for repos whose official sites were captured
    for fn in ["ocr-home.png", "nod-hero.png", "mwg-docs.png", "mwg-eval.png", "stitch-og.png",
               "plan-home.png", "plan-annotate.png", "plan-inbox.png", "plan-review.png", "plan-html.png"]:
        src = W48_PROC / fn
        if src.exists() and not (REPOS_PROC / fn).exists():
            shutil.copy2(src, REPOS_PROC / fn)
            print(f"  copied official site screenshot: {fn}")

    print("\n=== Fetching/preparing DEVS visuals ===")
    dev_urls = {
        "ccs-hero.png": "https://raw.githubusercontent.com/SaladDay/cc-switch-cli/main/assets/screenshots/hero.png",
        "ccs-home.png": "https://raw.githubusercontent.com/SaladDay/cc-switch-cli/main/assets/screenshots/home-en.png",
        "ccs-switch.png": "https://raw.githubusercontent.com/SaladDay/cc-switch-cli/main/assets/screenshots/switch-en.png",
        "dbx-hero.png": "https://dl.dbxio.com/assets/readme-hero-20260925.png",
        "dbx-dark.png": "https://dl.dbxio.com/assets/screenshot-dark.png",
        "dbx-er.png": "https://dl.dbxio.com/assets/screenshot-er.png",
        "praison-claw.webp": "https://raw.githubusercontent.com/MervinPraison/PraisonAI/main/.github/images/ui/claw-desktop-dark.webp",
        "praison-bot.webp": "https://raw.githubusercontent.com/MervinPraison/PraisonAI/main/.github/images/ui/bot-desktop-dark.webp",
        "logseq-avatar.png": "https://github.com/logseq.png?size=400",
    }
    for fn, url in dev_urls.items():
        raw_p = DEVS_RAW / fn
        if download(url, raw_p):
            out_p = DEVS_PROC / (pathlib.Path(fn).stem + ".png")
            to_png(raw_p, out_p)
            print(f"  dev asset ok: {out_p.name}")


if __name__ == "__main__":
    main()
