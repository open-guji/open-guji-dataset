import json,glob,csv,re,collections
F='/root/.guji-data/main/995ejelvk0/feedback'; Q='/mnt/project-files/qtw-tools'
rows=[]  # dict
def add(cell,typ,src,who,verdict='',note=''):
    cell=cell.replace('995ejelvk0:','')
    rows.append(dict(cell=cell,typ=typ,src=src,who=who,verdict=verdict,note=note))
qmap={'truncated':'字块残缺（切进字里）','merged':'并字','split':'劈字','clipped':'字块残缺（切进字里）'}
# S1/S2 events
for f in sorted(glob.glob(F+'/events/*.jsonl')):
    if f.endswith('~u.jsonl'): continue
    for l in open(f):
        try:d=json.loads(l)
        except: continue
        p=d.get('payload') or {}; t=d.get('target') or {}
        if d.get('actor')!='user' or not t.get('key'): continue
        if p.get('v')=='seg_defect':
            add(t['key'],qmap.get(p.get('quality'),''),'网站／标注页点「切分有问题」：'+f.split('/')[-1],(p.get('by') or d.get('reviewer') or 'Sheldon'),'',p.get('note') or ('quality='+p['quality'] if p.get('quality') else ''))
        elif d.get('kind')=='glyph_audit' and '切分残缺' in (p.get('source') or ''):
            add(t['key'],'字块残缺（切进字里）','字形库自检，Sheldon 11-17 判切分残缺：'+f.split('/')[-1],'Sheldon')
# S3
for fn in glob.glob(Q+'/pending-2026-11-21-0*四层/层2-Sheldon点选结果.tsv'):
    for r in csv.DictReader(open(fn),delimiter='\t'):
        if (r.get('Sheldon') or '').startswith('seg'): add(r['cell'],'','层2 标注页 Sheldon 点「切分有问题」：'+fn.split('/')[-2],'Sheldon',r.get('备注',''))
# S4/S5 with seg-line verdict
def verdicts(fn,col):
    return {r['cell']:(r.get(col) or '')+(' '+r['处理'] if r.get('处理') else '')+(' '+r['备注'] if r.get('备注') else '') for r in csv.DictReader(open(fn),delimiter='\t')}
v1=verdicts(Q+'/pending-2026-11-26-ms3/层2-切分有问题-切分线判.tsv','判')
for r in csv.DictReader(open(Q+'/pending-2026-11-26-ms3/层2-切分有问题-交切分线.tsv'),delimiter='\t'):
    add(r['cell'],'','层2 标注页 Sheldon 点「切分有问题」：pending-2026-11-26-ms3','Sheldon',v1.get(r['cell'],''))
v2=verdicts(Q+'/pending-2026-11-26-ms3/层2-高把握点坏38-切分线判.tsv','切分')
for r in csv.DictReader(open(Q+'/pending-2026-11-26-ms3/层2-高把握点坏38-交切分线.tsv'),delimiter='\t'):
    add(r['cell'],'','层2 快审页 Sheldon 点坏（切分有问题或认不出，没分开）：pending-2026-11-26-ms3','Sheldon',v2.get(r['cell'],''))
for r in csv.DictReader(open(Q+'/字形-A2-1115/认不出14格与切分3格.tsv'),delimiter='\t'):
    if r['Sheldon']=='切分有问题': add(r['cell'],'','字形 A2 页 Sheldon 点「切分有问题」：字形-A2-1115','Sheldon')
# dedupe by cell, merge sources
by=collections.OrderedDict()
for r in rows:
    k=r['cell']
    if k in by:
        o=by[k]
        for f in ('typ','verdict','note'):
            if not o[f] and r[f]: o[f]=r[f]
        if r['src'] not in o['src']: o['src']+='；'+r['src']
    else: by[k]=dict(r)
# u lookup
uid={}
for r in by.values():
    vol=r['cell'].split(':')[0]
    if vol not in uid:
        m={}
        try:
            for l in open(f'{F}/uid/{vol}.jsonl'):
                d=json.loads(l); m.update(d['map'])
        except FileNotFoundError: pass
        uid[vol]=m
    r['u']=uid[vol].get(r['cell'],'')
# ledger columns
led=[]
for r in csv.DictReader(open('/home/user/ai-team/domain/CV/A22/切分根因台账.tsv'),delimiter='\t'):
    if r['书']!='全唐文': continue
    for c in re.findall(r'\b(\d{3}:\d+:\d+(?::\d+[ab]?)?)\b',r['涉及'] or ''):
        led.append(dict(cell=c,typ=r['根因'][:60],src='切分根因台账 '+r['根因号']+'（'+(r['来源'] or '')+'）',who='切分线看图',verdict=r['状态'][:40],note='',u=''))
led=[x for x in led if x["cell"] not in by]
out=open('全唐文-切分错正例.tsv','w')
out.write('书\t书id\t册\t页\t列\t格号\tu\t粒度\t错误类型\t来源\t谁标\t切分线复核\t备注\n')
n=collections.Counter()
for r in list(by.values())+led:
    parts=r['cell'].split(':')
    gran='格' if len(parts)==4 else '列'
    n[gran]+=1
    out.write('\t'.join(['全唐文','995ejelvk0',parts[0],parts[1],parts[2],parts[3] if len(parts)==4 else '',str(r['u']),gran,r['typ'],r['src'],r['who'],r['verdict'],r['note']]).replace('\n',' ')+'\n')
print(n, len({tuple(r['cell'].split(':')[:3]) for r in list(by.values())+led}))
