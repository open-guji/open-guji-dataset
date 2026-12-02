import json,glob,hashlib,collections,cv2,numpy as np,sys
D="/home/user/open-guji/open-guji-dataset/char-segmentation/cut-frame-train"
meta=[json.loads(l) for l in open("page/meta.jsonl")]
lab={}
for f in glob.glob("db/review_colcheck/i_*.json"):
    d=json.load(open(f)); d=d.get("data",d); lab[d["id"]]=d
items=[json.loads(l) for l in open("page/items.jsonl")]
idmap={it["cells"][0]["key"]:it["id"] for it in items}
NAME={"98y6h42f41":"mbj","99k3i35yww":"maijing"}
rows=[];cache={};shas={}
for m in meta:
    d=lab[idmap[m["key"]]]; bad=d["label"]=="bad"
    p=m["raw"]
    if p not in cache:
        cache[p]=cv2.imread(p,0); shas[p]=hashlib.sha256(open(p,"rb").read()).hexdigest()
    g=cache[p];H,W=g.shape;x0,y0,x1,y1=m["box"]
    tight=None
    if not bad:
        lx0,lx1=max(0,int(round(W-1-x1))),min(W,int(round(W-1-x0)));ya,yb=max(0,int(round(y0))),min(H,int(round(y1)))
        sub=(g[ya:yb,lx0:lx1]<128).astype(np.uint8)
        n,_,s,_=cv2.connectedComponentsWithStats(sub,connectivity=8)
        keep=[s[i] for i in range(1,n) if s[i][4]>=30]
        if keep:
            ax0=min(k[0] for k in keep);ay0=min(k[1] for k in keep);ax1=max(k[0]+k[2] for k in keep);ay1=max(k[1]+k[3] for k in keep)
            tight=[round(x0+sub.shape[1]-ax1,1),round(y0+ay0,1),round(x1-ax0,1),round(y1-(sub.shape[0]-ay1),1)]
    book=NAME[m["book"]]
    rows.append({"key":f"{book}:{m['vol']}:{m['page']}:{m['col']}:{m['end']}:{m['slot']}","book":book,"vol":m["vol"],"page":m["page"],"col":m["col"],
      "end":m["end"],"slot":m["slot"],"kind":"char","stratum":"tb" if m["stratum"]=="hard" else "ctl","split":"train",
      "status":"excluded" if bad else ("ok" if tight else "excluded"),"tight":tight,"algo_tight":m["box"],
      "tags":(["human_bad_1202"] if bad else [])+([] if bad or tight else ["no_ink"])+["review_q7_1201"],
      "coord":"raw_page_px@top-right","tight_margin2":m["box"],
      "anchor":{"book_id":m["book"],"vol":m["vol"],"page":m["page"],"space":"page_image_px@top-left","page_image_sha256":shas[p],
                "page_image_size":[W,H],"bbox_xywh":[round(W-1-x1,1),round(y0,1),round(x1-x0,1),round(y1-y0,1)],"u":None,"u_match":None}})
open(D+"/items.jsonl","w").write("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
c=collections.Counter((r["book"],r["status"]) for r in rows);print(c)
