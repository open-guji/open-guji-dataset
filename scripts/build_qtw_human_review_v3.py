#!/usr/bin/env python3
"""全唐文（995ejelvk0）claude-newchar-review 11-04/05 十一批 Sheldon 审页点选 → human-review/qtw-995ejelvk0/v3/items.jsonl。

输入：click-reconciliation.tsv（事件与审页后台点选逐格对账，QTW 12-25；列：批 册 u 格号 事件字 对账结论 点选页 点选值 点选时间）。
只收「点选且字对得上」的格；按 (册,u) 去重，重绑副本（H-qtw-rebind-u-*、H-r10-rebind-*）不重复计数，
同一 u 优先取原批。锚＝u＋页图坐标＋页图 sha256（取自 book-text dev 的 char.json／cord.json，按 u 找现址）。
用法：python scripts/build_qtw_human_review_v3.py --recon human-review/qtw-995ejelvk0/v3/click-reconciliation.tsv \
        --book-text <book-text 检出> --out human-review/qtw-995ejelvk0/v3
"""
import argparse, collections, csv, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--recon", required=True)
ap.add_argument("--book-text", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
BT = os.path.join(a.book_text, "Book/v/k/0/995ejelvk0/default")
cache = {}
def book(v):
    if v not in cache:
        ch = json.load(open(f"{BT}/{v}.char.json", encoding="utf-8"))
        co = json.load(open(f"{BT}/{v}.cord.json", encoding="utf-8"))
        byu, byaddr = {}, {}
        for p in ch["pages"]:
            for c in p["columns"]:
                for x in c["cells"]:
                    byu[x["u"]] = (x["a"], x["c"], p["page"]); byaddr[x["a"]] = (x["u"], x["c"])
        pages = {p["page"]: (p["image"], {c["a"]: c["box"] for c in p.get("cells", [])}) for p in co["pages"]}
        cache[v] = (byu, byaddr, pages)
    return cache[v]
PAGE = {"散单确认": "新字确认页（无组散单）", "两字待定": "新字确认页（M2 两字待定）", "补样本": "字形补样本页", "字形审页": "r9b 统一字形审页"}
rows = list(csv.DictReader(open(a.recon, encoding="utf-8"), delimiter="\t"))
rebind = lambda b: "rebind" in b
best = {}
for r in rows:
    if not r["对账结论"].startswith("点选且字对得上"): continue
    k = (r["册"], r["u"])
    if k not in best or (rebind(best[k]["批"]) and not rebind(r["批"])): best[k] = r
items = []
for (v, u), r in sorted(best.items(), key=lambda kv: (kv[0][0], int(kv[0][1]))):
    byu, byaddr, pages = book(v); u = int(u)
    addr, cur, pg = byu.get(u, (None, None, None))
    img, boxes = pages.get(pg, (None, {})); box = boxes.get(addr)
    page_i, col, slot = (addr.split(":") if addr else (None, None, None))
    items.append({"id": f"qtw:{v}:u{u}", "anchor": {"book": v, "u": u, "page": pg, "col": int(col) if col else None, "slot": slot,
        "space": "page_image_px@top-left", "bbox_xywh": box, "page_image_sha256": (img or {}).get("sha256"),
        "page_image_size": [(img or {}).get("width"), (img or {}).get("height")], "cell_key_at_labeling": r["格号"]},
        "expected": {"char": r["事件字"]}, "label_origin": "human", "labeler": "Sheldon",
        "labeled_via": "artifact_click:" + PAGE.get(r["点选页"], r["点选页"]), "batch": r["批"], "ts": r["点选时间"],
        "status": "active" if (addr and box) else "stale",
        "note": f"审页点选值 {r['点选值']}" + (f"｜book-text dev 现字 {cur}" if cur else "")})
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "items.jsonl"), "w", encoding="utf-8") as fo:
    for it in items: fo.write(json.dumps(it, ensure_ascii=False) + "\n")
print(len(items), collections.Counter(i["status"] for i in items), collections.Counter(i["batch"] for i in items))
