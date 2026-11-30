import json,glob,os,sys,anthropic
MEAN={'mb','jys','rr','zy','rm','dt','ry','wm','mz'}
cells=[]
for f in sorted(glob.glob('/home/user/run/G2/2/char_decide/p*.json')):
  d=json.load(open(f))['char_decide']
  for col in d['columns']:
    for c in col['chars']:
      if c.get('admit'): continue
      ev=c['evidence']; g=ev.get('group') or {}; vc=ev.get('vis_ctx',{}); ref=vc.get('ref','')
      r=c.get('pending_reason')
      cand=None
      if g.get('id') in MEAN: cand=list(g['members'])
      elif r=='hard_pair': cand=list(dict.fromkeys((c.get('pending_reason_detail') or '').replace('/','')))
      elif r in ('ref_ocr_diff','ref_gap') and ref and ref!=c['char']: cand=[c['char'],ref]
      if not cand: continue
      cells.append({'id':c['id'],'machine':c['char'],'ref':ref,'cands':cand,'left':vc.get('left',''),'right':vc.get('right',''),'reason':r})
print(len(cells),file=sys.stderr)
if len(sys.argv)>1 and sys.argv[1]=='count': sys.exit()
SYS=("你在校《脈經》（晉王叔和撰，明翻刻宋何大任本）的刻本文字。每条给出某个字位的左右上下文（机器读出，可能有个别错字，□是没读出）、"
"机器读的字、参校本（四部叢刊元刊本录文）在这位的字、候选字。请只按文意判断这个字位应是哪个候选字。"
"规则：①只能从候选里选；②若候选彼此只是异体或同一个词的不同写法（如 遲/遟、脉/脈、凈/淨），文意判不了，kind 填 form，pick 留空；"
"③文意明确只能是某一个字才算 sure；有两读都通、上下文残缺、或要看字形才能定的填 unsure；④参校本可能与底本异文，不要盲从。reason 用不超过 20 个汉字。")
SCHEMA={"type":"object","properties":{"answers":{"type":"array","items":{"type":"object","properties":{
 "id":{"type":"string"},"kind":{"type":"string","enum":["context","form"]},"pick":{"type":"string"},
 "sure":{"type":"boolean"},"reason":{"type":"string"}},"required":["id","kind","pick","sure","reason"],"additionalProperties":False}}},
 "required":["answers"],"additionalProperties":False}
client=anthropic.Anthropic(api_key=os.environ['GUJI_ANTHROPIC_API_KEY'])
out=open('/home/user/run/llm/answers.jsonl','a'); done={json.loads(l)['id'] for l in open('/home/user/run/llm/answers.jsonl')} if os.path.getsize('/home/user/run/llm/answers.jsonl') else set()
todo=[c for c in cells if c['id'] not in done]
usage={'in':0,'out':0}
for i in range(0,len(todo),15):
  batch=todo[i:i+15]
  lines=[f"{c['id']}｜上文：{c['left'][-20:]}【？】下文：{c['right'][:20]}｜机器：{c['machine']}｜参校本：{c['ref'] or '无'}｜候选：{'、'.join(c['cands'])}" for c in batch]
  r=client.beta.messages.create(model="claude-opus-5-5",max_tokens=16000,system=SYS,
     betas=["server-side-fallback-2026-07-01"],fallbacks="default",
     output_config={"effort":"medium","format":{"type":"json_schema","schema":SCHEMA}},
     messages=[{"role":"user","content":"\n".join(lines)}])
  if r.stop_reason=='refusal': print('refusal',batch[0]['id'],file=sys.stderr); continue
  usage['in']+=r.usage.input_tokens; usage['out']+=r.usage.output_tokens
  txt=next(b.text for b in r.content if b.type=='text'); ans={a['id']:a for a in json.loads(txt)['answers']}
  for c in batch:
    a=ans.get(c['id']); 
    if a: out.write(json.dumps({**c,**{'llm':a},'model':r.model},ensure_ascii=False)+'\n'); out.flush()
  print(i+len(batch),usage,file=sys.stderr)
cost=usage['in']/1e6*4+usage['out']/1e6*20
print('usage',usage,'cost_usd',round(cost,3),file=sys.stderr)
json.dump({**usage,'cost_usd':cost},open('/home/user/run/llm/usage.json','w'))
