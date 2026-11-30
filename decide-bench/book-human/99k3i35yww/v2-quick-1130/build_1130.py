# 生成 v2-quick-1130（人标）与 ai-ctx-1130（大模型文意判）；读本机快照，留作口径说明
import json,glob,os
U='/root/.guji-data/main/99k3i35yww/feedback/uid/2.jsonl'
led={}
for l in open(U):
    x=json.loads(l)
    if x.get('map'): led[x['page']]=x
def anchor(cid):
    p=int(cid.split(':')[1]); x=led[p]
    return {"ws":"99k3i35yww","book":"2","u":x['map'][cid],"page":p,"key_kind":"u","bbox_xywh":x['boxes'].get(cid),
            "space":"cord(左上原点，同字格身份账 boxes)","cells_sha":x['cells_sha'],"ledger_row":x['id'],"key_at_label":cid}
D=json.load(open('/home/user/run/qp/items.json'))
cell={c['id']:c for k in D['clusters'] for c in k['cells']}; cell.update({c['id']:c for c in D['pair']+D['rec']+D['settled']})
kofc={c['id']:k['cid'] for k in D['clusters'] for c in k['cells']}
flag=dict(json.load(open('/home/user/run/segcheck/flag_cols.json')))
col=lambda i:':'.join(i.split(':')[:3])
cards={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('/home/user/run/qp/res/cards/*.json')}
PACK="cv0.10.2-c2-g-577c2a-k2-full"; ART="https://claude.ai/artifact/SmFGcdVaembogFpgc5hpzr"
out=[]
for cid,c in cell.items():
    k=kofc.get(cid); s=None; v=None; how=None
    if k and k in cards:
        s=cards[k]; ov=s.get('over') or {}
        if cid in ov: v,how=ov[cid],'cell'
        elif s.get('done') and s.get('val'): v,how=s['val'],'cluster'
    elif cid in (cards.get('pair',{}).get('over') or {}):
        s=cards['pair']; v,how=s['over'][cid],'cell'
    if v is None: continue
    verdict={'看不清':'unclear','切错':'seg'}.get(v,'char')
    exp={"verdict":verdict}; 
    if verdict=='char': exp['char']=v
    seg=flag.get(col(cid))
    out.append({"id":f"mj:q1130:2:u{anchor(cid)['u']}","anchor":anchor(cid),
      "input":{"machine_char":c['m'],"ref_char":c.get('ref') or None,"pending_reason":c.get('r') or None,"pack":PACK,"page_tpl":"cluster-quick 1.0（按簇判）"},
      "expected":exp,"label_origin":"human","by":"Sheldon","labeled_at_ms":s.get('at'),"how":how,
      "stratum":"待审·"+(c.get('r') or '无参校'),"status":"uncertain" if seg else "ok",
      "seg_check":seg,"note":("所在列 seg check 判「%s」，用户 11-30 说定了字的格可能也有切分问题；切分核实前不当定字金标用"%seg) if seg else "",
      "source":{"artifact":ART,"collection":"cards","doc":kofc.get(cid,'pair')},
      "history":[{"ts":"2026-11-30","change":"created","why":"MJ 收存 11-30 第2册按簇快审页（cv 0.10.2 重跑后）"}]})
out.sort(key=lambda r:r['anchor']['u'])
with open('v2-quick-1130/items.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
with open('v2-quick-1130/raw-cards.jsonl','w') as f:
    for k,v in sorted(cards.items()): f.write(json.dumps({"doc":k,**v},ensure_ascii=False)+'\n')
ai=[]
for l in open('/home/user/run/llm/answers.jsonl'):
    d=json.loads(l); a=d['llm']
    ai.append({"id":f"mj:ai1130:2:u{anchor(d['id'])['u']}","anchor":anchor(d['id']),
      "input":{"machine_char":d['machine'],"ref_char":d['ref'] or None,"cands":d['cands'],"left":d['left'][-20:],"right":d['right'][:20],"pending_reason":d['reason'],"pack":PACK},
      "expected":{"verdict":"char" if a['kind']=='context' and a['pick'] else "form","char":a['pick'] or None,"sure":a['sure'],"reason":a['reason']},
      "label_origin":"ai","by":d.get('model','claude-opus-5-5'),"status":"ai_unverified","seg_check":flag.get(col(d['id'])),
      "history":[{"ts":"2026-11-30","change":"created","why":"文意类待审先由大模型按上下文判（用户 11-30 同意）；冻结答案，不是人裁"}]})
ai.sort(key=lambda r:r['anchor']['u'])
with open('ai-ctx-1130/answers.jsonl','w') as f:
    for r in ai: f.write(json.dumps(r,ensure_ascii=False)+'\n')
from collections import Counter
print(len(out),Counter(r['expected']['verdict'] for r in out),Counter(r['status'] for r in out),len(ai),Counter((r['expected']['verdict'],r['expected']['sure']) for r in ai))
