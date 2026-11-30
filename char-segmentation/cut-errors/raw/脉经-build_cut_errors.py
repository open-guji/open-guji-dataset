import json,csv,re
DS='/home/user/open-guji-dataset/decide-bench/book-human/99k3i35yww'
rows=[]
def add(**k): rows.append(k)
def typ(s):
    s=s or ''
    for pat,t in (('并|並|合成|粘|挤|21 字|21字|過高|过高|MERGED','并字'),('劈|拆|分成','劈字'),('列尾|列首|列端|CLIP|漏切|Fend|head|tail|尾','列端切错'),('抹笔|丢笔|缺笔|丟笔','丢笔'),('错位|下移|上移|整列|串','整块切错')):
        if re.search(pat,s): return t
    return ''
# 1 dataset 人标
for sub,src in (('v2-quick-1129','dataset #159 快审 11-29'),('v2-clean-1130','dataset #206 干净列快审 11-30'),('vol1-u','dataset #159 第1册网站人裁'),('events-no-u','dataset #159 中心库人裁（旧格号）'),('artifact-only','dataset #159 旧标注页（旧格号）')):
    for l in open(f'{DS}/{sub}/items.jsonl'):
        r=json.loads(l); v=r['expected'].get('verdict')
        if v not in ('seg','seg_defect'): continue
        a=r['anchor']; key=a.get('key_now') or a.get('key_at_label')
        p=key.split(':'); bk=a.get('book') or str(int(a.get('book_old','0')))
        add(书='脉经',册=bk,页=p[1],列=p[2],格=p[3] if len(p)>3 else '',u=a.get('u',''),错误类型='',粒度='格',来源=src,人核='是',
            备注=('旧格号（切分已变，u 待补）' if a.get('key_kind')=='cell_key_only' else '')+(('；人给字 '+r['expected']['char']) if r['expected'].get('char') else ''))
# 2 钉子列
for l in open('/root/.guji-data/main/99k3i35yww/feedback/verdicts/char-segmentation/manual-cells/items.jsonl'):
    if not l.strip(): continue
    x=json.loads(l); a=x['anchor']; why=x['history'][0].get('why','')
    add(书='脉经',册=a['book'],页=a['page'],列=a['col'],格='',u='',错误类型=typ(why),粒度='列',来源='中心库 manual-cells 钉子',
        人核='第1册部分经 Sheldon 看图认可；第2册 MJ 看图定',备注=why.replace('\t',' ')[:120])
# 3 seg check（机器筛查，未人核）
for r in csv.DictReader(open('/home/user/run/segcheckG6/列清单.tsv'),delimiter='\t'):
    if r['处置'] not in ('需钉子','cv丢笔'): continue
    b,p,c=r['列'].split(':')
    add(书='脉经',册=b,页=p,列=c,格='',u='',错误类型='丢笔' if r['处置']=='cv丢笔' else typ(r['各项']),粒度='列',来源='seg check 第2册现 main cv0.10.5-pin75（机器筛查）',人核='否',备注=r['各项'][:120])
F=['书','册','页','列','格','u','错误类型','粒度','来源','人核','备注']
with open('/mnt/project-files/maijing-cut-errors/脉经切分错正例.tsv','w') as f:
    w=csv.DictWriter(f,F,delimiter='\t'); w.writeheader(); w.writerows(rows)
import collections
print(collections.Counter((r['来源'],r['粒度']) for r in rows))
print(collections.Counter(r['错误类型'] for r in rows))
cells=[r for r in rows if r['粒度']=='格']; cols={(r['册'],str(r['页']),str(r['列'])) for r in rows}
hc={(r['册'],str(r['页']),str(r['列'])) for r in rows if r['人核']!='否'}
print('格',len(cells),'人核格',sum(r['人核']=='是' for r in cells),'列(去重)',len(cols),'不含机器筛查',len(hc))
