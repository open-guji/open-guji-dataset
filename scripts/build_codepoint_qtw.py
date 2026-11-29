#!/usr/bin/env python3
"""全唐文（995ejelvk0）码位线人裁结果 → 小步目录（2026-11-29，QTW 码位线）。
金标挂 u／物理坐标＋content_sha，不只挂旧格号。
用法：python scripts/build_codepoint_qtw.py [--data ~/.guji-data/main/995ejelvk0] [--qt /mnt/project-files/qtw-tools]
"""
import argparse, csv, json, os, re, datetime
ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.path.expanduser("~/.guji-data/main/995ejelvk0"))
ap.add_argument("--qt", default="/mnt/project-files/qtw-tools")
ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "char-normalization", "codepoint-qtw-995ejelvk0"))
a = ap.parse_args()
FB = os.path.join(a.data, "feedback")
BOOK = "995ejelvk0"
_anc, _uid = {}, {}

def vol_anchors(v):
    if v not in _anc:
        d = {}
        p = f"{FB}/anchors/{v}.jsonl"
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                d[r["key"]] = r["anchor"]  # 后写覆盖前写
        _anc[v] = d
    return _anc[v]

def vol_uid(v):
    if v not in _uid:
        d = {}
        p = f"{FB}/uid/{v}.jsonl"
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                d.update(r.get("map") or {})
        _uid[v] = d
    return _uid[v]

def anchor(cell):
    v, pg, col, slot = cell.split(":")
    an = vol_anchors(v).get(cell)
    u = vol_uid(v).get(cell)
    out = {"book": BOOK, "vol": v, "page": int(pg), "col": int(col), "slot": slot, "cell": cell,
           "u": u, "space": None, "bbox": None, "content_sha": None, "anchor_status": "none"}
    if an:
        out.update(space=an.get("space"), bbox=an.get("bbox"), content_sha=an.get("content_sha"),
                   anchor_status="event")
    elif u is not None:
        out["anchor_status"] = "u_only"
    return out

def tsv(p):
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))

def item(set_id, cell, expected, extra_in, who, date, src):
    st = "active"
    c = expected.get("char")
    if c == "?":
        st, expected = "uncertain", {**expected, "char": None}
    elif c == "别字":
        expected = {**expected, "char": None, "notpair": True}
    return {"id": f"{set_id}:{cell}", "anchor": anchor(cell), "input": extra_in, "expected": expected,
            "label_origin": "human", "labeler": who, "label_date": date, "status": st, "source": src}

root = os.path.abspath(a.out)
os.makedirs(root, exist_ok=True)
sets = {}
T = a.qt
# 1 𨽾/隷/隸 左上部件 11-05
rows = tsv(f"{T}/形近字-码位分开/左上标注/Sheldon标注-1105.tsv")
sets["lishi-1105-v1"] = ("𨽾/隷/隸 左上部件", "2026-11-05", [
    item("lishi-1105-v1", r["cell"], {"char": r["Sheldon标"], "other": r.get("other") or None},
         {"prev": r["现记"], "note": r.get("note") or None}, "Sheldon", "2026-11-05",
         "形近字-码位分开/左上标注/Sheldon标注-1105.tsv") for r in rows])
# 2 三对
S3 = f"{T}/码位三对-2026-11-15"
its = []
for r in tsv(f"{S3}/Sheldon按字形标注结果-v2.tsv"):
    its.append(item("sanpair-1115-v1", r["cell"], {"char": r["Sheldon标"], "pair": r["组"]},
        {"prechosen": r["预选"], "withdrawn": r["是否被撤"], "ref": r["参校本"], "cur": r["现字"]}, "Sheldon", "2026-11-15",
        "码位三对-2026-11-15/Sheldon按字形标注结果-v2.tsv"))
for r in tsv(f"{S3}/补标/补标结果.tsv"):
    its.append(item("sanpair-1115-v1", r["cell"], {"char": r["Sheldon标"], "pair": r["组"]},
        {"prelabel": r["预标"], "clicked": r["被点"], "note": r["说明"], "round": "补标"}, "Sheldon", "2026-11-15~16",
        "码位三对-2026-11-15/补标/补标结果.tsv"))
sets["sanpair-1115-v1"] = ("剌/刺、疎/踈、攢/攅 按部件刻形", "2026-11-15~16", its)
# 3 遙/遥 聚类 11-27
YD = f"{T}/待审分析-1127/聚类问法-巿市-遙遥"
sets["yaoyao-1127-v1"] = ("遙/遥 聚类问法", "2026-11-27", [
    item("yaoyao-1127-v1", r["cell"], {"char": r["Sheldon标"]}, {"cluster": r["类"], "cur": r["现识别字"], "pending": r["待审"]},
         "Sheldon", "2026-11-27", "待审分析-1127/聚类问法-巿市-遙遥/遙遥-Sheldon聚类标签-1127.tsv") for r in tsv(f"{YD}/遙遥-Sheldon聚类标签-1127.tsv")])
# 4 巿→市 11-27（040:18:8:16 实为畝）
cells = [l.strip() for l in open(f"{YD}/巿改市-需改格-1127.txt", encoding="utf-8") if l.strip()]
sets["shi-1127-v1"] = ("巿 统一作 市（需改格）", "2026-11-27", [
    item("shi-1127-v1", c, {"char": "畝" if c == "040:18:8:16" else "市"},
         {"rule": "巿→市（Sheldon 11-27 定）", **({"note": "参照畝，机器误给巿；人裁畝"} if c == "040:18:8:16" else {})},
         "Sheldon", "2026-11-27", "待审分析-1127/聚类问法-巿市-遙遥/巿改市-需改格-1127.txt") for c in cells])
meta = {}
for sid, (title, date, items) in sets.items():
    d = os.path.join(root, sid)
    os.makedirs(d, exist_ok=True)
    with open(f"{d}/items.jsonl", "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    st = {}
    for it in items:
        st[it["anchor"]["anchor_status"]] = st.get(it["anchor"]["anchor_status"], 0) + 1
    meta[sid] = dict(title=title, date=date, n=len(items), anchor_status=st)
json.dump(meta, open(f"{root}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(meta, ensure_ascii=False, indent=1))
