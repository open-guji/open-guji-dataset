"""汉书(02,26)、朱楓林集(1) 定字测试集抽样：按风险分层，只取没被 cut_gate 旗的列。"""
import json, glob, re, os, random, sys, collections
import cv2
CTX = set('日曰己已巳')
BOOKS = {
 'hanshu': dict(bid='988g89tszv', ws='/home/user/guji-workspace/988g89tszv-han-shu-wen-yuan-ge',
                packs={'02': ('/home/user/scratch/hs/02', 'seed_admit', '02'), '26': ('/home/user/scratch/hs/26', 'seed_admit', '26')}),
 'mbj': dict(bid='98y6h42f41', ws='/home/user/guji-workspace/98y6h42f41-zhu-feng-lin-ji',
             packs={'1': ('/home/user/scratch/mb/1', 'char_decide', '01')}),
}
def slotkey(cid):
    p = cid.split(':'); m = re.fullmatch(r'(-?\d+)([ab]?)', p[3]); return (int(p[1]), int(p[2]), int(m.group(1)), m.group(2))
def load_pack(root, step):
    cells = {}; seq = []
    flagged = set()
    for f in sorted(glob.glob(f'{root}/{step}/p*.json')):
        d = json.load(open(f)); d = d.get(step) or d.get('seed_admit') or d
        for col in d['columns']:
            for c in col['chars']:
                cells[c['id']] = c; seq.append(c['id'])
    for f in sorted(glob.glob(f'{root}/cut_gate/p*.json')):
        d = json.load(open(f))['gate_manifest']; page = int(re.search(r'p(\d+)', f).group(1))
        for col in d['columns']:
            fl = [x for x in col.get('flags', []) if not x.startswith('frame_residue')]
            if (not col.get('admitted', True)) or col.get('reject') or fl:
                flagged.add((page, col['col']))
    seq.sort(key=slotkey)
    return cells, seq, flagged
def bboxes(root, page):
    d = json.load(open(f'{root}/cell_shrink/p{page:04d}.json'))['char_index']; m = {}
    for col in (d.get('columns') or []) + (d.get('alt_columns') or []):
        for ch in col['chars']: m.setdefault(ch['id'], ch.get('bbox_page'))
    return m
def main(book, per, seed=20261130):
    B = BOOKS[book]; rnd = random.Random(seed)
    gold_keys = set()
    if book == 'mbj':
        for l in open('/home/user/open-guji-dataset/decide-bench/book-human/98y6h42f41/items.jsonl'):
            k = json.loads(l)['anchor'].get('key_at_label')
            if k: gold_keys.add(k.lstrip('0') if False else re.sub(r'^0+', '', k))
    pool = []
    for vol, (root, step, wsvol) in B['packs'].items():
        cells, seq, flagged = load_pack(root, step)
        idx = {c: i for i, c in enumerate(seq)}
        for cid, c in cells.items():
            if not c.get('char'): continue
            if 'excluded' in (c.get('doubts') or []) or c.get('channel') in ('human','iron'): continue
            pg, col = int(cid.split(':')[1]), int(cid.split(':')[2])
            if (pg, col) in flagged: continue
            if cid in gold_keys or ('0'+cid) in gold_keys: continue
            ev = c.get('evidence') or {}
            cov = ev.get('cov') or 0
            if c['char'] in CTX: st = 'C文意'
            elif not c.get('admit'): st = 'R待审'
            elif c.get('channel') == 'match_ref': st = 'M常规放行'
            else: st = 'X非常规放行:' + str(c.get('channel'))
            i = idx[cid]
            pool.append(dict(vol=vol, wsvol=wsvol, root=root, id=cid, page=pg, char=c['char'], admit=bool(c.get('admit')), channel=c.get('channel'),
                             doubts=c.get('doubts') or [], cov=cov, stratum=st, ref=(ev.get('vis_ctx') or {}).get('ref'),
                             left=''.join(cells[x].get('char') or '□' for x in seq[max(0, i-12):i]),
                             right=''.join(cells[x].get('char') or '□' for x in seq[i+1:i+13])))
    by = collections.defaultdict(list)
    for p in pool: by[p['stratum']].append(p)
    print(book, {k: len(v) for k, v in by.items()})
    pick = []
    def take(lst, n, key=None):
        lst = list(lst); rnd.shuffle(lst)
        if key: lst.sort(key=key)
        return lst[:n]
    # 文意：日曰己已巳，按字均匀
    cc = by['C文意']; cb = collections.defaultdict(list)
    for p in cc: cb[p['char']].append(p)
    nC = int(per*0.2)
    order = sorted(cb, key=lambda ch: -len(cb[ch]))
    got = []
    while len(got) < nC and any(cb.values()):
        for ch in order:
            if cb[ch] and len(got) < nC: got.append(cb[ch].pop(rnd.randrange(len(cb[ch]))))
    pick += got
    # 待审：按 doubts 首项分散
    R = by['R待审']; rb = collections.defaultdict(list)
    for p in R: rb[(p['doubts'] or ['-'])[0][:6]].append(p)
    got = []
    keys = sorted(rb, key=lambda k: -len(rb[k]))
    while len(got) < int(per*0.3) and any(rb.values()):
        for k in keys:
            if rb[k] and len(got) < int(per*0.3): got.append(rb[k].pop(rnd.randrange(len(rb[k]))))
    pick += got
    # 非常规放行：按渠道分散
    X = [p for k in by if k.startswith('X') for p in by[k]]; xb = collections.defaultdict(list)
    for p in X: xb[p['channel']].append(p)
    got = []; keys = sorted(xb, key=lambda k: -len(xb[k]))
    while len(got) < int(per*0.3) and any(xb.values()):
        for k in keys:
            if xb[k] and len(got) < int(per*0.3): got.append(xb[k].pop(rnd.randrange(len(xb[k]))))
    pick += got
    # 常规放行：一半取 cov 最低，一半随机
    M = by['M常规放行']; nM = per - len(pick)
    low = sorted(M, key=lambda p: p['cov'])[:max(40, nM*4)]
    a = take(low, nM//2); ids = {p['id'] for p in a}
    b = take([p for p in M if p['id'] not in ids], nM - len(a))
    for p in a: p['stratum'] = 'M常规放行·低cov'
    pick += a + b
    print(book, 'picked', len(pick), collections.Counter(p['stratum'] for p in pick))
    return pick
if __name__ == '__main__':
    book = sys.argv[1]; per = int(sys.argv[2])
    pick = main(book, per)
    out = f'/home/user/work/dsample/{book}'; os.makedirs(out + '/crops', exist_ok=True)
    meta = []
    for p in pick:
        root = p['root']; ws = BOOKS[book]['ws']
        bb = bboxes(root, p['page']).get(p['id'])
        img = cv2.imread(f"{ws}/data_full/{p['wsvol']}/{p['page']}.png", 0)
        if bb is None or img is None: print('skip', p['id']); continue
        W = img.shape[1]; x0, x1 = W - max(bb[0], bb[2]), W - min(bb[0], bb[2]); y0, y1 = bb[1], bb[3]
        py = (y1-y0)*.06; px = (x1-x0)*.06
        crop = img[max(0, int(y0-py)):int(y1+py), max(0, int(x0-px)):int(x1+px)]
        h = 96; crop = cv2.resize(crop, (max(8, round(crop.shape[1]*h/crop.shape[0])), h), interpolation=cv2.INTER_AREA)
        path = f"{out}/crops/{p['id'].replace(':','_')}.png"; cv2.imwrite(path, crop)
        p['bbox_page'] = bb; p['img'] = path; p['book'] = book; meta.append({k: v for k, v in p.items() if k != 'root'})
    json.dump(meta, open(f'{out}/cards_meta.json', 'w'), ensure_ascii=False, indent=0)
    print('written', len(meta))
