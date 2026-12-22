"""给 advset／damaged／pairs 的题补 batch／source_events（CV3，2026-12-22）。只补来源字段，不改题和标签。
题的查询实例（pairs 是两个实例）按实例号查字形库 admissions：人裁入库、未撤库、字与金标一致的才写 evidence.batch／event；
其余不写（＝来源不明，auto 入库的题本来就不是人裁）。用法: python backfill_batch.py --store 书id=<glyph_store> ... [--write]"""
import argparse, json, pathlib, collections
ap = argparse.ArgumentParser(); ap.add_argument('--store', action='append', required=True); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
root = pathlib.Path(__file__).resolve().parent.parent
ST = {}
for s in a.store:
    w, d = s.split('=', 1); adm = {}
    for l in open(pathlib.Path(d) / 'admissions.jsonl', encoding='utf-8'):
        x = json.loads(l); adm[x['instance_id']] = x
    ev = {json.loads(l)['instance_id'] for l in open(pathlib.Path(d) / 'evictions.jsonl', encoding='utf-8')}
    ST[w] = (adm, ev)
def src(w, iid, ch):
    adm, ev = ST[w]; x = adm.get(iid)
    if not x or iid in ev or x['provenance'] != 'human' or (ch is not None and x['char'] != ch): return None
    e = json.loads(x['evidence']) if isinstance(x['evidence'], str) else (x['evidence'] or {})
    return (e.get('batch'), e.get('event')) if (e.get('batch') or e.get('event')) else None
SETS = [('advset-qtw', '995ejelvk0', 'items.jsonl', 'query_id', 'held'), ('advset-shiji', '988g3f0wsu', 'items.jsonl', 'query_id', 'held'),
        ('advset-siku-v2', '96mid1ogzk', 'items.jsonl', 'query_id', 'held'), ('damaged-siku-v2', '96mid1ogzk', 'items.jsonl', 'query_id', 'gold'),
        ('damaged-shiji', '988g3f0wsu', 'items.jsonl', 'query_id', 'gold'),
        ('pairs-qtw', '995ejelvk0', 'pairs.jsonl', None, None), ('pairs-shiji', '988g3f0wsu', 'pairs.jsonl', None, None), ('pairs-siku-v2', '96mid1ogzk', 'pairs.jsonl', None, None)]
for name, w, fn, qk, gk in SETS:
    p = root / name / fn
    if not p.exists(): print(name, '无', fn); continue
    rows = [json.loads(l) for l in open(p, encoding='utf-8')]; c = collections.Counter()
    for r in rows:
        if qk:
            s = src(w, r[qk], r[gk])
            if s:
                if s[0]: r['batch'] = s[0]
                if s[1]: r['source_events'] = [s[1]]
                c['有来源'] += 1
            else: c['无来源'] += 1
        else:
            ss = [src(w, r['a'], None), src(w, r['b'], None)]
            bs = [x[0] for x in ss if x and x[0]]
            if bs: r['batch'] = bs
            if bs and len(bs) < 2: r['batch_partial'] = True
            c['两侧都有' if len(bs) == 2 else ('一侧有' if bs else '无来源')] += 1
    print(name, len(rows), dict(c))
    if a.write:
        with open(p, 'w', encoding='utf-8') as f: f.write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
