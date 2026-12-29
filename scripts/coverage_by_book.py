#!/usr/bin/env python3
"""每书 × 四大步小步的金标覆盖表（CV0 标注调度维护）。

用法：python3 scripts/coverage_by_book.py > COVERAGE.md
口径：只数「人标或人核过」的有效条目——label_origin 不是 silver/ai*/align/vision/synth/model_visual，
status 不是 draft/needs_fix/fixed_pending/stale/uncertain/retired/void（void＝作废条，如认不出、非缺陷的切分点选）。cut-bench 按列数，其余按条（格／页／列，见分片 README）。
小步与分片的对应以 STEP_MAP.md 为准；新增分片时在下面 STEPS 里补一行。
"""
import collections, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = ['殿本', '史記', '汉书', '三国志', '后汉书', '全唐文', '脈經', '朱楓林集', '北行']
IDS = [('988g89tszv', '汉书'), ('988g44mdch', '三国志'), ('988g25ri0x', '后汉书'), ('98y6h42f41', '朱楓林集'), ('988g7gsqhd', '北行'), ('99k3i35yww', '脈經'),
       ('995ejelvk0', '全唐文'), ('988g3f0wsu', '史記'), ('96mid1ogzk', '殿本')]
CUTBENCH_DIR = {'dianben': '殿本', 'shiji': '史記', 'hanshu': '汉书', 'qtw': '全唐文', 'maijing': '脈經', 'mbj': '朱楓林集'}
NOT_GOLD_ORIGIN = re.compile(r'^(silver|ai|ai_vision|ai_audit|align|vision|synth|model_visual)$')
NOT_ACTIVE = {'draft', 'needs_fix', 'fixed_pending', 'stale', 'uncertain', 'retired', 'void'}

# 自动生成的大表（形近对全量等），不算人标金标
EXCLUDE = {'glyph-match/nearform-qtw', 'char-ocr'}

STEPS = [
    ('1a 页面预检', ['page-survey']),
    ('1b 版框界行', ['layout', 'border-detection/*']),
    ('1b 闸·页型', ['page-type']),
    ('1b／2d 表格页', ['table/*']),
    ('1c 印章', ['seal-box']),
    ('2a 拉直', ['page-geometry', 'char-segmentation/column-warp']),
    ('2b 字带左右边', ['char-segmentation/band-ink', 'char-segmentation/side-rule', 'char-segmentation/cut-lr-frame']),
    ('2c 列端字', ['char-segmentation/cut-frame', 'char-segmentation/frame-end-crop', 'char-segmentation/frame-recall/*',
                'char-segmentation/column-end-class', 'char-segmentation/frame-strip', 'char-segmentation/stain-ruler/*',
                'char-segmentation/cut-frame-train']),
    ('2d 字间切分（cut-bench 列）', ['@cut-bench']),
    ('整页字金标（cut-bench 字，human＋agree）', ['@cut-bench-chars']),
    ('2d 字间切分（其他）', ['cut-lattice', 'char-segmentation/book-columns/*', 'char-segmentation/column-counts',
                       'char-segmentation/touching-cuts-rev5', 'char-segmentation/column-level', 'char-segmentation/cut-foreign']),
    ('2d 切错正例', ['char-segmentation/cut-errors']),
    ('2 出口闸·格级（人点格＋人钉列挖出的格，与 cut-foreign 有 66 格重叠）', ['char-segmentation/cut-gate-cells/*']),
    ('2e 字框压缩', ['char-segmentation/shrink-ink', 'char-segmentation/denoise', 'char-segmentation/instances']),
    ('3a 字形库匹配', ['glyph-match/*']),
    ('3b 形近字组', ['char-groups/*', 'char-groups/gold/*', 'char-groups/labels/*', 'char-normalization/codepoint-qtw-995ejelvk0/*',
                 'human-review/qtw-995ejelvk0-pairs/*', 'human-review/pairkind-1121/*', 'near-form-guard/*',
                 'decide-bench/maijing/near-1202']),
    ('3c 按图候选', ['char-candidates', 'human-review/qtw-995ejelvk0/*', 'rare-char', 'rare-char/*']),
    ('3d 其他特征', ['cell-traits/gold/*']),
    ('4b 上下文', ['context-correction', 'context-correction/*/*', 'human-review/zm-wenyi-gold-1120/*', 'confusable-context',
                'decide-bench/context-rank/*']),
    ('4c 格况', ['decide-bench/cell-state/*']),
    ('定字 bench 冻结集（与上行有重叠）', ['decide-bench/small', 'decide-bench/large', 'decide-bench/maijing']),
    ('定字收尾', ['decide-bench/small', 'decide-bench/large', 'decide-bench/human-rulings/*', 'decide-bench/human-gold-1130/*',
              'decide-bench/book-human/*', 'decide-bench/book-human/*/*', 'decide-bench/shiji-multi/*', 'decide-bench/qtw-new',
              'rough-bench', 'decide-bench/new-books-1201/*', 'human-review/dz-pages-1202/v4',
              'human-review/sj-pick26-1202/*', 'decide-bench/sanshi-gold-1222']),
]


def book_of(text, default):
    t = text.lower()
    for k, n in IDS:
        if k in t:
            return n
    for k, n in [('史記', '史記'), ('全唐文', '全唐文'), ('脈經', '脈經'), ('脉经', '脈經'), ('后汉书', '后汉书'), ('後漢書', '后汉书'), ('三国志', '三国志'), ('三國志', '三国志'), ('汉书', '汉书'), ('漢書', '汉书'),
                 ('朱楓林', '朱楓林集'), ('北行', '北行')]:
        if k in text:
            return n
    if default:
        return default
    for tok in re.split(r'[\s:|/]+', t):
        if re.fullmatch(r'vol\d+', tok) or tok in ('siku-zongmu', 'dianben') or re.match(r'(outer|cols|head|bottom)', tok):
            return '殿本'
        if re.match(r'sj\d|shiji', tok): return '史記'
        if tok.startswith('qtw'): return '全唐文'
        if re.match(r'mj\d|maijing', tok): return '脈經'
        if tok.startswith('mbj'): return '朱楓林集'
        if tok.startswith('bx'): return '北行'
        if re.match(r'hs\d|hanshu', tok): return '汉书'
    return None


def path_default(rel):
    for k, n in IDS:
        if k in rel: return n
    for k, n in [('qtw', '全唐文'), ('shiji', '史記'), ('siku', '殿本'), ('maijing', '脈經'), ('mbj', '朱楓林集'), ('zm-', '殿本')]:
        if k in rel: return n
    return None


STALE = collections.Counter()


def count_items(rel):
    f = os.path.join(ROOT, rel, 'items.jsonl')
    if not os.path.exists(f):  # 部分分片用 cells.jsonl（如 glyph-match/openset-regress）
        f = os.path.join(ROOT, rel, 'cells.jsonl')
    if not os.path.exists(f):  # cut-gate-cells：一书一个 labels.jsonl
        f = os.path.join(ROOT, rel, 'labels.jsonl')
    c = collections.Counter()
    if not os.path.exists(f):
        return c
    pd = path_default(rel)
    for line in open(f, encoding='utf-8'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get('status') == 'stale' and not NOT_GOLD_ORIGIN.match(str(d.get('label_origin', ''))):
            STALE[rel] += 1
        if NOT_GOLD_ORIGIN.match(str(d.get('label_origin', ''))) or d.get('status') in NOT_ACTIVE:
            continue
        a = d.get('anchor') or {}
        t = ' '.join(str(x) for x in [a.get('ws', ''), a.get('workspace', ''), a.get('book_id', ''), d.get('book_title', ''),
                                      a.get('book', ''), d.get('book', ''), d.get('id') or d.get('query_id') or ''])
        c[book_of(t, pd) or '未知'] += 1
    return c


def count_cutbench():
    c = collections.Counter()
    for f in glob.glob(os.path.join(ROOT, 'char-segmentation/cut-bench/*/*.jsonl')):
        if not re.search(r'/[0-9]+-[0-9]{4}\.jsonl$', f):  # 只数逐页列文件，跳过 chars.jsonl 等
            continue
        b = CUTBENCH_DIR.get(os.path.basename(os.path.dirname(f)))
        for line in open(f, encoding='utf-8'):
            d = json.loads(line)
            if NOT_GOLD_ORIGIN.match(str(d.get('label_origin', ''))) or d.get('status') in NOT_ACTIVE:
                continue
            c[b] += 1
    return c


def count_cutbench_chars():
    # cut-bench/<书>/chars.jsonl：逐字金标，主指标只算 src∈{human,agree}
    c = collections.Counter()
    for f in glob.glob(os.path.join(ROOT, 'char-segmentation/cut-bench/*/chars.jsonl')):
        b = CUTBENCH_DIR.get(os.path.basename(os.path.dirname(f)))
        for line in open(f, encoding='utf-8'):
            d = json.loads(line)
            if d.get('src') in ('human', 'agree'):
                c[b] += 1
    return c


def main():
    rows = []
    for name, pats in STEPS:
        tot = collections.Counter(); shards = []
        for p in pats:
            if p == '@cut-bench-chars':
                tot += count_cutbench_chars(); shards.append('char-segmentation/cut-bench/*/chars.jsonl'); continue
            if p == '@cut-bench':
                tot += count_cutbench(); shards.append('char-segmentation/cut-bench'); continue
            for d in sorted(glob.glob(os.path.join(ROOT, p))):
                rel = os.path.relpath(d, ROOT)
                if rel in EXCLUDE:
                    continue
                c = count_items(rel)
                if c:
                    tot += c; shards.append(rel)
        rows.append((name, tot, shards))
    w = sys.stdout.write
    w('# 每书金标覆盖表\n\n> 由 `scripts/coverage_by_book.py` 生成，CV0「标注调度」维护，勿手改。口径见脚本头：只数人标／人核过的有效条目。\n'
      '> 「—」＝这一书在这一小步一条金标都没有（缺口）。小步与分片对应见 [STEP_MAP.md](STEP_MAP.md)。\n\n')
    w('| 小步 | ' + ' | '.join(BOOKS) + ' |\n|' + '---|' * (len(BOOKS) + 1) + '\n')
    for name, tot, _ in rows:
        w(f'| {name} | ' + ' | '.join(f'{tot[b]:,}' if tot[b] else '—' for b in BOOKS) + ' |\n')
    w('\n## 各小步计入的分片\n\n')
    for name, tot, shards in rows:
        unk = tot.get('未知', 0)
        w(f'- **{name}**：' + ('、'.join(f'`{s}`' for s in shards) or '无') + (f'（另有 {unk} 条认不出书）' if unk else '') + '\n')


# 已知缺口（bench 层面；人工维护，CV0 标注调度）
GAPS = [
    ('2026-12-28', '史記／汉书', '表格页分片 table 扩到两部书 23 张表：bench 用 165 页（调参 85、验收 80），另有 1494 页备选，共 15.7 万字。'
     '逐格与维基参校、机器独立认字、漏墨叠框核过，没核上的约 2.4% 格不计分；人没有逐字校，label_origin=vision，所以上表记 0。仍缺：别的书、族譜一类表式。'),
    ('2026-12-27', '史記', '表格页分片 table 起步：08 册 109–112 四页（454 字、144 格），看图录的、用户看过预览说很准，但没逐字校，label_origin=vision，所以上表记 0。'
     '仍缺：虚线年表、合并格、双行注、别的书。'),
    ('2026-12-22', '汉书／三国志／后汉书', '三史放行字抽样金标 decide-bench/sanshi-gold-1222 1.0.0（#423），每书 104 格共 312 格，计入「定字收尾」。'
     '注意：其中 292 格是用户看着机器字、没点红就算对的（快审页全对），有锚定偏差（倾向认同机器字），不宜单独拿来量机器准确率；'
     '其余 20 格是逐格选字（详细页 15、旧盲选 5）。后汉书 05:25:6:10 熹、05:51:1:1a 平 用户注「切分錯」，字对，已转 CV2 作切分样本。'),
    ('2026-12-02', '脈經', '定字测试集已冻结（decide-bench/maijing v1.0.0，#319，册 1 59 页 1,520 格，全取自人裁）。仍缺：'
     '①形近组：12-02 形近簇页＋选字页补 274 格（decide-bench/maijing/near-1202，maijing 1.1.1），15 组里 9 组到 30 格；'
     '仍缺 hou 20、yz 18、liang 13、wj 2、ci 1、mz 1，第 1 册未标格已用完，要第 2 册出页；文意组 jys、ry、wm 走大模型不上页；'
     '②册 2 约 320 格带 u 人标待冻结包选定后绑定；③册 03–06 1,529 条老人裁待出包与身份账。②③不需新标。'),
]


def gaps_footer(w):
    w('\n## 已知缺口（bench 测试集层面）\n\n')
    for d, b, t in GAPS:
        w(f'- {d}｜{b}：{t}\n')


def stale_footer(w):
    w('\n## 待重键（stale，不计入上表）\n\n人标过、但锚点随切分或图源变动失效的条目；能重键的请原线补回。\n\n')
    for rel, n in sorted(STALE.items()):
        w(f'- `{rel}`：{n:,} 条\n')

if __name__ == '__main__':
    main()
    gaps_footer(sys.stdout.write)
    stale_footer(sys.stdout.write)
