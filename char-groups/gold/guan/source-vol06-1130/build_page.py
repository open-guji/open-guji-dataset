# -*- coding: utf-8 -*-
"""殿本 06 官宫定字金标页（CV4，11-30）。按机器定字聚类，全对不点、点错的。
用法：build_page.py <products/06> <页图目录> <out.html> <cards.jsonl>"""
import sys, json, glob, random, base64, collections, hashlib
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, '/home/user/open-guji-cv/.claude/skills/review-artifact/scripts')
from review_shell import render
P, SRC, OUT, CARDS = sys.argv[1:5]
G = set('官宫宮'); TITLE = "殿本 06 官宫 定字核对"; KEY = "cv4-guan-vol06-v1"
rnd = random.Random(1130)
sa, gm, ar, bb = {}, {}, {}, {}
for f in glob.glob(f'{P}/seed_admit/p*.json'):
    for c in json.load(open(f))['seed_admit']['columns']:
        for ch in c['chars']: sa[ch['id']] = dict(ch, col=c.get('col'))
for f in glob.glob(f'{P}/glyph_match/p*.json'):
    for c in json.load(open(f))['glyph_match']['columns']:
        for ch in c.get('chars', []): gm[ch['id']] = ch
for f in glob.glob(f'{P}/align_ref/p*.json'):
    for x in json.load(open(f))['align_ref']['chars']: ar[x['id']] = x
for f in glob.glob(f'{P}/cell_shrink/p*.json'):
    for c in json.load(open(f))['char_index']['columns']:
        for ch in c['chars']: bb[ch['id']] = ch['bbox_page']
raw = json.load(open(f'{P}/_raw_index.json'))
members, ctrl = [], []
for i, s in sa.items():
    if i not in bb: continue
    top3 = [c[0] for c in gm.get(i, {}).get('candidates', [])[:3]]
    if s.get('char') in G or ar.get(i, {}).get('align_char') in G: members.append(i)
    elif any(c in G for c in top3): ctrl.append(i)
ctrl = sorted(ctrl); ctrl = rnd.sample(ctrl, 12)
def key(i): p, c, s = i.split(':')[1:4]; return int(p), int(c), s
members.sort(key=key); ctrl.sort(key=key)
def grp(i):
    if i in ctrl: return '其他字（对照）'
    return {'官': '官', '宫': '宫', '宮': '宫'}.get(sa[i].get('char'), '其他字（对照）')
order = sorted(members, key=lambda i: ({'官': 0, '宫': 1}.get(grp(i), 2), key(i))) + ctrl
def png(g):
    g = np.where(g > 232, 255, (g // 16) * 16).astype(np.uint8)
    return 'data:image/png;base64,' + base64.b64encode(cv2.imencode('.png', g, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes()).decode()
rows, imgs, cur = [], {}, None
with open(CARDS, 'w', encoding='utf-8') as fo:
    for k, i in enumerate(order, 1):
        n = int(i.split(':')[1]); g = cv2.imread(f'{SRC}/{n}.png', 0); H, W = g.shape
        x0, y0, x1, y1 = bb[i]; X0, X1, Y0, Y1 = int(W - x1), int(W - x0), int(y0), int(y1)
        t = g[max(0, Y0-6):Y1+6, max(0, X0-6):X1+6]
        t = cv2.resize(t, (120, max(60, int(120*t.shape[0]/t.shape[1]))), interpolation=cv2.INTER_AREA)
        pad = int((Y1-Y0)*1.0); px = int((X1-X0)*0.6)
        ctx = g[max(0, Y0-pad):Y1+pad, max(0, X0-px):X1+px]
        s_ = 150/ctx.shape[0]; ctx = cv2.resize(ctx, None, fx=s_, fy=s_, interpolation=cv2.INTER_AREA)
        imgs['t:'+i] = png(t); imgs['c:'+i] = png(ctx)
        gg = grp(i); rows.append(dict(id=i, loc=f"第{n}页 第{i.split(':')[2]}列", g=gg))
        s = sa[i]; ev = s.get('evidence') or {}
        fo.write(json.dumps(dict(id=i, book='96mid1ogzk', vol='06', cluster=gg, control=(i in ctrl), machine_char=s.get('char'), admit=s.get('admit'), channel=s.get('channel'),
            ref_char=ar.get(i, {}).get('align_char'), cands3=gm.get(i, {}).get('candidates', [])[:5], page=n, page_img=f'{n}.png', content_sha=raw.get(f'{n}.png', {}).get('sha256'),
            bbox_page_raw_top_right=bb[i], order=k), ensure_ascii=False) + '\n')
V = [("g", "官", "ok"), ("gg", "宫", "ochre"), ("o", "其他字", "zhu"), ("idk", "拿不准", "sunk")]
CSS = """.card{background:var(--surface);border:1px solid var(--rule);border-left:3px solid transparent;border-radius:3px;padding:8px 10px;box-shadow:var(--shadow)}
.gh{margin:14px 0 4px;font:600 15px var(--sans);color:var(--ink)}.gh small{color:var(--faint);font-weight:400}
.pics{display:flex;gap:8px;align-items:flex-start}.pics .t{width:120px;flex:none;background:#fff;border:1px solid var(--rule)}.pics .c{height:150px;max-width:calc(100% - 130px);object-fit:contain;background:#fff;border:1px solid var(--rule)}
.loc{font-size:11px;color:var(--faint);margin:4px 0 0;font-family:var(--mono)}
.verdicts{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:8px}
.verdicts button{min-height:44px;border:1px solid var(--rule-hard);border-radius:3px;background:var(--surface);color:var(--ink);font:500 15px var(--sans);cursor:pointer}
.verdicts button[aria-pressed="true"]{color:var(--on-solid);border-color:transparent}
""" + "".join(f'.card[data-v="{v}"]{{border-left-color:var(--{c})}}\n.verdicts button.{v}[aria-pressed="true"]{{background:var(--{c})}}\n' for v, _, c in V)
PAGE_JS = r"""
const VERDICTS = __V__;
const BODY = `
<header class="top"><div class="top-in"><span class="brand">__T__</span><span class="save" id="save">本机</span><span class="count" id="count">0 / 0</span></div><div class="bar"><i id="prog"></i></div></header>
<div class="wrap">
 <details class="intro" id="intro" open><summary>怎么标（约 5 分钟，全对不用点）</summary>
  <p>下面按<b>机器定的字</b>分成三堆：官、宫、其他字（对照，机器没定成官宫）。每张卡左边是这一格特写，右边是原页位置。</p>
  <p><b>只看刻形</b>：官＝宀下是「𠂤」（中间一竖断开、不成两个口）；宫＝宀下两个口叠起来（呂）。宮、宫都点「宫」。</p>
  <p><b>机器定的字对，就不用点</b>；不对才点它真正是的那个：官／宫／其他字（写了别的字）／拿不准。点错再点一次取消。进度自动存回本页。</p></details>
 <div class="ctrl"><div class="seg" id="filter"><button data-f="all" aria-pressed="true">全部</button><button data-f="done" aria-pressed="false">已点（改判）</button></div><button class="ghost" id="copy">复制</button><button class="ghost" id="reset">清空</button></div>
 <div class="list" id="list"></div></div>
<div class="sheet" id="sheet" hidden><div class="sheet-in"><h2>裁决结果</h2><p id="sheet-note"></p><textarea id="sheet-text" readonly></textarea><div class="row"><button class="ghost" id="sheet-copy">复制</button><button class="ghost" id="sheet-close">关闭</button></div></div></div>`;
const rowId = r => r.id;
function card(r){
  const v = verdictOf(r.id);
  const btn = ([k, t]) => `<button class="${k}" data-v="${k}" aria-pressed="${v===k}">${t}</button>`;
  const head = (window.__last !== r.g) ? `<h3 class="gh">机器定：${r.g}</h3>` : '';
  window.__last = r.g;
  return head + `<article class="card" data-id="${r.id}"${v ? ` data-v="${v}"` : ''}>
   <div class="pics"><img class="t" data-src="t:${r.id}" alt=""><img class="c" data-src="c:${r.id}" alt=""></div>
   <p class="loc">${esc(r.loc)}</p>
   <div class="verdicts">${VERDICTS.map(btn).join('')}</div></article>`;
}
let filter='all';
function visibleRows(){ window.__last=null; if(filter==='all') return D.rows; return D.rows.filter(r=>!!verdictOf(r.id)); }
document.addEventListener('click', e=>{ const b=e.target.closest('#filter button'); if(!b) return; filter=b.dataset.f; [...b.parentElement.children].forEach(x=>x.setAttribute('aria-pressed',String(x===b))); draw(); });
function afterVerdict(){}
function payload(){ return D.rows.filter(r=>verdictOf(r.id)).map(r=>JSON.stringify({id:r.id,verdict:verdictOf(r.id)})).join('\n'); }
""".replace('__V__', json.dumps([[v, t] for v, t, _ in V], ensure_ascii=False)).replace('__T__', TITLE)
html = render(TITLE, KEY, verdicts={}, css=CSS, page_js=PAGE_JS, payload={"rows": rows, "imgs": imgs})
Path(OUT).write_text(html, encoding='utf-8')
print(OUT, len(html)//1024, 'KB', collections.Counter(r['g'] for r in rows))
