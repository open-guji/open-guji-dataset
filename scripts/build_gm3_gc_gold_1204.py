#!/usr/bin/env python3
"""GM3 G/C 档人标金标 v1（12-04）。输入：候选元数据 meta5.json（ai-team domain/GM/GM3/P3-A-人标候选-2026-12-04/items.tsv 同源）＋人标真值（Book 转，下面 TRUTH）。
用法：python scripts/build_gm3_gc_gold_1204.py <meta5.json> <crops 目录> <out v1 目录>"""
import json,sys,shutil
from pathlib import Path
meta=json.load(open(sys.argv[1])); crops=Path(sys.argv[2]); out=Path(sys.argv[3]); (out/'crops').mkdir(parents=True,exist_ok=True)
WS={'史記':'988g3f0wsu','全唐文':'995ejelvk0','殿本':'96mid1ogzk'}
# cell -> (expected 或 None, status, note)
TRUTH={'15:24:4:19':('大','active',''),'35:24:5:9a':('不','active',''),'35:24:5:14b':('行','active',''),
'41:82:2:15b':('巴','active',''),'006:146:8:19':('宫','active',''),'019:133:6:15':('搉','active',''),'020:17:5:3':('嗚','active',''),
'vol01:56:8:-1':('天','active','AI 字天，人标同 AI'),'vol01:141:6:14':('宋','active',''),'vol02:152:3:21':('二','active',''),
}
EXCL={'35:24:4:6b':'人标看不清，不留作样本','030:153:1:9':'出图用了 b14 重切前的旧切分，u23252 已并入 u23251（退役），现 :8 百、:9 十；人标无效，不留样本（CV0 12-04 更正）','07:54:3:10':'人标页未标','08:11:3:17':'戍/戌 属文渊阁混用字组，只能靠文意，不作 3a 的 G/C 金标（用户 12-03）；人标得戌，留作混用组资料'}
rows=[];excl=[]
for x in meta:
    c=x['cell']
    if c in EXCL: excl.append({'cell':c,'book':x['book'],'u':x['u'],'reason':EXCL[c]}); continue
    exp,st,note=TRUTH[c]
    ws=WS[x['book']]
    rows.append({'id':f"{ws}:{x['vol']}:u{x['u']}",'label_origin':'human','labeler':'Sheldon（经 Book 标注页，看图定字）','labeled_at':'2026-12-04','batch':'gm3-gc-1204','stratum':'G/C 档候选（AI 与人裁不同）','status':st,
     'input':{'ai_char':x['ai'],'previous_human_char':x['human']},'expected':{'char':exp},'note':note,
     'anchor':{'book':ws,'vol':x['vol'],'u':x['u'],'page':x['page'],'cell_key_at_labeling':c,'page_image_sha256':x['page_sha'],'page_table_rev':x['rev'],'page_image_size':[x['W'],x['H']],'space':'raw_page_px@top-right','bbox':x['bbox'],'bbox_note':'事件 anchor.bbox（格框）；人标图红框画的就是它，外扩48px、含上下各一邻格','crop':'crops/'+x['file']}})
    shutil.copy(crops/x['file'],out/'crops'/x['file'])
with open(out/'items.jsonl','w',encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
json.dump({'name':'decide-bench/gm3-gc-gold-1204','version':'1.0.2','schema_version':1,'created':'2026-12-04','total_samples':len(rows),'sample_unit':'字格',
 'status_counts':{s:sum(r['status']==s for r in rows) for s in ('active',)},'label_origin_counts':{'human':len(rows)},'labeled_at':'2026-12-04','excluded':excl},
 open(out/'metadata.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(rows),len(excl))
