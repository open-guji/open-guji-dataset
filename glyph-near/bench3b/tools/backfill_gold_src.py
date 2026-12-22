"""给 bench3b 已冻结册的 gold 格补 label.gold_src（CV3，2026-12-22）。金标字不改。
unified.jsonl 来的格：cv eval/gold_origin.classify；seed_admit:human（放行通道人裁，无批次）的格：查字形库 admissions 的 evidence.batch/event，字不一致或已撤库＝unknown。
用法: python backfill_gold_src.py --cv <cv仓> --names <批次名单tsv> --unified <unified.jsonl> --store 书id=<glyph_store> ..."""
import argparse, gzip, json, pathlib, re, sys, collections
ap = argparse.ArgumentParser(); ap.add_argument('--cv', required=True); ap.add_argument('--names', required=True)
ap.add_argument('--unified', required=True); ap.add_argument('--store', action='append', required=True); a = ap.parse_args()
sys.path.insert(0, a.cv)
from open_guji_cv.eval.gold_origin import ModelBatches, classify
mb = ModelBatches.load(path=a.names); assert mb.ok, mb.error
root = pathlib.Path(__file__).resolve().parent.parent
uni = {}
for l in open(a.unified, encoding='utf-8'):
    r = json.loads(l)
    if r.get('kind') == 'shape' and r.get('status') == 'ok' and r.get('form'): uni[r['id']] = r
stores = {}
for s in a.store:
    w, d = s.split('=', 1); adm = {}
    for l in open(pathlib.Path(d) / 'admissions.jsonl', encoding='utf-8'):
        x = json.loads(l); adm[x['instance_id']] = x
    ev = {json.loads(l)['instance_id'] for l in open(pathlib.Path(d) / 'evictions.jsonl', encoding='utf-8')}
    stores[w] = (adm, ev)
import csv
PEND = {r['批次'] for r in csv.DictReader(open(a.names, encoding='utf-8'), delimiter='\t') if r['来源档'] == '待查'}
def pend(rec): return any(x in PEND or (re.match(r'^evt_(.+)_\d+$', x) and re.match(r'^evt_(.+)_\d+$', x).group(1) in PEND) for x in __import__('open_guji_cv.eval.gold_origin', fromlist=['source_values']).source_values(rec))
rep = []; out = collections.Counter(); models = []
for book in ('96mid1ogzk', '988g3f0wsu', '995ejelvk0'):
    for vd in sorted((root / book).iterdir()):
        p = vd / 'cells.jsonl.gz'
        if not p.is_file(): continue
        rows = [json.loads(x) for x in gzip.open(p, 'rt', encoding='utf-8')]
        for r in rows:
            lb = r.get('label')
            if not (lb and lb.get('gold')): continue
            src = lb.get('src') or ''
            if src.startswith('unified.jsonl'):
                u = uni.get(r['id'])
                v = classify(u, mb) if u else 'unknown'
                how = 'unified'
                if v == 'human' and u and pend(u): out[(book, vd.name, 'pending', '待查批次')] += 1
            else:
                adm, ev = stores[book]; vol = re.sub(r'\D', '', vd.name)
                cands = [f'v2:{vd.name}:{r["id"].split(":",1)[1]}', f'v2:vol{int(vol):02d}:{r["id"].split(":",1)[1]}', f'v2:{vol}:{r["id"].split(":",1)[1]}']
                x = next((adm[c] for c in cands if c in adm), None); iid = next((c for c in cands if c in adm), None)
                v = 'unknown'; how = 'admission'
                if x and iid not in ev and x['char'] == lb.get('gold_char'):
                    e = json.loads(x['evidence']) if isinstance(x['evidence'], str) else (x['evidence'] or {})
                    rec = {k: e[k] for k in ('batch', 'event') if e.get(k)}
                    v = classify(rec, mb) if rec else 'unknown'
                    if v == 'human' and rec and pend(rec): out[(book, vd.name, 'pending', '待查批次')] += 1
            lb['gold_src'] = v; out[(book, vd.name, how, v)] += 1
            if v == 'model': models.append((book, vd.name, r['id'], lb.get('gold_char'), src))
        with gzip.open(p, 'wt', encoding='utf-8') as f: f.write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
for k, v in sorted(out.items()): print(k, v)
with open(root / 'gold_src_model_cells.tsv', 'w', encoding='utf-8') as f:
    f.write('book\tvol\tid\tgold_char\tsrc\n'); [f.write('\t'.join(map(str, m)) + '\n') for m in models]
