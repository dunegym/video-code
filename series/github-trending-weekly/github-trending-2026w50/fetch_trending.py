"""Fetch GitHub Weekly Trending repos & developers in the same snapshot."""
import datetime
import json
import pathlib
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
(ROOT / "repos").mkdir(parents=True, exist_ok=True)
(ROOT / "devs").mkdir(parents=True, exist_ok=True)

URL_REPOS = "https://github.com/trending?since=weekly"
URL_DEVS = "https://github.com/trending/developers?since=weekly"


def fetch_html(url: str, retries: int = 3) -> str:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            last_err = e
            print(f"[warn] attempt {attempt} failed for {url}: {e}")
    raise last_err


def parse_repos(html: str):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    articles = soup.select("article.Box-row")
    items = []
    for idx, art in enumerate(articles, 1):
        a = art.select_one("h2 a")
        full = "/".join(p.strip() for p in a.get_text().split("/") if p.strip())
        desc_el = art.select_one("p")
        desc = desc_el.get_text(" ", strip=True) if desc_el else ""
        lang_el = art.select_one('[itemprop="programmingLanguage"]')
        lang = lang_el.get_text(strip=True) if lang_el else "Unknown"
        star_a = art.select_one('a[href$="/stargazers"]')
        total_stars = int(star_a.get_text(strip=True).replace(",", "")) if star_a else 0
        wk_el = art.select_one("span.d-inline-block.float-sm-right")
        wk_txt = wk_el.get_text(strip=True) if wk_el else ""
        m = re.search(r"([\d,]+)", wk_txt)
        week_stars = int(m.group(1).replace(",", "")) if m else 0
        items.append({
            "page_rank": idx,
            "repo": full,
            "owner": full.split("/")[0],
            "name": full.split("/")[1],
            "language": lang,
            "total_stars": total_stars,
            "week_stars": week_stars,
            "description": desc,
        })
    return items


def parse_devs(html: str):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    articles = soup.select("article.Box-row")
    items = []
    for idx, art in enumerate(articles, 1):
        name_a = art.select_one("h1.h3 a")
        name = name_a.get_text(" ", strip=True) if name_a else ""
        href = name_a.get("href", "").strip("/") if name_a else ""
        login_p = art.select_one("p.f4 a")
        login = login_p.get_text(" ", strip=True) if login_p else href
        if not name:
            name = login
        # Popular repo
        pop_article = art.select_one("article")
        pop_repo = ""
        pop_desc = ""
        if pop_article:
            ra = pop_article.select_one("h1 a")
            if ra:
                pop_href = ra.get("href", "").strip("/")
                pop_repo = pop_href
            desc_div = pop_article.select_one("div.f6.color-fg-muted.mt-1")
            if desc_div:
                pop_desc = desc_div.get_text(" ", strip=True)
        # Avatar URL
        av_img = art.select_one("img.rounded.avatar-user") or art.select_one("img.avatar")
        avatar_url = av_img.get("src", "") if av_img else ""
        items.append({
            "page_rank": idx,
            "login": login,
            "name": name,
            "popular_repo": pop_repo,
            "popular_repo_desc": pop_desc,
            "avatar_url": avatar_url,
        })
    return items


def main():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_bj = now_utc.astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    now_pst = now_utc.astimezone(datetime.timezone(datetime.timedelta(hours=-8)))

    with ThreadPoolExecutor(max_workers=2) as ex:
        f_repos = ex.submit(fetch_html, URL_REPOS)
        f_devs = ex.submit(fetch_html, URL_DEVS)
        html_repos = f_repos.result()
        html_devs = f_devs.result()

    (RAW / "trending_repos_weekly.html").write_text(html_repos, encoding="utf-8")
    (RAW / "trending_devs_weekly.html").write_text(html_devs, encoding="utf-8")

    snap = (
        f"Beijing (UTC+8): {now_bj.strftime('%Y-%m-%d %H:%M:%S %z')}\n"
        f"PST (UTC-8):     {now_pst.strftime('%Y-%m-%d %H:%M:%S %z')}\n"
        f"Repos URL:       {URL_REPOS}\n"
        f"Devs URL:        {URL_DEVS}\n"
    )
    (RAW / "snapshot_time.txt").write_text(snap, encoding="utf-8")
    print(snap)

    repos = parse_repos(html_repos)
    devs = parse_devs(html_devs)

    print(f"=== REPOS ({len(repos)} items) ===")
    for it in repos:
        print(
            f"{it['page_rank']:2d}. {it['repo']:42s} | +{it['week_stars']:6d}/wk | "
            f"{it['total_stars']:7d} total | {it['language']:14s} | {it['description'][:60]}"
        )

    print(f"\n=== DEVS ({len(devs)} items) ===")
    for it in devs:
        print(
            f"{it['page_rank']:2d}. {it['name']} (@{it['login']}) | repo: {it['popular_repo']} | {it['popular_repo_desc'][:55]}"
        )

    out_repos = {
        "snapshot_bj": now_bj.isoformat(),
        "snapshot_pst": now_pst.isoformat(),
        "url": URL_REPOS,
        "count": len(repos),
        "items": repos,
    }
    out_devs = {
        "snapshot_bj": now_bj.isoformat(),
        "snapshot_pst": now_pst.isoformat(),
        "url": URL_DEVS,
        "count": len(devs),
        "items": devs,
    }
    (ROOT / "trending_repos_weekly.json").write_text(json.dumps(out_repos, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "trending_devs_weekly.json").write_text(json.dumps(out_devs, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
