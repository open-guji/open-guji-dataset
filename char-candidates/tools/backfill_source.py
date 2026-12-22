"""给 char-candidates/items.jsonl 补 source_events，并出 source_audit.tsv（CV3，2026-12-22）。
只补来源，不改 expected/label_origin/行数。数据来自各书字形库 admissions（evidence.event/batch）与 evictions，
需先 guji db pull 到本机。用法: python backfill_source.py --store 书id=<glyph_store目录> ... [--write]
档位：真人／真人·第③类／模型／模型档·匿名提交／不明（含查不到、字不一致、已撤库）。"""
import argparse, csv, json, re, collections, pathlib
HERE = pathlib.Path(__file__).resolve().parent.parent
BATCHES = HERE.parent / 'human-review/model-batches/v1/batches.tsv'
CENSUS = pathlib.Path('/home/user/ai-team/domain/GM/GM2/human-census-1222/level=human但非用户本人点-批次清单.tsv')
HUMAN_OVERRIDE = {'H-vol01-user-1020', 'SJ-3a-1130', 'SJ-unrec-1130', 'ZM-sheldon-pages-20261202', 'ZM-sheldon-pages-20261202b',
                  'zm-human-gongguan-20261201', 'zm-human-bc22-20261203', 'H-newchar-1201-f8', 'ZM-sheldon-8wyu8Vzu-1203'}
EVT = re.compile(r'^evt_(.+)_\d+$')

def census():
    m = {}
    for r in csv.DictReader(open(CENSUS, encoding='utf-8'), delimiter='\t'):
        m[(r['ws'], r['批次'])] = (r['来源档'], r['提交人'])
    return m

NAMES = {}
for _r in csv.DictReader(open(BATCHES, encoding='utf-8'), delimiter='\t'): NAMES[_r['批次']] = _r['来源档']

def tier(ws, batch, cen):
    """档位按 GM2 名单 v1（human-review/model-batches/v1/batches.tsv）：模型／待查批次；其余真人（第③类单标）。"""
    if not batch: return '不明'
    if batch in HUMAN_OVERRIDE: return '真人'
    n = NAMES.get(batch)
    if n == '模型': return '模型'
    if n == '待查': return '待查批次'
    k = cen.get((ws, batch))
    return '真人·第③类' if k and k[0] == '不明' else '真人'

def load_store(d):
    adm, ev = {}, set()
    for l in open(pathlib.Path(d) / 'admissions.jsonl', encoding='utf-8'):
        r = json.loads(l); adm[r['instance_id']] = r
    p = pathlib.Path(d) / 'evictions.jsonl'
    if p.exists():
        for l in open(p, encoding='utf-8'): ev.add(json.loads(l)['instance_id'])
    return adm, ev

def inst_ids(it):
    """items 行 → 库实例号候选（册号写法因书而异）"""
    v = re.sub(r'\D', '', it['vol']); c = it['cell']
    return [f'v2:{v}:{c}', f'v2:vol{int(v):02d}:{c}', f'v2:{int(v):03d}:{c}', f'v2:{int(v):02d}:{c}']

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--store', action='append', required=True); ap.add_argument('--write', action='store_true')
    a = ap.parse_args(); cen = census()
    stores = {s.split('=', 1)[0]: load_store(s.split('=', 1)[1]) for s in a.store}
    f = HERE / 'items.jsonl'; rows = [json.loads(l) for l in open(f, encoding='utf-8')]
    aud = []; cnt = collections.Counter()
    for it in rows:
        ws = it['book']; got = None
        for e in it.get('source_events') or []:
            m = EVT.match(e)
            if m: got = (m.group(1), e, 'item')
        if ws in stores:
            adm, evi = stores[ws]
            for i in inst_ids(it):
                r = adm.get(i)
                if not r: continue
                evd = json.loads(r['evidence']) if isinstance(r['evidence'], str) else (r['evidence'] or {})
                b, e = evd.get('batch'), evd.get('event')
                if got is None and (b or e):
                    got = (b or (EVT.match(e).group(1) if e and EVT.match(e) else None), e, 'admission')
                ok = r['char'] == it['expected'].get('char')
                st = '已撤库' if i in evi else ('字不一致' if not ok else 'ok')
                aud.append((it['id'], ws, it['layer'], i, got[0] if got else '', got[1] if got else '', got[2] if got else '', r['char'], it['expected'].get('char'), st))
                break
            else:
                aud.append((it['id'], ws, it['layer'], '', got[0] if got else '', got[1] if got else '', got[2] if got else '', '', it['expected'].get('char'), '库里查不到'))
        else:
            aud.append((it['id'], ws, it['layer'], '', got[0] if got else '', got[1] if got else '', got[2] if got else '', '', it['expected'].get('char'), '未拉库'))
        row = aud[-1]; st = row[9]; b = row[4]
        t = tier(ws, b, cen) if st in ('ok',) or (st in ('未拉库', '库里查不到') and b and row[6] == 'item') else '不明'
        if st in ('库里查不到', '未拉库') and t != '不明': t += '(字未核)'
        aud[-1] = row + (t,)
        cnt[(it['book_title'], it['layer'], t)] += 1
        if got and st in ('ok', '未拉库', '库里查不到') and not it.get('source_events'):
            if got[1]: it['source_events'] = [got[1]]
            elif got[0]: it['batch'] = got[0]
    with open(HERE / 'source_audit.tsv', 'w', encoding='utf-8') as o:
        o.write('id\tbook\tlayer\tinstance\tbatch\tevent\tfrom\tadmitted_char\texpected_char\tstatus\ttier\n')
        for r in aud: o.write('\t'.join(map(str, r)) + '\n')
    for k, v in sorted(cnt.items()): print(k, v)
    if a.write:
        with open(f, 'w', encoding='utf-8') as o:
            for r in rows: o.write(json.dumps(r, ensure_ascii=False) + '\n')
main()
