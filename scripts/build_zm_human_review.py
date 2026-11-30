#!/usr/bin/env python3
"""由 source/page-data.json＋source/u-map.json 重建 items.jsonl（殿本 ZM 线两个人审页的金标，格式整理）。
用法：python scripts/build_zm_human_review.py human-review/<name>/v1
"""
import json, sys, pathlib
base = pathlib.Path(sys.argv[1])
meta = json.loads((base / 'metadata.json').read_text(encoding='utf-8'))
art = meta['source'].rsplit('/', 1)[-1]
raw = json.loads((base / 'source/page-data.json').read_text(encoding='utf-8'))
umap = json.loads((base / 'source/u-map.json').read_text(encoding='utf-8'))
bbox = json.loads((base / 'source/bbox-map.json').read_text(encoding='utf-8'))
out = []
for r in raw:
    m = umap[r['id']]
    b = bbox[f"{m['vol']}:{m['cell']}"]
    out.append({'id': f"96mid1ogzk/vol{m['vol']:02d}/u{m['u']}",
        'anchor': {'book': '96mid1ogzk', 'vol': m['vol'], 'u': m['u'], 'cell_label': m['cell'],
                   'note': 'u 是册内永久字格号；cell_label 页:列:格 仅供人读',
                   'page_png': b['page_png'], 'page_sha256': b['page_sha256'], 'bbox_page': b['bbox_page'],
                   'pack': {'label': b['pack_label'], 'digest': b['pack_digest']}},
        'expected': {'char': r['choice']},
        'input': {k: r[k] for k in ('cnn', 'cur', 'L', 'R', 'reason', 'how') if k in r} | {'booktext_char': m['char_in_booktext_1126']},
        'label_origin': 'human', 'labeler': r['by'], 'labeled_via': 'artifact:' + art, 'ts': r['at'], 'status': 'active'})
(base / 'items.jsonl').write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in out), encoding='utf-8')
print(len(out))
