#!/usr/bin/env python3
"""切分检测线（Agent）12-15～12-17 人核标注 → char-segmentation/colcheck-user-gold-1216-1217/items.jsonl

输入：shard/raw/*.jsonl（col_check artifact 的 review_colcheck 结果，只留列级文档）、raw/hm*_strata.tsv；
格几何取各册工作区当前 row_segment 产物的 quad_page（右上原点，离右缘）。
用法：build_agent_segcheck_colcheck_1217.py --ws HS=<汉书工作区> HHS=<后汉书工作区> MJ=<脉经工作区>
"""
import argparse, json, os, glob
ap = argparse.ArgumentParser()
ap.add_argument("--ws-hs", required=True); ap.add_argument("--ws-hhs", required=True); ap.add_argument("--ws-mj", required=True)
ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "char-segmentation", "colcheck-user-gold-1216-1217"))
a = ap.parse_args()
BOOK = {"hs": ("988g89tszv", "汉书", a.ws_hs), "hhs": ("988g25ri0x", "后汉书", a.ws_hhs), "mj": ("99k3i35yww", "脉经", a.ws_mj)}
# batch 名 → (书, 说明, 抽样设计)
BATCH = {
 "hs35-mj2-first": (None, "第1批：汉书35 需钉子/CLIP-only 抽样＋脉经2 环墨候选", "按嫌疑分档抽样（有偏）"),
 "hs-t4-merged-tall": ("hs", "汉书 T4 并格/格高离群/切笔嫌疑列（seg check 分层）", "按嫌疑分档抽样（有偏）"),
 "hs-random24": ("hs", "汉书（册12/13/32/35）随机 24 列基线", "随机基线（无偏，种子见 README）"),
 "mj2-ring-batch2": ("mj", "脉经2 环墨分层复核（0.1–0.2／0.2–0.3／≥0.3／条带／并格疑）", "按环墨档分层抽样（有偏）"),
 "mj2-ring-batch3": ("mj", "脉经2 环墨组合候选（环墨∧context／环墨∧并格疑／环墨≥0.3）", "按组合分档抽样（有偏）"),
 "mj2-random24": ("mj", "脉经2 随机 24 列基线（种子 121701）", "随机基线（无偏）"),
 "hhs-clip-only": ("hhs", "后汉书只带 CLIP 旗的 10 列", "按旗抽样（有偏）"),
}
VOLBOOK = {"hs": {"2": "mj", "12": "hs", "13": "hs", "32": "hs", "35": "hs"}}
strata = {}
for f in ("hm2_strata.tsv", "hm3_strata.tsv"):
    for l in open(f"{a.out}/raw/{f}", encoding="utf-8"):
        k, s = l.rstrip("\n").split("\t"); strata[k] = s
cache = {}
def cells_of(bk, vol, pg, col):
    key = (bk, vol, pg)
    if key not in cache:
        base = BOOK[bk][2]
        cache[key] = json.load(open(f"{base}/products/{vol}/row_segment/p{pg:04d}.json"))["cells"]
    c = next(x for x in cache[key]["columns"] if str(x["col"]) == str(col))
    return c
items, miss = [], []
for bn, (bk0, desc, design) in BATCH.items():
    for l in open(f"{a.out}/raw/{bn}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        vol, pg, col = d["id"].split(":"); pg = int(pg)
        bk = bk0 or ("mj" if vol == "2" else "hs")   # 第1批页里 book 字段是页默认值，册号 2 实为脉经2
        c = cells_of(bk, vol, pg, col)
        bad = set(d.get("bad") or [])
        cells = []
        for ce in c["cells"]:
            if ce["kind"] == "blank" or not ce.get("quad_page"): continue
            k = f"{d['id']}:{ce['slot']}{ce['sub'] or ''}"
            cells.append({"key": k, "kind": "jiazhu" if str(ce["kind"]).startswith("jiazhu") else "char", "bad": k in bad,
                          "quad_page_right_origin": [[round(x, 2), round(y, 2)] for x, y in ce["quad_page"]]})
        have = {x["key"] for x in cells}
        for b in bad - have: miss.append((bn, d["id"], b))
        foc = [{"key": k, "stratum": s} for k, s in strata.items() if k.startswith(d["id"] + ":") and bn.startswith("mj2-ring")]
        it = {"type": "col_check", "book_id": BOOK[bk][0], "book_name": BOOK[bk][1], "book": vol, "page": pg, "col": int(col),
              "batch": bn, "label": d["label"], "how": d["how"], "bad_keys": sorted(bad), "cells": cells,
              "sample_design": design, "label_origin": "human", "source": f"agent-segcheck-1217/{bn}", "annotator": "Sheldon"}
        if foc: it["focus_cells"] = foc
        items.append(it)
open(f"{a.out}/items.jsonl", "w", encoding="utf-8").write("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items))
print(len(items), "列；bad 列", sum(i["label"] == "bad" for i in items), "bad 格", sum(len(i["bad_keys"]) for i in items), "；几何缺失的坏格", miss)
