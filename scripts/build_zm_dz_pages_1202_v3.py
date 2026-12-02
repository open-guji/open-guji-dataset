"""dz-pages-1202 v3 = v2 的 40 条 + 小卡 94S3gtgi8Rf59E4qYrFHrj 的 2 条（ZM-切分，2026-12-02）。
源件：v3/source/events-ZM-sheldon-pages-20261202b.jsonl（批 ZM-sheldon-pages-20261202b，已写进中心库）。
用法：python scripts/build_zm_dz_pages_1202_v3.py --book-text <…/Book/g/z/k/96mid1ogzk/default> [--bt-rev <sha>]（需先有 v3 = v2 拷贝）"""
import argparse, json
from pathlib import Path
from collections import Counter
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); ap.add_argument("--bt-rev", default="")
a = ap.parse_args(); BT = Path(a.book_text)
OUT = Path(__file__).resolve().parents[1] / "human-review/dz-pages-1202/v3"
items = [json.loads(l) for l in open(OUT / "items.jsonl", encoding="utf-8")]
items = [i for i in items if i.get("central_event", "") is None or "20261202b" not in str(i.get("central_event"))]
evs = [json.loads(l) for l in open(OUT / "source/events-ZM-sheldon-pages-20261202b.jsonl", encoding="utf-8")]
ch = json.loads((BT / "01.char.json").read_text(encoding="utf-8")); co = json.loads((BT / "01.cord.json").read_text(encoding="utf-8"))
byu = {}
for p in ch["pages"]:
    for c in p["columns"]:
        for x in c["cells"]:
            if x.get("u") is not None: byu[x["u"]] = (p.get("page"), x)
boxes, imgs = {}, {}
for p in co["pages"]:
    imgs[p["page"]] = p["image"]
    for x in p.get("cells", []): boxes[x["a"]] = x["box"]
import datetime
for e in evs:
    u = e["payload"]["u"]; key = e["target"]["key"]; page, x = byu.get(u, (None, None))
    page = page or int(key.split(":")[1]); img = imgs.get(page) or {}
    anc = {"book": "96mid1ogzk", "vol": "vol01", "u": u, "page": page, "cell_key_at_labeling": key, "cell_key_now": x and x.get("a"),
           "page_image_sha256": img.get("sha256"), "page_image_size": [img.get("width"), img.get("height")]}
    bx = boxes.get(x["a"]) if x else None
    if bx and img.get("width"):
        W = img["width"]; anc.update(space="raw_page_px@top-right", bbox=[W - (bx[0] + bx[2]), bx[1], W - bx[0], bx[1] + bx[3]],
                                     bbox_note="cord.json 格框（含余量），x 从页右边量", bbox_xywh_top_left=bx)
    items.append({"id": f"96mid1ogzk/vol01/u{u}", "anchor": anc, "expected": {"char": e["payload"]["shape"]}, "input": {"card_char": "？"},
                  "label_origin": "human", "labeler": "sheldon", "labeled_via": "artifact:94S3gtgi8Rf59E4qYrFHrj", "ts": e["ts"],
                  "central_event": e["id"], "status": "active" if anc["page_image_sha256"] and x else "stale"})
(OUT / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")
m = json.loads((OUT / "metadata.json").read_text(encoding="utf-8"))
m["version"] = "1.2.0"; m["source"] += "；小卡 94S3gtgi8Rf59E4qYrFHrj（01:2:7:18、01:112:9:21）"
m["book_text_rev"] = a.bt_rev or m["book_text_rev"]
m["counts"] = {"items": len(items), "by_kind": dict(Counter(i["expected"].get("kind", "pick") for i in items)), "by_status": dict(Counter(i["status"] for i in items))}
m["changes_from_v2"] = "追加 2 条（批 ZM-sheldon-pages-20261202b）：01:2:7:18 今、01:112:9:21 淸"
(OUT / "metadata.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(m["counts"], ensure_ascii=False))
