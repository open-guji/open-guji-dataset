"""汉书(988g89tszv 册02、26)、朱楓林集(98y6h42f41 册1) 定字测试集 v1：把抽样、大模型盲判/文意判、人裁页读回合成 items.jsonl。
用法：python3 scripts/build_cv4_newbooks_1201.py <work目录(含 hanshu/ mbj/ cards_meta.json、llm_*.json、human_sel.json、res_hs2/ res_mb2/)> <out目录>"""
import json, sys, glob, os, shutil, collections
W, OUT = sys.argv[1], sys.argv[2]
HS = sys.argv[3] if len(sys.argv) > 3 else 'res_hs2'  # 汉书人裁读回目录
VER = sys.argv[4] if len(sys.argv) > 4 else '1.0.0'
PACKS = {'hanshu': {'02': ('cv0.9.9-c5-g-e3b0c4-k1-F-cv099', '/home/user/scratch/hs/02'), '26': ('cv0.9.10-c5-g-e3b0c4-k1-F2-cv0910', '/home/user/scratch/hs/26')},
         'mbj': {'1': ('cv0.10.2-c--g-0854f4-ink-flat', '/home/user/scratch/mb/1')}}
BID = {'hanshu': '988g89tszv', 'mbj': '98y6h42f41'}
meta = {(b, p['id']): p for b in BID for p in json.load(open(f'{W}/{b}/cards_meta.json'))}
blind = {(r['book'], r['id']): r for r in json.load(open(f'{W}/blind_graded.json'))}
ctx1 = {(r['book'], r['id']): r for r in json.load(open(f'{W}/llm_ctx_out.json'))}
ctx2 = {(r['book'], r['id']): r for r in json.load(open(f'{W}/llm_ctxhigh.json'))}
ctx3 = {(r['book'], r['id']): r for r in json.load(open(f'{W}/llm_ctx14_fable.json'))}
sel = json.load(open(f'{W}/human_sel.json'))
human_ids = {(b, r['id']): r['grp'] for b in sel for r in sel[b]}
res = {}
for b, d in [('hanshu', HS), ('mbj', 'res_mb2')]:
    for f in glob.glob(f'{W}/{d}/review/i_*.json'):
        j = json.load(open(f)); x = j.get('data', j); res[(b, x['id'].split(':', 1)[1])] = x
rawidx = {}
def sha(b, vol, page):
    k = (b, vol)
    if k not in rawidx: rawidx[k] = json.load(open(PACKS[b][vol][1] + '/_raw_index.json'))
    return rawidx[k].get(f'{page}.png', {}).get('sha256')
items = []; cnt = collections.Counter()
for (b, cid), p in meta.items():
    vol = p['vol']; a = {'book': BID[b], 'vol': vol, 'page': p['page'], 'cell_key_at_labeling': cid, 'u': None,
        'page_image_sha256': sha(b, vol, p['page']), 'space': 'raw_page_px@top-right', 'bbox': p['bbox_page'], 'cut_pack': PACKS[b][vol][0]}
    it = {'id': f'{BID[b]}:{cid}', 'anchor': a, 'stratum': p['stratum'],
          'input': {'machine_char': p['char'], 'admit': p['admit'], 'channel': p['channel'], 'doubts': p['doubts'], 'cov': p['cov'], 'left': p['left'], 'right': p['right']}}
    if p['char'] in '日曰己已巳':
        r3, r2, r1 = ctx3.get((b, cid)), ctx2.get((b, cid)), ctx1[(b, cid)]
        r = r3 or r1; model = 'claude-fable-5-2 (ctx±40)' if r3 else 'claude-opus-5-5 (ctx±12)'
        ch = r['ai']; conf = r['conf']
        unknown = ch is None or (conf or 0) < 0.8
        it.update(label_origin='ai', labeler=model, batch='ctx-ai-1201', status='unknown' if unknown else 'active',
                  expected={'char': None if unknown else ch}, ai={'char': ch, 'conf': conf, 'why': r['why'], 'opus_first': {'char': r1['ai'], 'conf': r1['conf']},
                  **({'opus_high': {'char': r2['ai'], 'conf': r2['conf']}} if r2 else {})})
        cnt[('ctx-ai', it['status'])] += 1
    elif (b, cid) in human_ids:
        x = res.get((b, cid)); bl = blind[(b, cid)]
        it['ai_blind'] = {'char': bl['ai'], 'conf': bl['conf'], 'kind': bl['kind'], 'why': bl['why']}
        it['shown_group'] = human_ids[(b, cid)]
        if x is None:
            it.update(label_origin='human', labeler='Sheldon', batch='grid-human-1201', status='pending_human', expected={'char': None})
        else:
            at = x.get('t')
            if x['ok']:
                it.update(expected={'char': p['char']}, status='active')
            else:
                it.update(expected={'char': None, 'machine_wrong': True}, status='machine_wrong')
            it.update(label_origin='human', labeler='Sheldon（字形快审表，全对点错；页上字头印的是机器字）', batch='grid-human-1201', how=x['how'], labeled_at_ms=at)
        cnt[('human', it['status'])] += 1
    else:
        bl = blind[(b, cid)]
        agree = bl['ai'] == p['char'] and bl['kind'] == 'char'
        it['ai_blind'] = {'char': bl['ai'], 'conf': bl['conf'], 'kind': bl['kind'], 'why': bl['why']}
        it.update(label_origin='silver', labeler='claude-opus-5-5 盲判(ctx±12)与机器字一致', batch='silver-1201',
                  status='silver' if (bl['conf'] or 0) >= 0.9 else 'silver_low', expected={'char': p['char']})
        cnt[('silver', it['status'])] += 1
    items.append(it)
os.makedirs(OUT + '/source', exist_ok=True)
open(OUT + '/items.jsonl', 'w').write(''.join(json.dumps(i, ensure_ascii=False) + '\n' for i in items))
for f in ['cards_meta.json']:
    for b in BID: shutil.copy(f'{W}/{b}/{f}', f'{OUT}/source/{b}_{f}')
for f in ['blind_graded.json', 'llm_ctx_out.json', 'llm_ctxhigh.json', 'llm_ctx14_fable.json', 'human_sel.json', 'llm_vis.py', 'sample.py', 'llm_ctx.py', 'ctx14.py']:
    shutil.copy(f'{W}/{f}', f'{OUT}/source/{f}')
for b, d in [('hanshu', HS), ('mbj', 'res_mb2')]:
    os.makedirs(f'{OUT}/source/review_{b}', exist_ok=True)
    for f in glob.glob(f'{W}/{d}/review/*.json'): shutil.copy(f, f'{OUT}/source/review_{b}/')
json.dump({'name': 'decide-bench/new-books-1201', 'version': VER, 'schema_version': 1, 'created': '2026-12-01', 'total_samples': len(items), 'sample_unit': '字格',
           'status_counts': {f'{a}:{s}': n for (a, s), n in sorted(cnt.items())}, 'books': {'hanshu': '988g89tszv 册02、26', 'mbj': '98y6h42f41 册1'}},
          open(OUT + '/metadata.json', 'w'), ensure_ascii=False, indent=1)
print(len(items), dict(cnt))
