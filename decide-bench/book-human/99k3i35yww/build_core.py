"""脉经人标金标收存（MJ，2026-11-29）。读本机已从中心库/Artifact 拉下的快照，写 dataset 分片。"""
import json,glob,os,collections,sys
W='/home/user/w'; OUT=sys.argv[1]
SCR='/tmp/claude-0/-home-user/eca00581-ff11-5caa-aa57-ea6f15ac9b41/scratchpad/v2labels/labels'
def ledger(b):
    L=json.load(open(f'{W}/uid_{b}.json')); L.sort(key=lambda r:r['ts']); return L
def wj(path,rows):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,'w') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False,sort_keys=False)+'\n')
TODAY='2026-11-29'
# ---------- 1) 第2册快审 11-29 ----------
L2=ledger('2'); byp=collections.defaultdict(list)
for r in L2: byp[r['page']].append(r)
CUT='2026-11-29T08:45:00Z'
docs=[json.load(open(f)) for f in sorted(glob.glob(SCR+'/*.json'))]
items=[];raw=[]
for d in docs:
    raw.append(d)
    if not d.get('cell'): continue
    cid=d['cell']; p=int(cid.split(':')[1])
    r=[x for x in byp[p] if x['ts']<=CUT and cid in x['map']][-1]
    u=r['map'][cid]
    cur=byp[p][-1]; now=[k for k,v in cur['map'].items() if v==u]
    v=d['verdict']
    exp={'verdict':v}
    if v=='char': exp['char']=d['pick']
    review=bool(d.get('review'))
    items.append({
     'id':f'mj:q1129:2:u{u}',
     'anchor':{'ws':'99k3i35yww','book':'2','u':u,'page':p,'key_kind':'u',
        'bbox_xywh':r['boxes'].get(cid),'space':'cord(左上原点，同字格身份账 boxes)',
        'cells_sha':r.get('cells_sha'),'ledger_row':r['id'],'key_at_label':cid,
        'key_now':now[0] if now else None,'u_status':'active' if now else 'retired'},
     'input':{'machine_char':d.get('pre'),'ref_char':d.get('ref_char'),'kind':d.get('kind'),
        'pack':'cv0.9.19-c2-g-577c2a-k2-sim-alt2','page_tpl':f"gold_sample {d.get('tpl_version')}"},
     'expected':exp,
     'label_origin':'human','by':'Sheldon','labeled_at_ms':d.get('t'),
     'stratum':'待审·'+(d.get('kind') or ''),
     'status':'uncertain' if (review or v=='unclear') else 'active',
     'note':(d.get('note') or '') + ('；该格 11-29 19:4x 换过图（官方 crop），旧裁定保留待复核' if review else ''),
     'source':{'artifact':'https://claude.ai/artifact/78FBPdYTmadgTKSojM3W83','collection':'labels','doc':'i_'+cid.replace(':','-3a')},
     'history':[{'ts':TODAY,'change':'created','why':'MJ 收存 11-29 第2册快审页快照（用户新规：金标当天进 dataset）'}]})
items.sort(key=lambda x:x['anchor']['u'])
wj(f'{OUT}/v2-quick-1129/items.jsonl',items); wj(f'{OUT}/v2-quick-1129/raw-labels.jsonl',raw)
print('v2 quick',len(items),collections.Counter(i['expected']['verdict'] for i in items),collections.Counter(i['status'] for i in items))
# ---------- 2) 中心库人裁事件 ----------
E_=json.load(open(f'{W}/events_human.json'))
G=json.load(open(f'{W}/glyph_human.json'))
gi={g['instance_id']:g for g in G}
L1=ledger('1'); u2box={}
for r in L1:
    for k,u in r['map'].items(): u2box[u]=(r['page'],r['boxes'].get(k),k,r['id'],r.get('cells_sha'))
evu=collections.defaultdict(list); nou=[]
for x in E_:
    ev=json.loads(x['raw'])
    if x['u'] is not None: evu[(x['book'],x['u'])].append(ev)
    elif not ev['batch'].startswith('H-cold-01') and not ev['batch'].startswith('H-cp-01') and not ev['batch'].startswith('H-cpq-01') and not ev['batch'].startswith('H-v01'):
        nou.append(ev)
    else: nou.append(ev)
# 册1：按 u 取最后一条
v1=[]
for (b,u),evs in sorted(evu.items(),key=lambda k:k[0][1]):
    evs.sort(key=lambda e:e['ts']); last=evs[-1]; p=last['payload']
    pg,box,k,rid,cs=u2box.get(u,(None,None,None,None,None))
    exp={'verdict':p.get('v')}
    if p.get('shape'): exp['char']=p['shape']
    chars={e['payload'].get('shape') for e in evs if e['payload'].get('shape')}
    v1.append({'id':f'mj:ev:1:u{u}','anchor':{'ws':'99k3i35yww','book':'1','u':u,'key_kind':'u','page':pg,
        'bbox_xywh':box,'space':'cord(左上原点，同字格身份账 boxes)','ledger_row':rid,'cells_sha':cs,
        'key_now':k,'key_at_label':last['target'].get('key')},
      'input':{'batches':sorted({e['batch'] for e in evs})},
      'expected':exp,'label_origin':'human','by':last.get('reviewer') or 'Sheldon',
      'stratum':'快审/人审页/网站校对（见 batches）','status':'active' if len(chars)<=1 else 'uncertain',
      'source_events':[e['id'] for e in evs],
      'history':[{'ts':TODAY,'change':'created','why':'MJ 收存中心库已带 u 的第1册人裁（取同 u 最后一条）'}]})
wj(f'{OUT}/vol1-u/items.jsonl',v1)
print('vol1 u',len(v1),sum(1 for i in v1 if i['anchor']['page'] is None),collections.Counter(i['status'] for i in v1))
# 无 u 的老事件（册 01 原件被 ~u 迁移覆盖的不重复收；02–06 全收）
mig={e['id']+'~u' for e in nou}
haveu={json.loads(x['raw'])['id'] for x in E_ if x['u'] is not None}
old=[]
for ev in nou:
    if ev['id']+'~u' in haveu: continue
    k=ev['target'].get('key'); g=gi.get('v2:'+k) if k else None
    p=ev['payload']; exp={'verdict':p.get('v')}
    if p.get('shape'): exp['char']=p['shape']
    old.append({'id':'mj:ev:'+ev['id'],'anchor':{'ws':'99k3i35yww','book_old':ev['target'].get('book'),
        'key_at_label':k,'key_kind':'patch_sha' if g else 'cell_key_only',
        'patch_sha':g['patch_sha'] if g else None,
        'note':'11-18 旧切分格号；册 2 以新册名「2」重切后、册 3–6 尚无身份账，u 待补（按字块指纹或 IoU 对现行格）'},
      'input':{'batch':ev['batch']},'expected':exp,'label_origin':'human','by':'Sheldon',
      'stratum':ev['batch'],'status':'stale' if not g else 'active','source_events':[ev['id']],
      'history':[{'ts':TODAY,'change':'created','why':'MJ 收存中心库无 u 的老人裁'}]})
wj(f'{OUT}/events-no-u/items.jsonl',old)
print('old',len(old),collections.Counter(i['anchor']['book_old'] for i in old),collections.Counter(i['anchor']['key_kind'] for i in old))
# 人裁字形刻例（字块指纹）
gl=[{'id':'mj:glyph:'+g['instance_id'],'anchor':{'ws':'99k3i35yww','key_kind':'patch_sha','patch_sha':g['patch_sha'],
      'instance_id':g['instance_id'],'note':'字块图按 sha 存 R2，不随切分变；instance_id 里的格号是入库时的旧格号'},
     'expected':{'char':g['label']},'label_origin':'human','by':'Sheldon（快审页人裁入本书字形库）',
     'labeled_at':g['updated_at'],'stratum':'本书字形库·human','status':'active',
     'history':[{'ts':TODAY,'change':'created','why':'MJ 收存中心库 glyph_instances label_status=human'}]} for g in sorted(G,key=lambda g:g['instance_id'])]
wj(f'{OUT}/glyph-human/items.jsonl',gl)
print('glyph',len(gl),collections.Counter(g['instance_id'][3:5] for g in G))
