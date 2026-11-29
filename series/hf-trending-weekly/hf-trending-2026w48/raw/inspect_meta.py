import json, urllib.request

CARDS = r'E:\Repository\video-code\series\hf-trending-weekly\hf-trending-2026w48\raw\cards'
for name in ['sulphur3_meta.json', 'bonsai_meta.json', 'nemotron_meta.json']:
    d = json.load(open(f'{CARDS}\\{name}', encoding='utf-8'))
    print(f'=== {name} ===')
    print('createdAt:', d.get('createdAt'), 'lastModified:', d.get('lastModified'), 'gated:', d.get('gated'))
    sibs = d.get('siblings', [])
    print('total files:', len(sibs))
    for s in sibs:
        rf = s['rfilename']
        sz = s.get('size') or 0
        if sz > 5e8 or rf.endswith(('.gguf', '.zip')) or (name == 'sulphur3_meta.json' and rf.endswith('.safetensors')):
            print(f'  {rf:55s} {sz/1e9:7.2f} GB')

for slug in ['ternary-bonsai-2-5-27b', 'nemotron-labs-image-30b-a3b']:
    url = f'https://artificialanalysis.ai/models/{slug}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as r:
            print('AA', slug, r.status, len(r.read()))
    except Exception as e:
        print('AA', slug, 'ERR', e)
