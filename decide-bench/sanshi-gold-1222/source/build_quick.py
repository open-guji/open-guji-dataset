"""三史金标快审页：旧盲版页(二选一) + 机器放行字对照 → char_grid 1.5 三段页（每格字图＋机器字，只点有疑问的）。
用法：python3 build_quick.py machine.json out.html   machine.json: {"sgz":{id:字},"hs":{...},"hhs":{...}}
已在旧页点过的格（exclude.json 列表）不上页。"""
import json,sys
sys.path.insert(0,'/home/user/guji-manager')
from guji_manager.review_pages import build as B
names=[('sgz','三国志'),('hs','汉书'),('hhs','后汉书')]
mach=json.load(open(sys.argv[1])); out=sys.argv[2]
excl=set(json.load(open(sys.argv[3]))) if len(sys.argv)>3 else set()
items=[];secs=[];meta={}
for k,nm in names:
    D=json.load(open(f'old/{k}.D.json'))
    n=0
    for it in D['items']:
        ch=mach.get(k,{}).get(it['id'])
        if not ch or it['id'] in excl: continue
        items.append({'id':it['id'],'pre':ch,'img':it['img']}); n+=1
        meta[it['id']]={'book':nm,'loc':it['loc'],'u':it.get('u'),'cands':list(it['cands'])}
    if n: secs.append((nm,n))
hint=("每格＝一张字图＋机器放行的字。默认都对，只点你觉得字不对、切分有问题或看不清的格（变红）；"
      "每段末尾按「本段看完」才算这一段确认，没按的段不算全对。变红的格之后再出带整列图和上下文的详细页。")
r=B.build('char_grid',items,'三史金标快审',out,per_page=104,fonts=['/usr/share/fonts/opentype/unifont/unifont.otf']+B.auto_fonts(),hint=hint,sections=secs,big=True)
json.dump(meta,open(out+'.meta.json','w'),ensure_ascii=False)
print(r,secs)
