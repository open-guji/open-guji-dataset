"""快审页红格 → 详细页（gold_sample check 版：整列图＋上下文＋机器字＋两个候选字）。
用法：python3 build_detail.py readback.json mach.json out.html"""
import json,sys
sys.path.insert(0,'/home/user/guji-manager')
from guji_manager.review_pages import build as B
rb=json.load(open(sys.argv[1])); mach=json.load(open(sys.argv[2])); out=sys.argv[3]
red=[d['data']['id'] for d in rb if d['id'].startswith('i_') and d['data'].get('bad')]
bk={'sgz':'三国志','hs':'汉书','hhs':'后汉书'}
items=[]
for k in ['sgz','hs','hhs']:
    D=json.load(open(f'old/{k}.D.json'))
    for it in D['items']:
        if it['id'] in red:
            it=dict(it); it['pre']=mach[k][it['id']]; items.append(it)
assert len(items)==len(red),(len(items),len(red))
hint=("这是快审页里你点红的 15 格。每格先看左边字块图（红框＝本格）和右边整列原图、上文下文；"
      "「机器答案」＝快审页上给你看的那个字。机器字对点「对」；不对点「错（填字）」并填正确的字，没有此字在备注写 IDS；"
      "切坏了或看不清点「看不清」，原因写备注。必须每格都点。")
r=B.build('gold_sample',items,'三史金标详细页',out,per_page=20,mode='check',hint=hint,fonts=['/usr/share/fonts/opentype/unifont/unifont.otf']+B.auto_fonts())
print(r,len(items))
