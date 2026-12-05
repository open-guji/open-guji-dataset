"""python sheet2.py <ws> <mined jsonl> <pk=bad|clean|amb> <输出前缀> [每张格数] [起始]：1 倍原图连上下邻格，红框=自动切的框"""
import json,sys
from PIL import Image,ImageDraw
ws,mf,pk,pre=sys.argv[1:5]; per=int(sys.argv[5]) if len(sys.argv)>5 else 12
rows=[json.loads(l) for l in open(mf) if json.loads(l)['pk']==pk]
VOLPAD=int(__import__('os').environ.get('VOLPAD','0'))
IMG=f'/home/user/gdata/bench-cache/books/{ws}/data_full'
cache={}
tiles=[]
for i,r in enumerate(rows):
    v=r['vol']; p=r['page']
    if (v,p) not in cache:
        cache[(v,p)]=Image.open(f"{IMG}/{__import__('os').environ.get('VOLPFX','')}{v.zfill(VOLPAD) if VOLPAD else v}/{p}.png").convert('RGB')
    im=cache[(v,p)]; x0,y0,x1,y1=r['box']; h=y1-y0
    c=(max(0,x0-25),max(0,y0-int(h*0.9)),min(im.width,x1+25),min(im.height,y1+int(h*0.9)))
    t=im.crop(c); d=ImageDraw.Draw(t)
    d.rectangle([x0-c[0],y0-c[1],x1-c[0]-1,y1-c[1]-1],outline=(255,0,0),width=2)
    L=Image.new('RGB',(max(t.width,150),t.height+16),'white'); L.paste(t,(0,16))
    ImageDraw.Draw(L).text((2,2),f"{i} {v}:{p}:{r['col']}:{r['slot']} f{r['pf']} t{r['pt']} {'M' if r['mg'] else ''}{'S' if r['sp'] else ''}",fill=(0,0,200))
    tiles.append(L)
for s in range(0,len(tiles),per):
    ch=tiles[s:s+per]; W=sum(t.width+6 for t in ch); H=max(t.height for t in ch)
    # 每行最多 ~1700 宽
    rowsl=[];cur=[];w=0
    for t in ch:
        if w+t.width>1700 and cur: rowsl.append(cur);cur=[];w=0
        cur.append(t);w+=t.width+6
    rowsl.append(cur)
    HH=sum(max(t.height for t in r_)+6 for r_ in rowsl); S=Image.new('RGB',(1700,HH),'white'); y=0
    for r_ in rowsl:
        x=0
        for t in r_: S.paste(t,(x,y)); x+=t.width+6
        y+=max(t.height for t in r_)+6
    S.save(f'{pre}_{s//per:02d}.png')
print(len(tiles),'tiles')
