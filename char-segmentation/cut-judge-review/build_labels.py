"""脉经判官挪线人审结果 → dataset cut-judge-review 标注行。
label: ok＝新线（判官挪的）对；old＝旧线对；fix＝都不对，用 Sheldon 拖的折线。
折线两套坐标：poly_col（列图 x 从 content_x[0] 起算、y 列图）和 poly_page（原图，经相邻两格角点仿射）。"""
import json, glob, os, sys, hashlib
import numpy as np
R = '/root/.guji-data/bench-cache/work/cut-2d/99k3i35yww/'
A = R + '20261201-100810-A/pred/ws'; B = R + '20261201-101756-B/pred/ws'
RES = '/tmp/claude-0/-home-user/af3477f7-6de8-5326-b797-6ae775c7a102/scratchpad/mjbn-res/review_cutcheck/'
OUT = sys.argv[1]
def fit(cells):
    Aa, Bb = [], []
    for c in cells:
        cq = [(c['x0'], c['y0']), (c['x1'], c['y0']), (c['x1'], c['y1']), (c['x0'], c['y1'])]
        qs = sorted(c['quad_page'], key=lambda p: (round(p[1]), p[0])); cs_ = sorted(cq, key=lambda p: (p[1], -p[0]))
        for (u, v), (X, Y) in zip(cs_, qs): Aa.append([u, v, 1]); Bb.append([X, Y])
    M, *_ = np.linalg.lstsq(np.array(Aa, float), np.array(Bb, float), rcond=None); return M
def ys_of(cell, n, y1):
    sb = cell.get('seam_bottom')
    if not sb: return np.full(n, float(y1))
    if isinstance(sb, dict):
        pts = sb['runs']; yy = []
        for k, (x, y) in enumerate(pts):
            nx = pts[k + 1][0] if k + 1 < len(pts) else sb['n']; yy += [y] * (nx - x)
        return np.array((yy + [yy[-1]] * sb['n'])[:sb['n']], float)
    return np.array(sb, float)
def rdp(P, eps):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; ab = b - a; n = np.hypot(*ab) or 1
    d = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / n; i = int(np.argmax(d))
    return np.vstack([rdp(P[:i + 1], eps)[:-1], rdp(P[i:], eps)]) if d[i] > eps else np.vstack([a, b])
def col_of(ws, pg, col):
    j = json.load(open(f'{ws}/products/1/row_segment/p{pg:04d}.json'))
    return [c for c in j['cells']['columns'] if c['col'] == col][0]
items = {json.loads(l)['id']: json.loads(l) for l in open('/home/user/work/poly/mjbn/items.jsonl')}
rows = []
for f in sorted(glob.glob(RES + 'i_*.json')):
    r = json.load(open(f)); cid = r['id']; _, vol, pg, col, k = cid.split(':'); pg, col, s = int(pg), int(col), int(k[1:])
    cb = col_of(B, pg, col); ca = col_of(A, pg, col)
    lab = {'ok': 'ok', 'bad': 'old', 'fix': 'fix'}[r['label']]
    src = ca if lab == 'old' else cb
    body = sorted([c for c in src['cells'] if c['kind'] != 'blank'], key=lambda c: c['y0'])
    cells = {c['slot']: c for c in src['cells'] if c['kind'] == 'char'}
    ac = {c['slot']: c for c in ca['cells'] if c['kind'] == 'char'}
    up = cells.get(s) or ac[s]; dn = cells.get(s + 1) or ac[s + 1]; M = fit([up, dn])
    x0 = int(round(src['content_x'][0]))
    if lab == 'fix':   # Sheldon 拖的折线：图内坐标 → 列图（y 加裁剪起点）
        poly = np.array(r['poly'], float)
        # 裁剪起点 y0＝旧线 min−0.9 period 之类，反推：旧线（绿）在图里已烧入，直接用 A 线 y 与图内 y 差无法得；改取 items 重算
        from_o = json.loads(open('/home/user/work/poly/mjbn/y0.json').read())[cid]
        pc = np.c_[poly[:, 0], poly[:, 1] + from_o]
    else:
        n = max(2, int(round(src['content_x'][1])) - x0)
        y = ys_of(up, n, up['y1']); xs = np.arange(len(y)) + x0
        pc = np.c_[xs, y]
    pc = pc[np.argsort(-pc[:, 0])]; pc = rdp(pc, 1.0)
    pp = np.c_[pc, np.ones(len(pc))] @ M
    rows.append(dict(key=f'maijing:1:{pg}:{col}', k=s + 1 if False else s, book='maijing', vol='1', page=pg, col=col, slot=s,
                     label=lab, kind=items[cid]['note'].split('｜')[0], poly_col=[[round(float(a), 1), round(float(b), 1)] for a, b in pc],
                     poly_page=[[round(float(a), 1), round(float(b), 1)] for a, b in pp[:, :2]], note=items[cid]['note']))
os.makedirs(OUT, exist_ok=True)
with open(OUT + '/labels.jsonl', 'w') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
import collections; print(len(rows), collections.Counter(r['label'] for r in rows))
