"""Generate data.json for HF Trending Weekly 2026w50 from raw snapshot."""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
RAW = BASE / "raw"
models = json.loads((RAW / "trending_models.json").read_text(encoding="utf-8"))
by_id = {m["id"]: (i + 1, m) for i, m in enumerate(models)}

def pick(repo, rank, short, metric_note=""):
    raw_rank, m = by_id[repo]
    owner, name = repo.split("/", 1)
    return {
        "rank": rank,
        "raw_rank": raw_rank,
        "repo": repo,
        "owner": owner,
        "name": name,
        "likes": m.get("likes", 0),
        "downloads": m.get("downloads", 0),
        "trendingScore": round(float(m.get("trendingScore", 0)), 1),
        "pipeline_tag": m.get("pipeline_tag") or "-",
        "short": short,
        "note": metric_note,
    }

data = {
    "_meta": {
        "week": "2026w50",
        "date_cn": "2026 年 12 月 12 日",
        "date_short": "2026 第 50 周 · 12 月 12 日",
        "snapshot_bj": "2026-12-12 17:02:16 +0800",
        "snapshot_pst": "2026-12-12 01:02:16 -0800",
        "source_url": "https://huggingface.co/api/models?sort=trendingScore&limit=40&full=true",
    },
    "items": {
        "ideogram": pick("ideogram-ai/Ideogram-4.6-dev", 1, "9.3B 单流 DiT 文生图与多轮编辑"),
        "cohere": pick("CohereLabs/cohere-transcribe-2.0", 2, "2B 14 语语音识别与 10ms 词级对齐"),
        "nanbeige": pick("Nanbeige/Nanbeige4.3-3B", 3, "3B 循环 Transformer 本地智能体模型"),
        "vidu": pick("GensPI/Vidu-S3", 4, "实时 1080p 交互数字人与视频编辑"),
        "acemusic": pick("ACE-Music/ACE-Music-V1-Flash", 5, "循环 Transformer 48kHz 流式整曲生成"),
    },
}

(BASE / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("Wrote data.json:")
for k, v in data["items"].items():
    print(f"  #{v['rank']} (raw #{v['raw_rank']}) {v['repo']} | likes={v['likes']} dl={v['downloads']} score={v['trendingScore']}")
