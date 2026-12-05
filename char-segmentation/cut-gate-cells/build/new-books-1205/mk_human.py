"""cut-foreign 的人标格（汉书／朱楓林集）对到现行主包上的同一格：框差 ≤6px 的收。python mk_human.py"""
import json, collections, sys
sys.path.insert(0,'/home/user/open-guji-cv')
from pathlib import Path
IT='/home/user/open-guji-dataset/char-segmentation/cut-foreign/items.jsonl'
CFG={'hanshu':('988g89tszv','/home/user/work/pinmine/pack/988g89tszv','/home/user/gdata/bench-cache/books/988g89tszv/data_full',lambda v:v),
     'mbj':('98y6h42f41','/home/user/work/pinmine/pack/98y6h42f41','/home/user/gdata/bench-cache/books/98y6h42f41/data_full',lambda v:v.zfill(2))}
res=collections.defaultdict(lambda: collections.defaultdict(list)); st=collections.Counter()
for l in open(IT):
    it=json.loads(l)
    if it['book'] not in CFG or it.get('status')=='stale' or it.get('major') is None: continue
    bid,pk,img,vf=CFG[it['book']]; W=it['img_wh'][0]; b=it['bbox_page']
    f=Path(pk)/it['vol']/'cell_shrink'/f"p{it['page']:04d}.json"
    if not f.exists(): st[(it['book'],'无产物页')]+=1; continue
    d=json.load(open(f)); d=d.get('char_index') or d
    hit=None
    for c in d['columns']:
        for ch in c.get('chars') or []:
            if ch.get('cell_type')=='char' and ch.get('bbox_page') and c['col']==it['col'] and ch['slot']==it['slot'] and (ch.get('sub') or None)==(it.get('sub') or None):
                hit=ch['bbox_page']
    if hit is None: st[(it['book'],'无此格')]+=1; continue
    if max(abs(x-y) for x,y in zip(hit,b))>6: st[(it['book'],'框不同')]+=1; continue
    st[(it['book'],'对上',it['major'])]+=1
    res[it['book']][it['vol']].append(it)
print(sorted(st.items(),key=str))
json.dump({k:{v:l for v,l in d.items()} for k,d in res.items()},open('human_matched.json','w'),ensure_ascii=False)
