"""人钉列挖真实错格：python mine.py <ws id> <短名> → mined/<短名>.jsonl
A 臂（带钉）人钉列的字框当金标，B 臂（去钉，自动切）同一列的字框逐格按墨量比：
  f＝格里落在别的金标格（不在自己那格）里的墨 / 格里的墨；t＝自己那格的墨没进这格的比例。"""
import json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/work/suspect'); sys.path.insert(0, '/home/user/work/pinmine')
import cq
sys.path.insert(0, '/home/user/open-guji-cv'); sys.path.insert(0, '/home/user/open-guji-cv/scripts'); sys.path.insert(0, '/home/user/work/coljudge')
from scan_seam import outside_mask
from suspect import features, page_thr, tl
ws, name = sys.argv[1:3]
import os
GOLD = os.environ.get('GOLD', 'pack')   # 金标取哪份：pack＝现行主包（钉子在对得上的列图上套的）；A＝本机带钉重跑（列图几何变了钉子会错位）
OVMAX = float(os.environ.get('OVMAX', '0.30')); BAD_F = float(os.environ.get('BAD_F', '0.3')); BAD_T = float(os.environ.get('BAD_T', '0.4'))
R = Path('/home/user/work/pinmine'); IMG = Path(f'/home/user/gdata/bench-cache/books/{ws}/data_full')
pins = json.load(open(os.environ['PINS'])) if os.environ.get('PINS') else json.load(open(R / 'pins.json'))[ws]   # PINS＝{册: {页: [列]}}（脉经：测试页上的人钉列只进评测集）
VOLPAD = int(os.environ.get('VOLPAD', '0'))   # 原图目录的册号补零位数（脉经 data_full/01）
(R / 'mined2').mkdir(exist_ok=True); out = open(R / 'mined2' / f'{name}.jsonl', 'w'); st = {'cols': 0, 'nopin_flag': 0, 'remap': 0, 'cells': 0, 'bad': 0, 'clean': 0, 'amb': 0, 'cols_bad': 0, 'miss': 0}

def chars(p, W, H):
    d = json.load(open(p))['char_index']; o = {}
    for col in d['columns']:
        cs = [c for c in col.get('chars') or [] if c.get('cell_type') == 'char' and c.get('bbox_page')]
        bx = [tl(c['bbox_page'], W) for c in cs]
        bx = [(max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3])) for b in bx]
        o[col['col']] = [(c, b) for c, b in zip(cs, bx) if b[2] - b[0] >= 4 and b[3] - b[1] >= 4]
    return o

for vol, pg in sorted(pins.items()):
    for page, cols in sorted(pg.items(), key=lambda x: int(x[0])):
        page = int(page); a_cs = R / GOLD / ws / vol / 'cell_shrink' / f'p{page:04d}.json'; b_cs = R / 'B' / ws / vol / 'cell_shrink' / f'p{page:04d}.json'
        ip = IMG / (os.environ.get('VOLPFX','') + (vol.zfill(VOLPAD) if VOLPAD else vol)) / f'{page}.png'
        if not (a_cs.exists() and b_cs.exists() and ip.exists()): st['miss'] += 1; continue
        g = np.asarray(Image.open(ip).convert('L')); H, W = g.shape; thr = page_thr(g)
        lev = cq.page_levels(g); gc = cq.clean_page(g, thr, lev[0]); B = gc < thr
        import cv2
        _, cc, stt, _ = cv2.connectedComponentsWithStats(B.astype(np.uint8), connectivity=8); AR = stt[:, 4][cc]; AR[cc == 0] = 0   # 每个像素所在连通块的面积
        B0 = B
        ars = json.load(open(R / GOLD / ws / vol / 'row_segment' / f'p{page:04d}.json'))['cells']
        brs = json.load(open(R / 'B' / ws / vol / 'row_segment' / f'p{page:04d}.json'))['cells']
        aflag = {c['col']: c.get('flags') or [] for c in ars['columns']}
        per = {c['col']: c.get('period') or brs.get('period') for c in brs['columns']}
        A = chars(a_cs, W, H); Bc = chars(b_cs, W, H)
        for col in cols:
            fl = aflag.get(col, [])
            if not any(x.startswith('manual_cells') for x in fl): st['nopin_flag'] += 1; continue
            if any(x.startswith('manual_cells_remapped') for x in fl): st['remap'] += 1; continue
            G = [b for _, b in A.get(col, [])]
            if not G: st['miss'] += 1; continue
            gx = (min(b[0] for b in G), max(b[2] for b in G))        # 去钉那份按 x 重叠找同一列（两份的列号可能不同）
            def _xo(cs_):
                if not cs_: return 0.0
                px = (min(b[0] for _, b in cs_), max(b[2] for _, b in cs_)); return max(0, min(gx[1], px[1]) - max(gx[0], px[0])) / max(1, max(gx[1], px[1]) - min(gx[0], px[0]))
            pcol = max(Bc, key=lambda c_: _xo(Bc[c_]), default=None)
            if pcol is None or _xo(Bc[pcol]) < 0.6: st['miss'] += 1; continue
            if pcol != col: st['colshift'] = st.get('colshift', 0) + 1
            P = Bc[pcol]
            wg = float(np.median([b[2] - b[0] for b in G])); B = B0 & (AR >= max(12, 0.004 * wg * wg))   # 去污点碎墨：人钉框是松的，碎墨会把缺墨比抬高
            st['cols'] += 1; lab = np.zeros((H, W), np.int16); cntm = np.zeros((H, W), np.uint8)
            for i, b in enumerate(G):
                lab[b[1]:b[3], b[0]:b[2]] = i + 1; cntm[b[1]:b[3], b[0]:b[2]] += 1
            lab[cntm > 1] = -1                                       # 金标框互相重叠处两边都不算
            gcut = float(np.mean([(B[min(H - 1, b[1] + 1), b[0]:b[2]].sum() + B[max(0, b[3] - 2), b[0]:b[2]].sum()) / (2.0 * max(1, b[2] - b[0])) for b in G]))   # 人钉框上下沿压着墨的比例：钉歪了的列这个值高
            ov = float((cntm > 1).sum()) / max(1, int((cntm > 0).sum()))
            if ov > OVMAX: st['dense'] = st.get('dense', 0) + 1; st['cols'] -= 1; continue   # 人钉框大片互相重叠（职名页密排小字）：墨量比不出来，不要
            pm = np.zeros((H, W), np.int16)                          # 每个像素落在哪个自动切的字块里（带折线的格按折线抠掉缝另一侧）
            rcs = {(x['slot'], x.get('sub') or None): x for cc_ in brs['columns'] if cc_['col'] == pcol for x in cc_['cells']}
            INS = []
            for i, (c_, b) in enumerate(P):
                m_ = outside_mask(c_, rcs.get((c_['slot'], c_.get('sub') or None)) or {}, b)
                ins = np.ones((b[3] - b[1], b[2] - b[0]), bool) if m_ is None else ~m_
                INS.append(ins); pm[b[1]:b[3], b[0]:b[2]][ins] = i + 1
            gink = [int((B[b[1]:b[3], b[0]:b[2]] & (lab[b[1]:b[3], b[0]:b[2]] == i + 1)).sum()) for i, b in enumerate(G)]
            bx = [b for _, b in P]; anybad = False
            for i, (c, b) in enumerate(P):
                sl = (slice(b[1], b[3]), slice(b[0], b[2])); ink = B[sl] & INS[i]; n = int(ink.sum()); erased = int((B[sl] & ~INS[i]).sum())
                if n < 12: continue
                ids, cnt = np.unique(lab[sl][ink], return_counts=True); d = dict(zip(ids.tolist(), cnt.tolist()))
                own = max((k for k in d if k > 0), key=lambda k: d[k], default=0)
                merge = split = False; fout = d.get(0, 0) / n
                if own == 0: f_, t_ = 1.0, 0.0                       # 整格在金标格外（多切出来的框）
                else:
                    f_ = sum(v for k, v in d.items() if k > 0 and k != own) / n
                    gb = G[own - 1]; gs = (slice(gb[1], gb[3]), slice(gb[0], gb[2]))
                    gin = B[gs] & (lab[gs] == own); inp = np.zeros((H, W), bool); inp[sl] = INS[i]; inp = inp[gs]
                    mine_cc = np.unique(cc[gs][gin & inp])           # 这格里的字所在的连通块
                    lost = gin & ~inp & (np.isin(cc[gs], mine_cc) | ((pm[gs] > 0) & (pm[gs] != i + 1)))   # 被框边截掉的笔画＋分到别的框里的墨
                    t_ = float(lost.sum()) / max(1, int((gin & inp).sum()) + int(lost.sum()))
                    merge = sum(1 for k, v in d.items() if k > 0 and v >= 0.6 * max(1, gink[k - 1]) and gink[k - 1] >= 12) >= 2   # 一格吞了两个金标格各六成以上的墨
                    pid, pc = np.unique(pm[gs][gin], return_counts=True)
                    split = sum(1 for q, v in zip(pid.tolist(), pc.tolist()) if q > 0 and v >= 0.25 * max(1, gink[own - 1])) >= 2   # 自己那格的墨被两个框各分走四分之一以上
                kind = 'bad' if (merge or split or f_ >= BAD_F or t_ >= BAD_T) else 'clean' if (f_ < 0.02 and t_ < 0.06 and fout < 0.05) else 'amb'
                st[kind] += 1; st['cells'] += 1; anybad |= kind == 'bad'
                ft = features(g, b, bx, i, per.get(pcol), thr)
                out.write(json.dumps({'ws': ws, 'vol': vol, 'page': page, 'col': pcol, 'gcol': col, 'slot': c['slot'], 'sub': c.get('sub'), 'box': list(b), 'f': ft,
                                      'pf': round(f_, 3), 'pt': round(t_, 3), 'pk': kind, 'own': own, 'mg': int(merge), 'sp': int(split), 'fout': round(fout, 3), 'ov': round(ov, 3), 'gcut': round(gcut, 3), 'ng': len(G), 'np': len(P), 'erased': erased}, ensure_ascii=False) + '\n')
            st['cols_bad'] += anybad
print(name, st)
