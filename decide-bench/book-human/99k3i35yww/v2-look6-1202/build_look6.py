# 生成 v2-look6-1202：用户在 6 格异体抽检页（char_grid 1.4.1）上的标注；读本机快照，留作口径说明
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
ART="https://claude.ai/artifact/8uDAudXuBuAmBhHpbkxPVf"; PACK="cv0.10.14-c2-g-577c2a-k2-topsnap-v43"
# 机器字：cv0.10.14 包 char_decide 放行字（match_margin 取整理本码位）；ai_pick：MJ 看图写的 level=ai 裁定（批 MJ-ai-1201-look）
def _walk(o,acc):
    if isinstance(o,dict):
        if 'id' in o and 'char' in o: acc[o['id']]=o['char']
        for v in o.values(): _walk(v,acc)
    elif isinstance(o,list):
        for v in o: _walk(v,acc)
def mach(cid):
    acc={}; _walk(json.load(open('/home/user/mai-jing/products/2/char_decide/p%04d.json'%int(cid.split(':')[1]))),acc); return acc.get(cid)
docs={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob('/home/user/run/rev6/review/*.json'))}
# 2:26:12:18（u6278）用户判「鼠」错、未给替代字，等用户定（CV0 12-02 问是否「䑕」）后另开 PR；本版不收
DROP={"2:26:12:18"}
docs={k:v for k,v in docs.items() if v.get('id') not in DROP}
for v in docs.values():
    if 'ids' in v: v['ids']=[i for i in v['ids'] if i not in DROP]
    if 'page_items' in v: v['page_items']=[i for i in v['page_items'] if i.get('id') not in DROP]
out=[]
for k,d in docs.items():
    if not k.startswith('i_'): continue
    cid=d['id']; a=anchor(cid)
    exp={"verdict":"char","char":d['pre']} if d.get('ok') else {"verdict":"wrong","char":None,"rejected":d['pre']}
    out.append({"id":f"mj:look6:2:u{a['u']}","anchor":a,
      "input":{"machine_char":mach(cid),"ai_pick":d['pre'],"pack":PACK,"page_tpl":"char_grid 1.4.1（全对点错）"},
      "expected":exp,"label_origin":"human","by":"Sheldon","labeled_at_ms":d.get('t'),"how":d.get('how'),
      "stratum":"异体·AI 看图裁定复核","status":"ok" if d.get('ok') else "open",
      "note":"" if d.get('ok') else "用户判 AI 给的字不对、未给替代字；待用户再看",
      "source":{"artifact":ART,"collection":"review","doc":k},
      "history":[{"ts":"2026-12-02","change":"created","why":"MJ 收存 12-02 第2册 6 格异体抽检页"}]})
out.sort(key=lambda r:r['anchor']['u'])
with open('v2-look6-1202/items.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
with open('v2-look6-1202/raw-review.jsonl','w') as f:
    for k,v in sorted(docs.items()): f.write(json.dumps({"doc":k,**v},ensure_ascii=False)+'\n')
print(len(out))
