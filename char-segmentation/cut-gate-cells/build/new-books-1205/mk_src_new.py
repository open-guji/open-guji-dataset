"""python mk_src_new.py <short> <book_id> <mined jsonl> <verdict json {"exclude":[tile 序号…],"extra_kinds":{序号:[kind]}}> <B 臂根> <img 根> <out sources.json> <split eval|train> <来源说明>
新书（汉书、殿本、朱楓林集）的人钉列挖格 → freeze.py 的 sources.json。tile 序号＝sheet2.py 里 pk=bad 的出现顺序。"""
import json, sys, collections
short, bid, mf, vf, Broot, imgroot, out, split, srcnote = sys.argv[1:10]
rows = [json.loads(l) for l in open(mf, encoding='utf-8')]
v = json.load(open(vf)); excl = set(v.get('exclude', [])); xk = {int(k): x for k, x in v.get('extra_kinds', {}).items()}
groups = collections.defaultdict(list); bi = -1; nb = 0
for r in rows:
    if r['pk'] == 'bad':
        bi += 1
        if bi in excl: continue
    elif r['pk'] != 'clean': continue
    kinds = [n for n, on in (('merge', r['mg']), ('split', r['sp']), ('foreign', r['pf'] >= 0.3), ('trunc', r['pt'] >= 0.4)) if on] if r['pk'] == 'bad' else []
    if r['pk'] == 'bad': kinds += [k for k in xk.get(bi, []) if k not in kinds]; nb += 1
    groups[r['vol']].append({'page': r['page'], 'col': r['col'], 'slot': r['slot'], 'sub': r.get('sub'), 'box': r['box'],
        'label': 'bad' if r['pk'] == 'bad' else 'ok', 'tier': 'pin', 'split': split, 'source': 'pinmine-' + short + '-1205',
        'kinds': kinds, 'foreign_frac': r['pf'], 'trunc_frac': r['pt'], **({'reviewed': 'cv2-1x-1205'} if r['pk'] == 'bad' else {})})
srcs = [{'short': short, 'book_id': bid, 'vol': vol, 'prod': f'{Broot}/{vol}', 'img': f'{imgroot}/{vol}', 'src': srcnote, 'labels': ls} for vol, ls in sorted(groups.items())]
json.dump(srcs, open(out, 'w'), ensure_ascii=False)
print(short, {s['vol']: len(s['labels']) for s in srcs}, 'bad', nb)
