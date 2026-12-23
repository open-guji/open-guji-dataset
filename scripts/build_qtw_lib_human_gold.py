#!/usr/bin/env python3
"""全唐文（995ejelvk0）字形库里的人裁刻例 → human-review/qtw-995ejelvk0-lib/v1/items.jsonl。

来源：字形库 output/glyph.db 里 admissions.provenance='human' 的刻例（人点选、人裁事件落库的字），
不含自动例。锚：book-text dev 的 char.json（u）与 cord.json（框 [x,y,w,h]、页图 sha256），不挂旧格号；
同一格若已在 human-review/qtw-995ejelvk0/v1 里，标 also_in。
用法：GUJI_WORKSPACE=<工作区> python scripts/build_qtw_lib_human_gold.py --book-text <book-text 检出> \
        --prev human-review/qtw-995ejelvk0/v1/items.jsonl --out human-review/qtw-995ejelvk0-lib/v1
"""
import argparse, collections, json, os, re
from open_guji_cv.clustering.glyph_db import GlyphDB
from open_guji_cv.core.workspace import glyph_db_path

ap = argparse.ArgumentParser()
ap.add_argument("--book-text", required=True)
ap.add_argument("--prev")
ap.add_argument("--out", required=True)
a = ap.parse_args()
BT = os.path.join(a.book_text, "Book/v/k/0/995ejelvk0/default")

prev = set()
if a.prev:
    for l in open(a.prev, encoding="utf-8"):
        e = json.loads(l)
        prev.add((e["anchor"]["book"], e["anchor"]["u"]))

c = GlyphDB(glyph_db_path()).conn
rows = c.execute("select i.instance_id,i.label,a.evidence,a.admitted_at from instances i join admissions a using(instance_id) "
                 "where a.provenance='human' order by i.instance_id").fetchall()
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
            for cc in p["columns"]:
                for x in cc["cells"]:
                    cells[x["a"]] = (x["u"], x["c"])
        pages = {}
        for p in co["pages"]:
            pages[p["page"]] = (p["image"], {cc["a"]: cc["box"] for cc in p.get("cells", [])})
        cache[v] = (cells, pages)
    return cache[v]

def _not_gold(ev):          # 整簇点选入库（evidence.not_gold=true）不能当逐格金标（GM2 2026-12-23）
    try:
        return json.loads(ev).get("not_gold") in (True, "true")
    except (ValueError, AttributeError, TypeError):
        return False


rows = [r for r in rows if not _not_gold(r[2])]
items = []
for iid, label, ev, at in rows:
    try:
        evd = json.loads(ev) if ev else {}
    except ValueError:
        evd = {}
    k = iid[3:] if iid.startswith("v2:") else iid
    v, pg, col, pos = k.split(":")
    cells, pages = book(v)
    ap_ = f"{pg}:{col}:{pos}"
    u, cur = cells.get(ap_, (None, None))
    img, boxes = pages.get(int(pg), (None, {}))
    box = boxes.get(ap_)
    status = "active" if (u and box) else "stale"
    items.append({
        "id": f"qtw-lib:{v}:u{u}" if u else f"qtw-lib:{k}",
        "anchor": {"book": v, "u": u, "page": int(pg), "col": int(col), "slot": pos,
                   "space": "page_image_px@top-left", "bbox_xywh": box,
                   "page_image_sha256": (img or {}).get("sha256"),
                   "page_image_size": [(img or {}).get("width"), (img or {}).get("height")],
                   "cell_key_at_labeling": k},
        "expected": {"char": label},
        "label_origin": "human", "labeler": "字形库人裁（点选/人裁事件）",
        "batch": evd.get("batch"), "source": evd.get("source"), "ts": at,
        "status": status,
        "also_in": ["human-review/qtw-995ejelvk0/v1"] if (v, u) in prev else [],
        "note": (f"book-text dev 现字 {cur}" if cur else "格已不在 book-text 现行切分或该册未入 book-text"),
    })
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "items.jsonl"), "w", encoding="utf-8") as fo:
    for it in items:
        fo.write(json.dumps(it, ensure_ascii=False) + "\n")
st = collections.Counter(i["status"] for i in items)
disagree = sum(1 for i in items if i["note"].startswith("book-text dev 现字") and i["note"][-1] != i["expected"]["char"])
meta = {"name": "human-review/qtw-995ejelvk0-lib", "version": "1.0.0", "schema_version": 1, "total_samples": len(items),
        "sample_unit": "字格", "volumes": len({i["anchor"]["book"] for i in items}), "status": dict(st),
        "label_origin": "human", "also_in_human_review_v1": sum(1 for i in items if i["also_in"]),
        "book_text_char_differs": disagree,
        "build_command": "python scripts/build_qtw_lib_human_gold.py --book-text <book-text> --prev human-review/qtw-995ejelvk0/v1/items.jsonl --out human-review/qtw-995ejelvk0-lib/v1"}
json.dump(meta, open(os.path.join(a.out, "metadata.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(meta)
