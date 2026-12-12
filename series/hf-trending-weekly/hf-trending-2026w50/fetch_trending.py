import datetime
import json
import pathlib
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent
RAW = BASE / "raw"
RAW.mkdir(parents=True, exist_ok=True)

URL = "https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
data = urllib.request.urlopen(req, timeout=30).read()
(RAW / "trending_models.json").write_bytes(data)

bj = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
pst = bj.astimezone(datetime.timezone(datetime.timedelta(hours=-8)))
iso = bj.isocalendar()
snap = (
    f"Beijing: {bj.strftime('%Y-%m-%d %H:%M:%S %z')}\n"
    f"PST: {pst.strftime('%Y-%m-%d %H:%M:%S %z')}\n"
    f"ISO Week: {iso.year}w{iso.week:02d}\n"
    f"URL: {URL}\n"
)
(RAW / "snapshot_time.txt").write_text(snap, encoding="utf-8")

models = json.loads(data)
print("Fetched", len(models), "models at", bj.strftime("%Y-%m-%d %H:%M:%S %z"))
for i, m in enumerate(models, 1):
    mid = m.get("id", "")
    sc = m.get("trendingScore", 0)
    lk = m.get("likes", 0)
    dl = m.get("downloads", 0)
    pipe = m.get("pipeline_tag") or "-"
    print(f"{i:2d}. {mid:52s} | score={sc:5} | likes={lk:6} | dl={dl:8} | {pipe}")
