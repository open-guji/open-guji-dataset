"""cut-frame 金标按 shrink-ink 同一口径收边：在旧（留 2px 边）金标框内，8 连通面积<30 的墨点不算，取其余墨外接框（只收不放）。argv: 源 目标"""
import json,sys,collections,os
import numpy as np,cv2
RAW={'shiji':'/root/.guji-data/bench-cache/books/988g3f0wsu/data_full/{v}/{p}.png',
     'qtw':'/root/.guji-data/bench-cache/books/995ejelvk0/data_full/{v}/{p}.png',
     'hanshu':'/root/.guji-data/bench-cache/books/988g89tszv/data_full/{v}/{p}.png',
     'mbj':'/root/.guji-data/bench-cache/books/98y6h42f41/data_full/01/{p}.png',
     'maijing':'/home/user/guji-workspace/mai-jing/data_full/01/{p}.png',
     'dianben':'/home/user/96mid1ogzk-si-ku-zong-mu/data_full/qiefen/vol01/{p}.png'}
src,dst=sys.argv[1],sys.argv[2]
rows=[json.loads(l) for l in open(src,encoding='utf-8') if l.strip()]
st=collections.Counter(); cache={}
for r in rows:
    b=r.get('tight_margin2') or r.get('tight')
    if not b or r.get('status')=='excluded': continue
    f=RAW[r['book']].format(v=r['vol'],p=r['page'])
    if f not in cache: cache[f]=cv2.imread(f,0)
    g=cache[f]; H,W=g.shape; x0,y0,x1,y1=b
    lx0,lx1=max(0,int(round(W-1-x1))),min(W,int(round(W-1-x0))); ya,yb=max(0,int(round(y0))),min(H,int(round(y1)))
    sub=(g[ya:yb,lx0:lx1]<128).astype(np.uint8)
    n,_,s,_=cv2.connectedComponentsWithStats(sub,connectivity=8)
    keep=[s[i] for i in range(1,n) if s[i][4]>=30]
    if not keep: st['空']+=1; continue
    ax0=min(k[0] for k in keep); ay0=min(k[1] for k in keep); ax1=max(k[0]+k[2] for k in keep); ay1=max(k[1]+k[3] for k in keep)
    dl,dt,dr,db=ax0,ay0,sub.shape[1]-ax1,sub.shape[0]-ay1
    old=r['tight']; nb=[round(x0+dr,1),round(y0+dt,1),round(x1-dl,1),round(y1-db,1)]
    r['tight_margin2']=b; r['tight']=nb
    if old!=nb: st[r['book']]+=1
open(dst,'w',encoding='utf-8').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
print('与 0.5.0 草稿（不去墨点）不同的格：',dict(st))
