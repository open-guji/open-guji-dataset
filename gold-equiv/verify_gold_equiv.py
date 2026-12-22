#!/usr/bin/env python3
"""金标分片「等价登记」核对（CV3，2026-12-22；CV0 定、GM2 读）。
只补来源字段的改动不该让基线显示「金标变化待重标」：登记 (分片, 旧树哈希, 新树哈希)，本脚本重跑核对——
判分行逐行全等，唯一允许的差别是白名单字段被**新增**（旧里没有；已有的不许改）。标签或行数变了就报错，不许登记。
用法:
  python verify_gold_equiv.py                      核对 gold-equiv.tsv 全部行（退出码 1＝有行不通过）
  python verify_gold_equiv.py --add 分片 --old 旧提交 --new 新提交 --reason … --verifier GM2   核对通过后追加一行
树哈希＝git 目录树对象号（`git rev-parse <提交>:<分片>`），可用 `git show <树哈希>:文件` 取旧内容。"""
import argparse, csv, gzip, io, json, pathlib, subprocess, sys

import os
ROOT = pathlib.Path(os.environ.get('GOLD_EQUIV_ROOT') or pathlib.Path(__file__).resolve().parent.parent)
TSV = pathlib.Path(__file__).resolve().parent / 'gold-equiv.tsv'
COLS = ['shard', 'old_tree', 'new_tree', 'reason', 'verifier', 'method', 'date']
#: 白名单：只许新增这些字段（不是「凡新字段都忽略」）。cells.jsonl.gz 的 label.gold_src 在 NESTED 里。
WHITELIST = {'batch', 'source_events', 'batch_partial', 'gold_src', 'op', 'seq', 'ts'}
NESTED = {('label', 'gold_src')}
#: 判分文件：逐行比；其余文件：新旧字节全等，除下面两类
JUDGED = {'items.jsonl', 'pairs.jsonl', 'cells.jsonl.gz'}
DOC_OK = {'README.md', 'CHANGELOG.md', 'source_audit.tsv', 'gold_src_model_cells.tsv'}   # 说明类：可改可增
VERSION_ONLY = {'metadata.json', 'info.json', 'meta.json'}                                 # 只许 version 键变
ADD_DIRS = ('tools/',)                                                                     # 新增脚本目录

def git(*a, text=True):
    r = subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, check=True)
    return r.stdout.decode('utf-8') if text else r.stdout

def tree(tree_sha):
    out = {}
    for line in git('ls-tree', '-r', tree_sha).splitlines():
        meta, path = line.split('\t', 1); out[path] = meta.split()[2]
    return out

def blob(tree_sha, path): return git('show', f'{tree_sha}:{path}', text=False)

def lines(path, data):
    if path.endswith('.gz'): data = gzip.decompress(data)
    return [json.loads(x) for x in data.decode('utf-8').splitlines() if x.strip()]

def strip_new(old, new):
    """新行去掉白名单里「旧行没有」的新增键；返回去掉后的新行。已有键不动（改了就会比出不等）。"""
    new = dict(new)
    for k in WHITELIST:
        if k in new and k not in old: del new[k]
    for a, b in NESTED:
        if isinstance(new.get(a), dict) and isinstance(old.get(a), dict) and b in new[a] and b not in old[a]:
            new[a] = {k: v for k, v in new[a].items() if k != b}
    return new

def check(shard, old_tree, new_tree):
    errs = []
    to, tn = tree(old_tree), tree(new_tree)
    for p, sha in to.items():
        base = p.rsplit('/', 1)[-1]
        if p not in tn: errs.append(f'{p}：新树里没有了'); continue
        if sha == tn[p]: continue
        if base in JUDGED:
            lo, ln = lines(p, blob(old_tree, p)), lines(p, blob(new_tree, p))
            if len(lo) != len(ln): errs.append(f'{p}：行数 {len(lo)}→{len(ln)}'); continue
            bad = sum(1 for a, b in zip(lo, ln) if strip_new(a, b) != a)
            if bad: errs.append(f'{p}：{bad} 行除白名单新增外有差别')
        elif base in VERSION_ONLY:
            a, b = json.loads(blob(old_tree, p)), json.loads(blob(new_tree, p))
            keys = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
            if keys - {'version'}: errs.append(f'{p}：除 version 外还改了 {sorted(keys - {"version"})}')
        elif base in DOC_OK: pass
        else: errs.append(f'{p}：非判分文件被改（字节不等）')
    return errs

def rows():
    return list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t')) if TSV.exists() else []

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--add'); ap.add_argument('--old'); ap.add_argument('--new')
    ap.add_argument('--reason', default=''); ap.add_argument('--verifier', default='GM2'); ap.add_argument('--date', default='')
    a = ap.parse_args()
    if a.add:
        ot, nt = git('rev-parse', f'{a.old}:{a.add}').strip(), git('rev-parse', f'{a.new}:{a.add}').strip()
        errs = check(a.add, ot, nt)
        if errs: print('不许登记：', *errs, sep='\n  '); sys.exit(1)
        new = not TSV.exists()
        with open(TSV, 'a', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            if new: w.writerow(COLS)
            w.writerow([a.add, ot, nt, a.reason, a.verifier, 'verify_gold_equiv.py（判分行逐行全等，仅白名单字段新增）', a.date]); print('已登记', a.add, ot[:10], '→', nt[:10]); return
    bad = 0
    for r in rows():
        errs = check(r['shard'], r['old_tree'], r['new_tree'])
        print(('✓' if not errs else '✗'), r['shard'], r['old_tree'][:10], '→', r['new_tree'][:10])
        for e in errs: print('   ', e)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
main()
