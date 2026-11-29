"""把朱楓林集(98y6h42f41)至今的人裁金标冻结成 dataset 分片 items.jsonl。
输入：中央库 feedback/events 的 user 事件、Artifact 标注页原始回收（raw/）、标注当时的产物包（取字框）。"""
import json, glob, os, sys, collections, hashlib
EV = '/home/user/guji-data/main/98y6h42f41/feedback/events'
WS = '/home/user/98y6h42f41-zhu-feng-lin-ji'
PK = {'01': WS + '/_packs/rev-001-r0/01', '1r1': WS + '/_packs/rev-001-r1/01', '2': WS + '/products/2'}
OUT = sys.argv[1]
BOOK = '98y6h42f41'

def raw_index(d):
    p = os.path.join(d, '_raw_index.json')
    return json.load(open(p)) if os.path.exists(p) else {}
RAW = {k: raw_index(v) for k, v in PK.items()}

_cache = {}
def page_cells(pack, page, step):
    k = (pack, page, step)
    if k not in _cache:
        f = os.path.join(PK[pack], step, 'p%04d.json' % page)
        cells = {}
        if os.path.exists(f):
            d = json.load(open(f))
            d = d.get('char_index') or d.get(step) or d
            for col in d.get('columns', []):
                for c in col['chars']:
                    cells[c['id']] = c
        _cache[k] = cells
    return _cache[k]

def verify(pack, page, lk, chars):
    chars = {c for c in chars if c}
    sa = page_cells(pack, page, 'seed_admit').get(lk) or {}
    if sa.get('channel') == 'human' and sa.get('char') in chars:
        return 'human', '包内该格放行渠道为 human 且字一致'
    gm = page_cells(pack, page, 'glyph_match').get(lk) or {}
    top = [c[0] for c in (gm.get('candidates') or [])[:5]]
    ar = page_cells(pack, page, 'align_ref').get(lk) or {}
    seen = set(top) | {sa.get('char'), ar.get('align_char')}
    hit = chars & seen
    if hit:
        return 'cand', '包内该格字形前5／参校／放行字含标注时显示或裁定的字（%s）' % ''.join(sorted(hit))
    return None, '包内该格对不上标注时的字，字框未核实'

def load(f):
    return [json.loads(l) for l in open(os.path.join(EV, f))]

# u 伴随事件：原事件 id -> u
U = {}
for f in glob.glob(EV + '/*~u.jsonl'):
    for e in load(os.path.basename(f)):
        a = e['target'].get('anchor') or {}
        if 'u' in a:
            U[e['id'][:-2]] = a['u']

items = {}
def add(it):
    items[it['id']] = it

VMAP = {'confirm': 'char', 'not_a_char': 'notchar', 'seg_defect': 'seg'}

ART = os.path.join(OUT, 'raw')
CARD = {}
ARTV = {}
for src in ['hi', 'lo', 'bq']:
    for f in sorted(glob.glob(f'{ART}/{src}/*.json')):
        d = json.load(open(f)); d = d.get('data', d)
        if 'items' in d:
            for it in d['items']:
                CARD.setdefault(it['id'], it.get('pre'))
                ARTV.setdefault((src, it['id']), {'v': it.get('v'), 'card': it.get('pre'), 'page': d.get('page'), 'secs': d.get('secs'), 'single': False, 't': None})
        elif 'id' in d:
            CARD[d['id']] = d.get('card')
            ARTV[(src, d['id'])] = {'v': d.get('v'), 'card': d.get('card'), 'single': True, 't': d.get('t')}

# 1) 冷启动 Artifact 标注页（批 H-cold-0102-1126b/c）
for f in ['H-cold-0102-1126b.jsonl', 'H-cold-0102-1126c.jsonl']:
    for e in load(f):
        t = e['target']; vol = t['book']; key = t['key']; page = t['page']
        pack = '01' if vol == '01' else '2'
        lk = key if vol == '01' else '2' + key[2:]
        cs = page_cells(pack, page, 'cell_shrink').get(lk)
        ok, why = verify(pack, page, lk, [e['payload']['shape'], CARD.get(key)])
        img = RAW[pack].get('%d.png' % page, {})
        add({'id': f'{BOOK}:{key}@cold', 'anchor': {
                'book_id': BOOK, 'vol': vol.lstrip('0') or vol, 'page': page, 'col': t['col'], 'slot': t['slot'],
                'u': U.get(e['id']), 'space': 'raw_page_px@top-right',
                'bbox': cs['bbox_page'] if cs else None, 'page_sha256': img.get('sha256'),
                'bbox_from': ('rev-001-r0 包 cell_shrink' if pack == '01' else 'cv0.9.12 main 包 cell_shrink（册 02→2 改名后）'),
                'key_at_label': key},
            'input': {'card_char': CARD.get(key), 'via': 'char_card Artifact（首批人审高把握／低把握页）'},
            'expected': {'status': 'char', 'char': e['payload']['shape']},
            'label_origin': 'human', 'stratum': '首批人审·Artifact', 'stratum_weight': 1.0,
            'status': 'active' if (ok and cs) else 'stale',
            'anchor_check': why,
            'source_events': [e['id']] + ([e['id'] + '~u'] if e['id'] in U else []),
            'labeled_at': e['ts'], 'reviewer': 'Sheldon', 'history': []})

# 2) 网站精校页（001-r0、001-r1），事件自带原图字框
seen = set()
for f in ['H-web-01-2026-11-27.jsonl', 'H-web-01-2026-11-27-1833-001-r0.jsonl', 'H-web-01-2026-11-27-2338-001-r1.jsonl']:
    rev = '001-r1' if 'r1' in f else '001-r0'
    for e in load(f):
        t = dict(e['target']); a = t.get('anchor') or {}; p = e['payload']
        if t.get('page') is None:
            m = t['key'].split(':'); t['page'], t['col'], t['slot'] = int(m[1]), int(m[2]), m[3]
        dk = (p.get('request_id'), t['key'])
        if dk in seen:
            continue
        seen.add(dk)
        pack = '1r1' if rev == '001-r1' else '01'
        img = RAW[pack].get('%d.png' % t['page'], {})
        st = VMAP.get(p.get('v'), p.get('v'))
        exp = {'status': st}
        if st == 'char':
            exp['char'] = p.get('shape')
        add({'id': f'{BOOK}:{t["key"]}@web-{rev}', 'anchor': {
                'book_id': BOOK, 'vol': '1', 'page': t['page'], 'col': t.get('col'), 'slot': t.get('slot'),
                'u': U.get(e['id']) or a.get('u'), 'space': 'raw_page_px@top-right', 'bbox': a.get('bbox'),
                'content_sha': a.get('content_sha'), 'page_sha256': img.get('sha256'),
                'bbox_from': f'网站待审单 {rev} 事件自带', 'key_at_label': t['key']},
            'input': {'pending_reason': p.get('pending_reason'), 'ctx': a.get('ctx'), 'note': p.get('note') or None},
            'expected': exp, 'label_origin': 'human', 'stratum': f'网站精校·{rev}', 'stratum_weight': 1.0,
            'status': 'active' if a.get('bbox') else 'stale',
            'source_events': [e['id']], 'labeled_at': e['ts'], 'reviewer': 'Sheldon', 'history': []})

# 3) 只在 Artifact 里、没写成中央库事件的标注
COLD = {i['anchor']['key_at_label'] for i in items.values() if i['stratum'].startswith('首批')}
AMAP = {'pick': 'char', 'seg': 'seg', 'notchar': 'notchar', 'unclear': 'unclear', 'unknown': 'unclear', 'other': 'other'}
SRCNAME = {'hi': '首批人审·Artifact（未入库）', 'lo': '首批人审·Artifact（未入库）', 'bq': '参校本新字快审·Artifact'}
URL = {'hi': 'https://claude.ai/artifact/8fXBWLMra7HakzEtJ3rSqa', 'lo': 'https://claude.ai/artifact/29j1eGj9CDLGjJX3FivyNb', 'bq': 'https://claude.ai/artifact/PsUW1tMTHgPSvMCGUxWaNo'}
for (src, key), a in sorted(ARTV.items()):
    if src != 'bq' and key in COLD:
        continue
    v = a['v'] or ''
    kind, _, ch = v.partition(':')
    st = AMAP.get(kind, kind)
    vol, page = key.split(':')[0], int(key.split(':')[1])
    pack = '01' if vol == '01' else '2'
    lk = key if vol == '01' else '2' + key[2:]
    cs = page_cells(pack, page, 'cell_shrink').get(lk)
    ok, why = verify(pack, page, lk, [ch, a['card']])
    img = RAW[pack].get('%d.png' % page, {})
    status = 'active' if (ok and cs) else 'stale'
    if st in ('unclear', 'other'):
        status = 'uncertain'
    if src == 'bq' and not a['single'] and a.get('secs', 99) < 10:
        status = 'uncertain'; why += '；该页 %.1f 秒整页确认，用户说只看了第一页' % a['secs']
    exp = {'status': st}
    if st == 'char':
        exp['char'] = ch
    m = key.split(':')
    add({'id': f'{BOOK}:{key}@{src}', 'anchor': {
            'book_id': BOOK, 'vol': vol.lstrip('0'), 'page': page, 'col': int(m[2]), 'slot': m[3], 'u': None,
            'space': 'raw_page_px@top-right', 'bbox': cs['bbox_page'] if cs else None, 'page_sha256': img.get('sha256'),
            'bbox_from': ('rev-001-r0 包 cell_shrink' if pack == '01' else 'cv0.9.12 main 包 cell_shrink（册 02→2 改名后）'),
            'key_at_label': key},
        'input': {'card_char': a['card'], 'via': URL[src], 'whole_page_confirm': not a['single']},
        'expected': exp, 'label_origin': 'human', 'stratum': SRCNAME[src], 'stratum_weight': 1.0,
        'status': status, 'anchor_check': why, 'source_events': [f'artifact:{URL[src]}#review/{key}'],
        'labeled_at': '2026-11-26', 'reviewer': 'Sheldon', 'history': []})

os.makedirs(OUT, exist_ok=True)
rows = sorted(items.values(), key=lambda x: (x['anchor']['vol'], x['anchor']['page'], x['anchor']['col'] or 0, str(x['anchor']['slot']).zfill(4), x['id']))
with open(os.path.join(OUT, 'items.jsonl'), 'w') as fo:
    for r in rows:
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')
c = collections.Counter((r['stratum'], r['anchor']['vol'], r['expected']['status'], r['status']) for r in rows)
for k, v in sorted(c.items()):
    print(k, v)
print('total', len(rows), 'with u', sum(1 for r in rows if r['anchor']['u']))
