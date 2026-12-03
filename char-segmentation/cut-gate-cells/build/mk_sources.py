"""把各来源的人判结果拼成 freeze.py 要的 sources.json（0.1.0 用到的本机路径写在下面，换机器要改）：
python mk_sources.py <cut-foreign/items.jsonl> <pinmine 根> <out sources.json>

- human：cut-foreign 评测份（tune／blind）里 major 有定论、没标 stale 的格。标签＝Sheldon 在人审页上点的（只算大错）。
- pin：人钉列去钉重切、对人钉框逐格比墨量得到的错格／干净格（pinmine `mined2`）。真值来自人钉的框，不是人逐格点的；
  人钉留出册（训练字框质量模型时没用过）记 split=eval，其余册记 train（模型训练见过这些册，规则旗不受影响）。
"""
import json, sys
from collections import defaultdict

SRC = '/home/user/work/gatebench/src'
HUMAN = {('shiji', '42'): ('988g3f0wsu', f'{SRC}/shiji/42', f'{SRC}/shiji/42/img',
                           'cv dev 4fec33d 不带人钉的自动切分（cut-2e-frame 20261130-094806，第一步取包 cv0.7.112-c11-g30-m2-k27-g30-a5）'),
         ('qtw', '053'): ('995ejelvk0', f'{SRC}/qtw/053', f'{SRC}/qtw/053/img',
                          'cv dev 4fec33d 不带人钉的自动切分（cut-2e-frame 20261130-100234，第一步取包 cv0.9.4-c80-g-350dd9-k13-qtw053-ms7-a3）'),
         ('maijing', '2'): ('99k3i35yww', '/home/user/mj2/prod/2', '/home/user/mj2/img', '脉经册 2 产物包（2026-11-30 的 main 指针包，rev 3）')}
PIN = {'sj': ('shiji', '988g3f0wsu', {'32', '21', '29', '28', '06', '34'}), 'qtw': ('qtw', '995ejelvk0', {'055', '056'})}
BOOKS = '/home/user/gdata/bench-cache/books'
MJ_FROZEN1 = {14, 15, 16, 18, 21, 30, 40, 42, 48, 55, 56, 57, 58, 61, 62, 63}   # 脉经册 1 随核对格（gate-audit-1203）冻过的页


def main(items, pinroot, out):
    groups = defaultdict(list)
    meta = {}
    for l in open(items, encoding='utf-8'):
        it = json.loads(l)
        k = (it['book'], it['vol'])
        if k not in HUMAN or it.get('split') not in ('tune', 'blind') or it.get('major') is None or it.get('status') == 'stale':
            continue
        W = it['img_wh'][0]
        b = it['bbox_page']
        groups[k].append({'page': it['page'], 'col': it['col'], 'slot': it['slot'], 'sub': it.get('sub'),
                          'box': [int(round(W - b[2])), int(round(b[1])), int(round(W - b[0])), int(round(b[3]))],
                          'label': 'bad' if it['major'] else 'ok', 'tier': 'human', 'split': 'eval',
                          'source': f"cut-foreign r{it.get('round')}", 'stratum': it.get('stratum'), 'ref': it['key']})
        meta[k] = HUMAN[k]
    for name, (short, bid, hold) in PIN.items():
        for l in open(f'{pinroot}/mined2/{name}.jsonl', encoding='utf-8'):
            r = json.loads(l)
            if r['pk'] not in ('bad', 'clean'):
                continue
            kinds = [n for n, on in (('merge', r['mg']), ('split', r['sp']), ('foreign', r['pf'] >= 0.3), ('trunc', r['pt'] >= 0.4)) if on]
            k = (short, r['vol'], 'pin')
            groups[k].append({'page': r['page'], 'col': r['col'], 'slot': r['slot'], 'sub': r.get('sub'), 'box': r['box'],
                              'label': 'bad' if r['pk'] == 'bad' else 'ok', 'tier': 'pin', 'split': 'eval' if r['vol'] in hold else 'train',
                              'source': 'pinmine', 'kinds': kinds, 'foreign_frac': r['pf'], 'trunc_frac': r['pt']})
            meta[k] = (bid, f"{pinroot}/B/{bid}/{r['vol']}", f"{BOOKS}/{bid}/data_full/{r['vol']}", '去掉人定切分后 cv dev 自动重切（2026-12-01，pinmine B 臂），真值＝现行主包里人钉的框')
    # QTW 12-02 交的四类漏检例（label_four.py 对到格）：已有标签的格只补类型，没有的（多是「金标那里根本没有格」的空白／印墨／噪点格）新增为坏格
    import os
    four = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qtw_four_cells.jsonl')
    short, bid, hold = PIN['qtw']
    for l in open(four, encoding='utf-8'):
        r = json.loads(l)
        k = (short, r['vol'], 'pin')
        old = next((x for x in groups.get(k, []) if (x['page'], x['col'], x['slot'], x.get('sub')) == (r['page'], r['col'], r['slot'], r.get('sub'))), None)
        if old is not None:
            if old['label'] == 'bad' and r['tag'] not in old['kinds']:
                old['kinds'].append(r['tag']); old['cls'] = r['cls']
            continue
        groups[k].append({'page': r['page'], 'col': r['col'], 'slot': r['slot'], 'sub': r.get('sub'), 'box': r['box'], 'label': 'bad', 'tier': 'pin',
                          'split': 'eval' if r['vol'] in hold else 'train', 'source': 'qtw-four-1202', 'kinds': [r['tag']], 'cls': r['cls']})
        meta[k] = (bid, f"{pinroot}/B/{bid}/{r['vol']}", f"{BOOKS}/{bid}/data_full/{r['vol']}", '去掉人定切分后 cv dev 自动重切（2026-12-01，pinmine B 臂），真值＝现行主包里人钉的框')
    # 12-03 脉经出口闸核对（mj_audit_cells.jsonl）：字框质量模型在「金标说对」的列上报的格，CV2 原图 1 倍连邻格逐格看。
    # 这些格是被模型挑出来的（坏格必然被它报、好格全是它的误报），所以记 split=train，不进主指标；用处是以后训练的难例。
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mj_audit_cells.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        k = ('maijing', r['vol'], 'audit')
        groups[k].append({'page': r['page'], 'col': r['col'], 'slot': r['slot'], 'sub': r.get('sub'), 'box': r['box'], 'label': r['label'],
                          'tier': 'audit', 'split': 'train', 'source': 'gate-audit-1203', 'kinds': r['kinds'],
                          **({'note': r['note']} if r.get('note') else {})})
        meta[k] = ('99k3i35yww', f'{SRC}/maijing/1', f'{SRC}/maijing/1/img',
                   'cv v0.10.27 不带人钉的自动切分（cut-gate 20261203-022448，脉经册 1）')
    # 12-03 脉经人钉列（pinmine `mined2/mj.jsonl`，0.5.0）：脉经的人钉列全在测试页，训练字框质量模型没用过，这里只进评测集。
    # 册 1 记 eval；册 2 的干净格训练模型时取过（合成错格的底料），记 train。册 1 里已随核对格冻过的页（v0.10.27 不带人钉的切分）
    # 就在那份切分上比，其余页用 12-03 去钉重切的一份。`mj_pin_review.jsonl`＝CV2 原图 1 倍看过的格（坏格 77 格全看，
    # 另看了模型分 ≥0.5 的 31 个「干净」格）：`drop`＝人钉框本身有问题或两可，不收；`label`／`tier`／`split`／`kinds` 有值的按看图结果写
    # （模型报出后才发现的坏格记 audit/train，不进主指标）。
    here = os.path.dirname(os.path.abspath(__file__))
    rev = {}
    if os.path.exists(os.path.join(here, 'mj_pin_review.jsonl')):
        for l in open(os.path.join(here, 'mj_pin_review.jsonl'), encoding='utf-8'):
            r = json.loads(l)
            rev[(str(r['vol']), r['page'], r['col'], r['slot'], r.get('sub') or None)] = r
    mj_frozen1 = MJ_FROZEN1
    if os.path.exists(f'{pinroot}/mined2/mj.jsonl'):
        for l in open(f'{pinroot}/mined2/mj.jsonl', encoding='utf-8'):
            r = json.loads(l)
            v = rev.get((str(r['vol']), r['page'], r['col'], r['slot'], r.get('sub') or None)) or {}
            if v.get('drop') or (r['pk'] not in ('bad', 'clean') and not v.get('label')):
                continue
            if r['pk'] == 'bad' and not v:                 # 坏格没看过图的不收（脉经的钉子没有史記、全唐文稳）
                continue
            kinds = [n for n, on in (('merge', r['mg']), ('split', r['sp']), ('foreign', r['pf'] >= 0.3), ('trunc', r['pt'] >= 0.4)) if on]
            kinds += [x for x in v.get('kinds') or [] if x not in kinds]
            old = str(r['vol']) == '1' and int(r['page']) in mj_frozen1
            k = ('maijing', str(r['vol']), 'audit' if old else 'pin')
            groups[k].append({'page': r['page'], 'col': r['col'], 'slot': r['slot'], 'sub': r.get('sub'), 'box': r['box'],
                              'label': v.get('label') or ('bad' if r['pk'] == 'bad' else 'ok'), 'tier': v.get('tier') or 'pin',
                              'split': v.get('split') or ('eval' if str(r['vol']) == '1' else 'train'), 'source': 'pinmine-mj-1203', 'kinds': kinds,
                              'foreign_frac': r['pf'], 'trunc_frac': r['pt'], **({'note': v['note']} if v.get('note') else {})})
            if not old:
                meta[k] = ('99k3i35yww', f"{pinroot}/B/99k3i35yww/{r['vol']}", f"{BOOKS}/99k3i35yww/data_full/{str(r['vol']).zfill(2)}",
                           '去掉人定切分后 cv dev（0.10.31）自动重切（2026-12-03，pinmine），真值＝现行主包里人钉的框')
    srcs = [{'short': k[0], 'book_id': meta[k][0], 'vol': k[1], 'prod': meta[k][1], 'img': meta[k][2], 'src': meta[k][3], 'labels': v}
            for k, v in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1], len(x[0])))]
    json.dump(srcs, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(srcs), '组', sum(len(s['labels']) for s in srcs), '格')


if __name__ == '__main__':
    main(*sys.argv[1:4])
