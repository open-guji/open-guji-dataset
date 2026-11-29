#!/usr/bin/env python3
"""全唐文（995ejelvk0）Sheldon 人审页金标 → human-review/qtw-995ejelvk0/v1/items.jsonl。

来源：中心库 feedback/events 里 payload.source == cold_start_char_card 且 reviewer == Sheldon 的批次
（不含 ~u 抄件），加 ms3 层2 点选结果 tsv。按格取最后一条（ts 最大）。
锚：book-text dev 的 char.json（u）与 cord.json（框 [x,y,w,h]、页图 sha256），不挂旧格号。
用法：python scripts/build_qtw_human_review.py --events <events 目录> --book-text <book-text 检出> \
        --ms3 <层2-Sheldon点选结果.tsv> --out human-review/qtw-995ejelvk0/v1
"""
import argparse, collections, csv, glob, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--events", required=True)
ap.add_argument("--book-text", required=True)
ap.add_argument("--ms3")
ap.add_argument("--out", required=True)
a = ap.parse_args()
BT = os.path.join(a.book_text, "Book/v/k/0/995ejelvk0/default")

best = {}  # key -> record
for f in sorted(glob.glob(os.path.join(a.events, "H-*.jsonl"))):
    b = os.path.basename(f)[:-6]
    if b.endswith("~u"):
        continue
    for l in open(f, encoding="utf-8"):
        try:
            e = json.loads(l)
        except ValueError:
            continue
        p = e.get("payload") or {}
        if p.get("source") != "cold_start_char_card" or e.get("reviewer") != "Sheldon" or e.get("kind") != "confirm":
            continue
        k = e["target"]["key"]
        r = {"key": k, "char": p.get("shape"), "via": p.get("via"), "batch": b, "ts": e.get("ts", ""),
             "u": (e["target"].get("anchor") or {}).get("u")}
        if k not in best or r["ts"] >= best[k]["ts"]:
            best[k] = r
# ~u 抄件里的 u（原件没带时补）
uu = {}
for f in glob.glob(os.path.join(a.events, "H-*~u.jsonl")):
    for l in open(f, encoding="utf-8"):
        try:
            e = json.loads(l)
        except ValueError:
            continue
        u = (e["target"].get("anchor") or {}).get("u")
        if u:
            uu[e["target"]["key"]] = u
if a.ms3:
    for r in csv.DictReader(open(a.ms3, encoding="utf-8"), delimiter="\t"):
        if r["结果"] in ("确认", "选字") and r["字"]:
            via = "char_grid" if r["来源页"].startswith("高把握") else "char_card"
            best[r["cell"]] = {"key": r["cell"], "char": r["字"], "via": via, "batch": "ms3-层2-1126",
                               "ts": "2026-11-26T22:00:00Z", "u": None}

cache = {}
def book(v):
    if v not in cache:
        if not os.path.exists(f"{BT}/{v}.char.json"):
            cache[v] = ({}, {})
            return cache[v]
        ch = json.load(open(f"{BT}/{v}.char.json", encoding="utf-8"))
        co = json.load(open(f"{BT}/{v}.cord.json", encoding="utf-8"))
        cells = {}
        for p in ch["pages"]:
            for c in p["columns"]:
                for x in c["cells"]:
                    cells[x["a"]] = (x["u"], x["c"])
        pages = {}
        for p in co["pages"]:
            pages[p["page"]] = (p["image"], {c["a"]: c["box"] for c in p.get("cells", [])})
        cache[v] = (cells, pages)
    return cache[v]

items, stale = [], 0
for k, r in sorted(best.items()):
    v, pg, col, pos = k.split(":")
    cells, pages = book(v)
    ap_ = f"{pg}:{col}:{pos}"
    u, cur = cells.get(ap_, (None, None))
    u = u or r["u"] or uu.get(k)
    img, boxes = pages.get(int(pg), (None, {}))
    box = boxes.get(ap_)
    status = "active" if (u and box) else "stale"
    stale += status == "stale"
    items.append({
        "id": f"qtw:{v}:u{u}" if u else f"qtw:{k}",
        "anchor": {"book": v, "u": u, "page": int(pg), "col": int(col), "slot": pos,
                   "space": "page_image_px@top-left", "bbox_xywh": box,
                   "page_image_sha256": (img or {}).get("sha256"),
                   "page_image_size": [(img or {}).get("width"), (img or {}).get("height")],
                   "cell_key_at_labeling": k},
        "expected": {"char": r["char"]},
        "label_origin": "human", "labeler": "Sheldon",
        "labeled_via": r["via"], "batch": r["batch"], "ts": r["ts"],
        "status": status,
        "note": ("char_grid＝快审页「本页都对」或点改，弱于逐格卡；" if r["via"] == "char_grid" else "") +
                (f"book-text dev 现字 {cur}" if cur else "格已不在 book-text 现行切分"),
    })
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "items.jsonl"), "w", encoding="utf-8") as fo:
    for it in items:
        fo.write(json.dumps(it, ensure_ascii=False) + "\n")
byb = collections.Counter(i["batch"] for i in items)
pages = {(i["anchor"]["book"], i["anchor"]["page"]) for i in items}
print(len(items), "cells", len(pages), "pages", stale, "stale", len({i["anchor"]["book"] for i in items}), "vols")
json.dump({"by_batch": byb, "by_via": collections.Counter(i["labeled_via"] for i in items)},
          open("/tmp/qtw_hr_stats.json", "w"), ensure_ascii=False, indent=1)
