import json,glob,os,collections,sys,datetime
W='/home/user/w'; OUT=sys.argv[1]; TODAY='2026-11-29'
TITLE={'SGReNBe1wd4ZPvvepu3xTU':'脉经册01字形快审（11-18 一版）','TokD3xDUNzLxKGTc7PBVbj':'脉经册01字形快审二版（11-18）',
'PVLPqCW3sVCReZqtoioRcm':'脉经册01第三轮快审（11-18）','Ts3Q1EN4EUASTegXGZhgsi':'脉经册01第三轮高把握（11-18）',
'YP72F7mHAJYNHain8f3zR1':'脉经册01第三轮低把握（11-18）','7nPJZ29sSdvYDXko3hyJZy':'脉经册02–04字形快审（11-18）',
'UsDhkobjTEErGMrF6WDPHx':'脉经册05–06字形快审（11-18）','L8ZtraAAgCWLpqhgQQnRqv':'码位定夺（11-18，字对级）',
'SbZiiBD481NuPdwvsUJGaq':'码位组快审（11-18）','LRRUJ9atAkHWvu3iNdR4jo':'字形快审表（11-19）','Us1ZQKit2gDAM1MTRc4KNc':'一字一卡（11-19）',
'TUFVfvdgDeSFqV8fRba5CT':'切分归因看图（11-19，列级）','F9qjrPdXLfFVsDqaSPqoGX':'字形快审表（11-20）','QJtDPdiTn3i1S5Fh8Z8uhR':'字形快审表（11-20）',
'Lku9SVd3xqbKF9VPSg8qca':'一字一卡（11-20）','VoNEYjXnQHVzcDcLJJeniC':'一字一卡（11-20 晚）'}
E_=json.load(open(f'{W}/events_human.json'))
keys=collections.defaultdict(set)
for x in E_:
    ev=json.loads(x['raw']); keys[ev['target'].get('key')].add(ev['batch'])
G={g['instance_id'][3:]:g['patch_sha'] for g in json.load(open(f'{W}/glyph_human.json'))}
summary=[];items=[]
for aid,title in TITLE.items():
    for coll in sorted(glob.glob(f'{W}/art/{aid}/*/')):
        cn=coll.rstrip('/').split('/')[-1]
        if cn=='page': continue
        docs=sorted([json.load(open(f)) for f in glob.glob(coll+'*.json')],key=lambda d:str(d.get('id') or d.get('key') or ''))
        os.makedirs(f'{OUT}/artifacts-raw',exist_ok=True)
        with open(f'{OUT}/artifacts-raw/{aid}.{cn}.jsonl','w') as f:
            for d in docs: f.write(json.dumps(d,ensure_ascii=False)+'\n')
        cells=[d for d in docs if d.get('page_type') in ('char_grid','char_card') and d.get('id') and ':' in d['id'] and not d.get('ids')]
        miss=[d for d in cells if d['id'] not in keys]
        summary.append({'artifact':f'https://claude.ai/artifact/{aid}','title':title,'collection':cn,'docs':len(docs),
            'cell_docs':len(cells),'cell_docs_in_central_events':len(cells)-len(miss),'cell_docs_not_in_central':len(miss)})
        for d in miss:
            if d.get('page_type')=='char_grid':
                if d.get('bad'): exp={'verdict':'wrong','machine_char_rejected':d.get('pre')}
                else: exp={'verdict':'char','char':d.get('pick') or d.get('pre')}
            else:
                v=str(d.get('v') or '')
                exp={'verdict':'char','char':v[5:]} if v.startswith('pick:') else {'verdict':v or None}
            k=d['id']
            items.append({'id':f'mj:art:{aid[:8]}:{k}','anchor':{'ws':'99k3i35yww','book_old':k.split(':')[0],'key_at_label':k,
                'key_kind':'patch_sha' if k in G else 'cell_key_only','patch_sha':G.get(k),
                'note':'标注页当时的旧格号（册号两位旧写法），切分后格号已变；u 待补'},
              'input':{'machine_char':d.get('pre'),'card':d.get('card'),'page_type':d.get('page_type'),'tpl_version':d.get('tpl_version')},
              'expected':exp,'label_origin':'human','by':'Sheldon',
              'labeled_at':datetime.datetime.utcfromtimestamp(d['t']/1000).strftime('%Y-%m-%dT%H:%M:%SZ') if d.get('t') else None,
              'stratum':title,'status':'stale','source':{'artifact':f'https://claude.ai/artifact/{aid}','collection':cn},
              'history':[{'ts':TODAY,'change':'created','why':'Artifact 里有、中心库人裁事件里按格号找不到的标注，原样收存'}]})
json.dump(summary,open(f'{OUT}/artifacts-raw/index.json','w'),ensure_ascii=False,indent=1)
with open(f'{OUT}/artifact-only/items.jsonl','w') if os.makedirs(f'{OUT}/artifact-only',exist_ok=True) is None else None as f:
    for i in items: f.write(json.dumps(i,ensure_ascii=False)+'\n')
for s in summary: print(s['title'],s['collection'],s['docs'],s['cell_docs'],s['cell_docs_not_in_central'])
print('artifact-only',len(items),collections.Counter(i['expected']['verdict'] for i in items))
