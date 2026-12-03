"""QTW 四类漏检例 → 对到格。去钉重切（pinmine B，dev 12-01）当预测，现行主包人钉框当金标。python label4.py > four_cells.jsonl"""
import csv, json, sys, os, collections
import numpy as np, cv2
R = '/home/user/work/pinmine'; WS = '995ejelvk0'; IMG = f'/home/user/gdata/bench-cache/books/{WS}/data_full'
rows = list(csv.reader(open('/home/user/ai-team/domain/CV/QTW/切分四类漏检例-1202/四类例.tsv', encoding='utf-8'), delimiter='\t'))[1:]
def tl(b, W): return [W - 1 - b[2], b[1], W - 1 - b[0], b[3]]
def chars(p, W):
    d = json.load(open(p))['char_index']; o = {}
    for col in d['columns']:
        o[col['col']] = [(c, tl(c['bbox_page'], W)) for c in col.get('chars') or [] if c.get('cell_type') == 'char' and c.get('bbox_page')]
    return o
def inter(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1]); return max(0, w) * max(0, h)
def area(a): return max(1, (a[2] - a[0]) * (a[3] - a[1]))
st = collections.Counter(); out = []
for k, key, date, why in rows:
    vol, page, col = key.split(':'); page = int(page); col = int(col); k = k.replace('附：', '').replace('（人定格）', '')
    a = f'{R}/pack/{WS}/{vol}/cell_shrink/p{page:04d}.json'; b = f'{R}/B/{WS}/{vol}/cell_shrink/p{page:04d}.json'; ip = f'{IMG}/{vol}/{page}.png'
    st[k, '列'] += 1
    if not (os.path.exists(a) and os.path.exists(b) and os.path.exists(ip)): st[k, '缺产物'] += 1; continue
    g = cv2.imread(ip, 0); H, W = g.shape; ink = g < 128
    A = chars(a, W); B = chars(b, W); G = A.get(col) or []
    if not G: st[k, '金标无此列'] += 1; continue
    gx = (min(x[1][0] for x in G), max(x[1][2] for x in G))
    def xo(cs):
        if not cs: return 0
        px = (min(x[1][0] for x in cs), max(x[1][2] for x in cs)); return max(0, min(gx[1], px[1]) - max(gx[0], px[0])) / max(1, max(gx[1], px[1]) - min(gx[0], px[0]))
    pc = max(B, key=lambda c: xo(B[c]), default=None)
    if pc is None or xo(B[pc]) < 0.6: st[k, '预测无此列'] += 1; continue
    P = B[pc]; st[k, '有产物'] += 1
    per = float(np.median([x[1][3] - x[1][1] for x in G if not x[0].get('sub')] or [200]))
    found = []
    for c, bx in P:
        cov = sum(inter(bx, gb) for _, gb in G) / area(bx)          # 这格有多少落在金标格里
        x0, y0, x1, y1 = [int(round(v)) for v in bx]; a_ = ink[max(0, y0):y1 + 1, max(0, x0):x1 + 1]; inkf = float(a_.mean()) if a_.size else 0
        tag = None
        if cov < 0.25: tag = 'blank'                                 # 金标那里没有格：空白／噪点／框线被记成字
        if c.get('sub'):
            full = [gb for gc, gb in G if not gc.get('sub') and inter(bx, gb) / area(bx) > 0.6]
            if full: tag = 'fake_pair'                               # 预测是半格，金标是整格：整字劈成左右
        else:
            subs = [gb for gc, gb in G if gc.get('sub') and inter(bx, gb) / area(bx) > 0.3]
            if len(subs) >= 2: tag = 'pair_merged'                   # 预测是整格，金标是并排两个半格
        if tag: found.append({'key': f'qtw:{vol}:{page}:{pc}:{c["slot"]}{c.get("sub") or ""}', 'vol': vol, 'page': page, 'col': pc, 'slot': c['slot'], 'sub': c.get('sub'),
                              'box': [x0, y0, x1, y1], 'tag': tag, 'cls': k, 'cov': round(cov, 2), 'ink': round(inkf, 4), 'h': round((y1 - y0) / per, 2), 'why': why[:60]})
    st[k, '复现（有对应类型的格）'] += bool([f for f in found if (k, f['tag']) in (('空白格记成字', 'blank'), ('整字劈成左右小注', 'fake_pair'), ('并排小注挤成整格', 'pair_merged'))])
    out += found
    print(k, key, 'pred格', len(P), '金标格', len(G), [(f['slot'], f['sub'], f['tag'], f['cov'], f['ink'], f['h']) for f in found], '|', why[:50], file=sys.stderr)
for o in out: print(json.dumps(o, ensure_ascii=False))
for (k, s), n in sorted(st.items()): print(k, s, n, file=sys.stderr)
