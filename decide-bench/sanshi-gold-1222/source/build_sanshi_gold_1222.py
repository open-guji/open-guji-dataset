"""三史金标快审页（12-22）收回 → decide-bench/sanshi-gold-1222 items.jsonl。
输入（同目录 source/）：quick_readback.json（快审页集合 review 读回）、detail_readback.json（详细页集合 labels 读回）、
carry_old_clicks.json（旧盲版三国志页用户已点的 5 格）、sample_meta.json（三书抽样页每格 loc/u/cands）、truth/*.tsv（机器放行字与分层）。
用法：python3 build_sanshi_gold_1222.py <source目录> <输出目录>"""
import json, sys, csv, datetime, collections, os
src, out = sys.argv[1], sys.argv[2]
BOOK = {'sgz': ('988g44mdch', '三国志'), 'hs': ('988g89tszv', '汉书'), 'hhs': ('988g25ri0x', '后汉书')}
J = lambda n: json.load(open(os.path.join(src, n), encoding='utf-8'))
quick, detail, carry, meta = J('quick_readback.json'), J('detail_readback.json'), J('carry_old_clicks.json'), J('sample_meta.json')
truth = {}
for k in BOOK:
    for r in csv.DictReader(open(os.path.join(src, 'truth', f'{k}.tsv'), encoding='utf-8'), delimiter='\t'):
        truth[r['id']] = r
iso = lambda ms: datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone(datetime.timedelta(hours=-8))).isoformat(timespec='seconds')
Q = {d['data']['id']: d['data'] for d in quick if d['id'].startswith('i_')}
Dt = {d['data']['id']: d['data'] for d in detail if d['id'].startswith('i_')}
VAR = set(json.load(open(os.path.join(src, 'variant_pairs.json'), encoding='utf-8')))  # "放行字|金标字" 在 cv edges.tsv 里为 variant 关系的对
rows = []
def row(cid, exp, how, t, extra=None):
    k = cid.split('|')[0]; tr = truth[cid]; m = meta[cid]; loc = m['loc']; bid, bname = BOOK[k]
    mach = tr['machine']
    kind = 'same' if exp == mach else ('variant' if f'{mach}|{exp}' in VAR else 'other')
    r = {'id': f"{bid}:{cid.split('|')[1]}",
         'label_origin': 'human', 'labeler': 'Sheldon（三史金标快审页／详细页）', 'labeled_at': iso(t),
         'label_how': how, 'batch': 'sanshi-gold-1222', 'stratum': tr['stratum'], 'status': 'active',
         'input': {'machine_char': mach, 'channel': tr['channel'], 'ref_char': tr['ref'], 'lib_top': tr['lib_top'], 'cands': m['cands']},
         'expected': {'char': exp}, 'machine_vs_human': kind,
         'anchor': {'book': bid, 'book_name': bname, 'u': int(tr['u']) if tr['u'] not in ('', 'None') else None,
                    'cell_at_cut': tr['cell'], 'page': loc['page'], 'content_sha16': loc['page_sha'], 'src_rev': loc.get('src_rev'),
                    'frame': loc.get('frame'), 'space': 'raw_page_px@top-right', 'bbox': loc['bbox_page']}}
    if extra: r.update(extra)
    rows.append(r)
for cid, q in Q.items():
    if cid in Dt:
        d = Dt[cid]; ex = {}
        if d.get('note'): ex['user_note'] = d['note']
        if d.get('note') and '切分' in d['note']: ex['flags'] = ['cut_defect_noted']
        row(cid, d['pick'], 'detail_pick', d['t'], ex)
    else:
        assert not q.get('bad'), cid
        row(cid, truth[cid]['machine'], 'quick_ok_after_section_done' if q['how'] == 'page_ok' else 'quick_click_ok', q['t'],
            {'anchor_bias': True})
for cid, c in carry.items():
    row(cid, c['pick'], 'old_blind_pick', c['t'])
rows.sort(key=lambda r: (r['anchor']['book_name'], r['anchor']['page'], r['id']))
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'items.jsonl'), 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
c = collections.Counter((r['anchor']['book_name'], r['machine_vs_human']) for r in rows)
print(len(rows), dict(c))
