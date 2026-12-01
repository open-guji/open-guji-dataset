import json, base64, sys, os, re, urllib.request
KEY=os.environ['GUJI_ANTHROPIC_API_KEY']; BASE=os.environ.get('ANTHROPIC_BASE_URL','https://api.anthropic.com').rstrip('/')
MODEL='claude-opus-5-5'
BOOKNAME={'hanshu':'《漢書》（四庫全書文淵閣本）','mbj':'《朱楓林集》（明萬曆刻本，明人別集）'}
def ask(p):
    cands = '日、曰' if p['char'] in '日曰' else '己、已、巳'
    img=base64.b64encode(open(p['img'],'rb').read()).decode()
    txt=(f"这是{BOOKNAME[p['book']]}影印页上的一个字格，机器认作「{p['char']}」。请按字形和文意在 {cands} 中判定这一格实际是哪个字。"
         f"此类字形近或相同，刻形无法区分时以文意为准（日＝太阳、日子；曰＝说、叫作；己＝自己、天干；已＝已经、停止；巳＝地支）。\n"
         f"前文（机器识读，可能有错）：{p['left']}\n后文：{p['right']}\n"
         '只输出 JSON：{"char":"…","conf":0到1的小数,"why":"一句话依据"}。无法判断时 char 填 null。')
    body=dict(model=MODEL,max_tokens=3000,thinking={'type':'adaptive'},output_config={'effort':'medium'},
      messages=[{'role':'user','content':[{'type':'image','source':{'type':'base64','media_type':'image/png','data':img}},{'type':'text','text':txt}]}])
    r=urllib.request.Request(BASE+'/v1/messages',data=json.dumps(body).encode(),headers={'x-api-key':KEY,'anthropic-version':'2023-06-01','content-type':'application/json'})
    d=json.load(urllib.request.urlopen(r,timeout=300))
    t=''.join(b.get('text','') for b in d['content'] if b['type']=='text')
    m=re.search(r'\{.*\}',t,re.S); j=json.loads(m.group(0))
    return j,d['usage']
if __name__=='__main__':
    tot_in=tot_out=0; out=[]
    lim=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
    for b in ['hanshu','mbj']:
        for p in json.load(open(f'{b}/cards_meta.json')):
            if p['char'] not in '日曰己已巳' or len(out)>=lim: continue
            j,u=ask(p); tot_in+=u['input_tokens']; tot_out+=u['output_tokens']
            out.append(dict(book=b,id=p['id'],page=p['page'],vol=p['vol'],machine=p['char'],ai=j.get('char'),conf=j.get('conf'),why=j.get('why'),usage=u))
            print(len(out),p['char'],j,flush=True)
    cost=tot_in*4/1e6+tot_out*20/1e6
    json.dump(out,open('llm_ctx_out.json','w'),ensure_ascii=False,indent=0)
    print('tokens in/out',tot_in,tot_out,'cost USD',round(cost,3))
