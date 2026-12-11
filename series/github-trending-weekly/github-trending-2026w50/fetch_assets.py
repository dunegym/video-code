"""Download and normalize official visual assets for w50 repos and devs episodes."""
import pathlib
import urllib.request
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent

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
    im = Image.open(src)
    if getattr(im, "is_animated", False) and im.n_frames > 1:
        im.seek(im.n_frames // 2)
    im = im.convert("RGBA")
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
        "openui-banner.png": "https://raw.githubusercontent.com/thesysdev/openui/main/assets/banner.png",
        "openui-demo.gif": "https://raw.githubusercontent.com/thesysdev/openui/main/assets/demo.gif",
        "basalt-frontend.gif": "https://raw.githubusercontent.com/jesdga95/basalt/main/docs/img/frontend.gif",
        "openworker-how.png": "https://raw.githubusercontent.com/andrewyng/openworker/main/docs/assets/how-it-works.png",
        "designmd-banner.png": "https://cdn.voltagent.dev/awesome-repo/website-starter-kit-banner-dark-0315e5f9c1.png",
    }
    for fn, url in repo_urls.items():
        raw_p = REPOS_RAW / fn
        if download(url, raw_p):
            out_p = REPOS_PROC / (pathlib.Path(fn).stem + ".png")
            to_png(raw_p, out_p)
            print(f"  repo asset ok: {out_p.name} ({out_p.stat().st_size}B)")

    print("\n=== Fetching/preparing DEVS visuals ===")
    dev_urls = {
        "dsh-hero.webp": "https://raw.githubusercontent.com/ccch1mneyyy/dsh-Go/main/docs/assets/hero-zh-dark.webp",
        "dsh-remote.webp": "https://raw.githubusercontent.com/ccch1mneyyy/dsh-Go/main/docs/assets/f-remote-zh-dark.webp",
        "dsh-phone.webp": "https://raw.githubusercontent.com/ccch1mneyyy/dsh-Go/main/docs/assets/f-phone-zh-dark.webp",
        "googleai-tui.png": "https://raw.githubusercontent.com/hoangsvit/google-ai/main/images/terminal-ui-overview.png",
    }
    for fn, url in dev_urls.items():
        raw_p = DEVS_RAW / fn
        if download(url, raw_p):
            out_p = DEVS_PROC / (pathlib.Path(fn).stem + ".png")
            to_png(raw_p, out_p)
            print(f"  dev asset ok: {out_p.name} ({out_p.stat().st_size}B)")


if __name__ == "__main__":
    main()
