#!/usr/bin/env python3
"""全唐文（995ejelvk0）Sheldon 人审页金标 v2（2026-12-02 批）→ human-review/qtw-995ejelvk0/v2/items.jsonl。

v2 只收 v1 之后新点的批次（给 --events-file 指定的人裁事件 jsonl，可多个），v1 不改。
锚与 v1 相同：u＋页图坐标＋页图 sha256（取自 book-text dev 的 char.json／cord.json）。
用法：python scripts/build_qtw_human_review_v2.py --events-file H-sheldon-qtw-ceng2-20261202.jsonl \
        --book-text <book-text 检出> --out human-review/qtw-995ejelvk0/v2
"""
import argparse, collections, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--events-file", nargs="+", required=True)
ap.add_argument("--book-text", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
BT = os.path.join(a.book_text, "Book/v/k/0/995ejelvk0/default")
cache = {}
def book(v):
    if v not in cache:
        ch = json.load(open(f"{BT}/{v}.char.json", encoding="utf-8"))
        co = json.load(open(f"{BT}/{v}.cord.json", encoding="utf-8"))
        cells = {x["a"]: (x["u"], x["c"]) for p in ch["pages"] for c in p["columns"] for x in c["cells"]}
        pages = {p["page"]: (p["image"], {c["a"]: c["box"] for c in p.get("cells", [])}) for p in co["pages"]}
        cache[v] = (cells, pages)
    return cache[v]
best = {}
for f in a.events_file:
    for l in open(f, encoding="utf-8"):
        e = json.loads(l); k = e["target"]["key"]
        if e.get("kind") != "confirm": continue
        if k not in best or e["ts"] >= best[k]["ts"]: best[k] = e
items = []
for k, e in sorted(best.items()):
    v, pg, col, pos = k.split(":"); cells, pages = book(v); ap_ = f"{pg}:{col}:{pos}"
    u, cur = cells.get(ap_, (None, None)); u = u or (e["target"].get("anchor") or {}).get("u")
    img, boxes = pages.get(int(pg), (None, {})); box = boxes.get(ap_)
    p = e["payload"]
    items.append({"id": f"qtw:{v}:u{u}", "anchor": {"book": v, "u": u, "page": int(pg), "col": int(col), "slot": pos,
        "space": "page_image_px@top-left", "bbox_xywh": box, "page_image_sha256": (img or {}).get("sha256"),
        "page_image_size": [(img or {}).get("width"), (img or {}).get("height")], "cell_key_at_labeling": k},
        "expected": {"char": p["shape"]}, "label_origin": "human", "labeler": "Sheldon",
        "labeled_via": "char_card" if "髡矒" in p.get("source", "") else "char_card_blind_agree_page",
        "batch": e["batch"], "ts": e["ts"], "status": "active" if (u and box) else "stale",
        "note": p.get("source", "") + (f"｜book-text dev 现字 {cur}" if cur else "")})
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "items.jsonl"), "w", encoding="utf-8") as fo:
    for it in items: fo.write(json.dumps(it, ensure_ascii=False) + "\n")
print(len(items), collections.Counter(i["status"] for i in items))
