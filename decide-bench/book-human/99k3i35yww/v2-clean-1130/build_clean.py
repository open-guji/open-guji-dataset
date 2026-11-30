# 生成 v2-clean-1130：第2册新 main（cv0.10.5 pin75）切分干净列快审页的人标；读本机快照，留作口径说明
import json
U='/root/.guji-data/main/99k3i35yww/feedback/uid/2.jsonl'
led={}
for l in open(U):
    x=json.loads(l)
    if x.get('map'): led[x['page']]=x
def anchor(cid):
    p=int(cid.split(':')[1]); x=led[p]
    return {"ws":"99k3i35yww","book":"2","u":x['map'][cid],"page":p,"key_kind":"u","bbox_xywh":x['boxes'].get(cid),
            "space":"cord(左上原点，同字格身份账 boxes)","cells_sha":x['cells_sha'],"ledger_row":x['id'],"key_at_label":cid}
D=json.load(open('/home/user/run/qp2/items.json'))
cards={k:json.load(open(f'/home/user/run/qp2/db2/cards/{k}.json')) for k in ('pair','rec','llm')}
# llm 签没点「看过，都对」，用户 11-30 19:00Z 在线程说「标好了」，没改的格按大模型的字算人确认
PACK="cv0.10.5-c2-g-577c2a-k2-sg035-altv42-pin75"; ART="https://claude.ai/artifact/JuW3VCChPK9uiwiLLwAdR9"
out=[]
for doc,cells in (('pair',D['pair']),('rec',D['rec']),('llm',D['settled'])):
    s=cards[doc]; ov=s.get('over') or {}
    for c in cells:
        cid=c['id']; v=ov.get(cid,c['pick'] if doc=='llm' else c['dflt']); how='cell' if cid in ov else 'confirm'
        verdict={'看不清':'unclear','切错':'seg','错':'wrong'}.get(v,'char')
        exp={"verdict":verdict}
        if verdict=='char': exp['char']=v
        a=anchor(cid)
        out.append({"id":f"mj:c1130:2:u{a['u']}","anchor":a,
          "input":{"machine_char":c['m'],"ref_char":c.get('ref') or None,"pending_reason":c.get('r') or None,"pack":PACK,"page_tpl":"clean-col-quick 1.0（只上 seg check 未标列）"},
          "expected":exp,"label_origin":"human","by":"Sheldon","labeled_at_ms":s.get('at'),"how":how,
          "stratum":"待审·"+(c.get('r') or '无参校'),"status":"ok",
          "note":("「错」＝用户判机器字错、没给正字" if verdict=='wrong' else "")+("；大模型先判「%s」（%s），人看过"%(c['pick'],c.get('why','')) if doc=='llm' else ""),
          "source":{"artifact":ART,"collection":"cards","doc":doc},
          "history":[{"ts":"2026-11-30","change":"created","why":"MJ 收存 11-30 第2册干净列快审页（cv 0.10.5 新 main）"}]})
out.sort(key=lambda r:r['anchor']['u'])
with open('v2-clean-1130/items.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
with open('v2-clean-1130/raw-cards.jsonl','w') as f:
    for k,v in sorted(cards.items()): f.write(json.dumps({"doc":k,**v},ensure_ascii=False)+'\n')
from collections import Counter
print(len(out),Counter(r['expected']['verdict'] for r in out))
