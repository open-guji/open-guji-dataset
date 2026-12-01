import json,sys,re,glob
sys.argv=['x']; import sample as S, llm_vis as L, base64, urllib.request, os
un={(r['book'],r['id']) for r in json.load(open('llm_ctx_out.json')) if r['ai'] is None or (r['conf'] or 0)<0.8}
seqs={}
def seq(book,vol):
    k=(book,vol)
    if k not in seqs:
        root,step,_=S.BOOKS[book]['packs'][vol]; cells,sq,_=S.load_pack(root,step); seqs[k]=(cells,sq,{c:i for i,c in enumerate(sq)})
    return seqs[k]
out=[]; ti=to=0
for b in ['hanshu','mbj']:
    for p in json.load(open(f'{b}/cards_meta.json')):
        if (b,p['id']) not in un: continue
        cells,sq,ix=seq(b,p['vol']); i=ix[p['id']]
        f=lambda xs:''.join(cells[x].get('char') or '□' for x in xs)
        p['left']=f(sq[max(0,i-40):i]); p['right']=f(sq[i+1:i+41])
        cs='日、曰' if p['char'] in '日曰' else '己、已、巳'
        img=base64.b64encode(open(p['img'],'rb').read()).decode()
        txt=(f"这是{L.BN[b]}影印页上的一个字格，机器认作「{p['char']}」。请按字形和文意在 {cs} 中判定实际是哪个字。若此格其实不是这三字之一（切坏、是别的字），char 填 null 并在 why 里说明。"
             f"日＝太阳、日子；曰＝说、叫作；己＝自己、天干；已＝已经、停止；巳＝地支。\n前文（机器识读，可能有错，双行小注可能错序）：{p['left']}\n后文：{p['right']}\n"
             '只输出 JSON：{"char":"…或null","conf":0到1,"why":"依据，含典出何处"}。真拿不准就如实填低 conf，不要硬猜。')
        body=dict(model='claude-fable-5-2',max_tokens=6000,output_config={'effort':'high'},
          messages=[{'role':'user','content':[{'type':'image','source':{'type':'base64','media_type':'image/png','data':img}},{'type':'text','text':txt}]}])
        r=urllib.request.Request(L.BASE+'/v1/messages',data=json.dumps(body).encode(),headers={'x-api-key':L.KEY,'anthropic-version':'2023-06-01','content-type':'application/json'})
        d=json.load(urllib.request.urlopen(r,timeout=600))
        tx=''.join(x.get('text','') for x in d['content'] if x['type']=='text')
        j=json.loads(re.search(r'\{.*\}',tx,re.S).group(0)); u=d['usage']; ti+=u['input_tokens']; to+=u['output_tokens']
        out.append(dict(book=b,id=p['id'],vol=p['vol'],page=p['page'],machine=p['char'],ai=j.get('char'),conf=j.get('conf'),why=j.get('why'),ctx_len=40))
        print(b,p['char'],j.get('char'),j.get('conf'),flush=True)
json.dump(out,open('llm_ctx14_fable.json','w'),ensure_ascii=False,indent=0)
print('tokens',ti,to,'USD',round(ti*8/1e6+to*40/1e6,3))
