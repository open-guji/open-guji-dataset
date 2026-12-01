import json, base64, os, re, sys, urllib.request, concurrent.futures as cf
KEY=os.environ['GUJI_ANTHROPIC_API_KEY']; BASE=os.environ.get('ANTHROPIC_BASE_URL','https://api.anthropic.com').rstrip('/')
BN={'hanshu':'《漢書》（四庫全書文淵閣本，楷書抄本）','mbj':'《朱楓林集》（明萬曆刻本）'}
def call(p, mode, effort):
    img=base64.b64encode(open(p['img'],'rb').read()).decode()
    if mode=='blind':
        txt=(f"这是{BN[p['book']]}影印页上的一个字格裁图。请认出这个字。前文（机器识读，可能有错）：{p['left']}　后文：{p['right']}\n"
             '只输出 JSON：{"char":"单个汉字或null","conf":0到1,"kind":"char|not_char|cut_bad|unclear","why":"一句话"}。'
             'kind：char＝清晰可认的字；not_char＝印章/污迹/空白；cut_bad＝切坏（缺笔、半字、含邻字）；unclear＝认不出。形近字刻形能分就按刻形，分不了按文意。')
    else:
        cs='日、曰' if p['char'] in '日曰' else '己、已、巳'
        txt=(f"这是{BN[p['book']]}影印页上的一个字格，机器认作「{p['char']}」。请按字形和文意在 {cs} 中判定实际是哪个字。"
             f"日＝太阳、日子；曰＝说、叫作；己＝自己、天干；已＝已经、停止；巳＝地支。\n前文（机器识读，可能有错）：{p['left']}\n后文：{p['right']}\n"
             '只输出 JSON：{"char":"…","conf":0到1,"why":"一句话依据"}。无法判断填 null。')
    body=dict(model='claude-opus-5-5',max_tokens=4000,thinking={'type':'adaptive'},output_config={'effort':effort},
      messages=[{'role':'user','content':[{'type':'image','source':{'type':'base64','media_type':'image/png','data':img}},{'type':'text','text':txt}]}])
    for t in range(3):
        try:
            r=urllib.request.Request(BASE+'/v1/messages',data=json.dumps(body).encode(),headers={'x-api-key':KEY,'anthropic-version':'2023-06-01','content-type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=300))
            tx=''.join(b.get('text','') for b in d['content'] if b['type']=='text')
            return json.loads(re.search(r'\{.*\}',tx,re.S).group(0)), d['usage']
        except Exception as e: err=str(e)
    return {'char':None,'kind':'error','why':err}, {'input_tokens':0,'output_tokens':0}
if __name__=='__main__':
    which=sys.argv[1]; ps=[]
    for b in ['hanshu','mbj']:
        for p in json.load(open(f'{b}/cards_meta.json')):
            isctx=p['char'] in '日曰己已巳'
            if which=='blind' and not isctx: ps.append(p)
    if which=='ctxhigh':
        un={(r['book'],r['id']) for r in json.load(open('llm_ctx_out.json')) if r['ai'] is None or (r['conf'] or 0)<0.8}
        for b in ['hanshu','mbj']:
            ps+=[p for p in json.load(open(f'{b}/cards_meta.json')) if (b,p['id']) in un]
    mode='blind' if which=='blind' else 'ctx'; eff='medium' if which=='blind' else 'high'
    out=[]; ti=to=0
    with cf.ThreadPoolExecutor(6) as ex:
        for p,(j,u) in zip(ps,ex.map(lambda p:call(p,mode,eff),ps)):
            ti+=u['input_tokens']; to+=u['output_tokens']; out.append(dict(book=p['book'],id=p['id'],machine=p['char'],ai=j.get('char'),conf=j.get('conf'),kind=j.get('kind'),why=j.get('why')))
    json.dump(out,open(f'llm_{which}.json','w'),ensure_ascii=False,indent=0)
    print(which,len(out),ti,to,'USD',round(ti*4/1e6+to*20/1e6,3))
