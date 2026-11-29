import json, os, urllib.request, re

ROOT = r'E:\Repository\video-code\series\hf-trending-weekly\hf-trending-2026w48'
CARDS = os.path.join(ROOT, 'raw', 'cards')
AVDIR = os.path.join(ROOT, 'assets', 'raw_av')
os.makedirs(CARDS, exist_ok=True)
os.makedirs(AVDIR, exist_ok=True)

repos = [
    ('sulphur', 'SulphurAI/Sulphur-3'),
    ('bonsai', 'prism-ml/Ternary-Bonsai-2.5-27B-GGUF'),
    ('inworld', 'inworld/voice-isolator'),
    ('ocria', 'llamaindex/OCRia-nano-1'),
    ('nemotron', 'nvidia/Nemotron-Labs-Image-30B-A3B'),
]

print('=== DISCUSSIONS ===')
for key, r in repos:
    slug = r.replace('/', '__')
    p = os.path.join(CARDS, f'{slug}_discussions.json')
    d = json.load(open(p, encoding='utf-8'))
    discs = d.get('discussions', [])
    print(f'\n[{r}] ({len(discs)} discussions):')
    for x in discs[:12]:
        print(f"  #{x.get('num')} [{x.get('status')}] ({x.get('numComments')}c) {x.get('title')}")

print('\n=== EXTRA FETCHES ===')
extras = [
    ('https://raw.githubusercontent.com/inworld-ai/voice-isolator/main/bench/README.md', 'inworld_bench.md'),
    ('https://huggingface.co/inworld/voice-isolator/resolve/main/docs/assets/board-dark.svg', 'inworld_board.svg'),
    ('https://huggingface.co/api/models/SulphurAI/Sulphur-3?blobs=true', 'sulphur3_meta.json'),
    ('https://huggingface.co/api/models/prism-ml/Ternary-Bonsai-2.5-27B-GGUF?blobs=true', 'bonsai_meta.json'),
    ('https://huggingface.co/api/models/nvidia/Nemotron-Labs-Image-30B-A3B?blobs=true', 'nemotron_meta.json'),
]
for url, fn in extras:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=25).read()
        open(os.path.join(CARDS, fn), 'wb').write(data)
        print('OK', fn, len(data))
    except Exception as e:
        print('ERR', fn, e)

print('\n=== AVATARS ===')
for key, r in repos:
    org = r.split('/')[0]
    url = f'https://huggingface.co/api/organizations/{org}/avatar'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        info = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
        av_url = info.get('avatarUrl')
        if av_url:
            if av_url.startswith('/'):
                av_url = 'https://huggingface.co' + av_url
            img = urllib.request.urlopen(urllib.request.Request(av_url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()
            ext = '.svg' if av_url.endswith('.svg') else '.png'
            outp = os.path.join(AVDIR, f'{key}{ext}')
            open(outp, 'wb').write(img)
            print('AV OK', key, org, len(img), av_url)
    except Exception as e:
        print('AV ERR', key, org, e)

print('\n=== LIKERS SAMPLE CHECK (ObjectId timestamps) ===')
import datetime
for key, r in repos:
    try:
        url = f'https://huggingface.co/api/models/{r}/likers'
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode())
        tot = len(data)
        since_aug = 0
        since_nov = 0
        for u in data:
            oid = u.get('_id', '')
            if len(oid) >= 8:
                ts = int(oid[:8], 16)
                dt = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
                if (dt.year, dt.month) >= (2026, 8):
                    since_aug += 1
                if (dt.year, dt.month) >= (2026, 11):
                    since_nov += 1
        print(f'LIKERS {r}: listed={tot}, >=2026-08={since_aug} ({since_aug/tot*100:.1f}%), >=2026-11={since_nov} ({since_nov/tot*100:.1f}%)')
    except Exception as e:
        print('LIKERS ERR', r, e)

print('\n=== FONTS ===')
for d in [r'C:\Windows\Fonts', os.path.expanduser(r'~\AppData\Local\Microsoft\Windows\Fonts')]:
    if os.path.exists(d):
        hits = [f for f in os.listdir(d) if any(k in f.lower() for k in ('noto', 'cjk', 'msyh', 'sourcehan'))]
        print(d, hits[:25])
