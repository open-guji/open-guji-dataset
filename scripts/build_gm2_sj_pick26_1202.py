"""史記 26 格选字页金标 → human-review/sj-pick26-1202/v1（GM2，2026-12-02）。

用户（Sheldon）12-02 06:50Z 在 CV0 第二十五批选字页（Artifact JUEBU9oTQVzmmDjGHHyyko，char_card 1.6.7）逐格点选：
选字 13、认不出 12、切分有问题 1。这 26 格原是 SJ 自判（SJ-wiki-1130 18、SJ-ref2-1130 3、SJ-ref2b-1130 5）。
源件（只读）：source/page-picks.tsv（CV0 收回清单）、source/events-H-sheldon-1202-sj26.jsonl（据此写进中心库的人裁事件）、
source/prior-events.json（这些格之前的人裁／SJ 自判事件快照，u 取自这里）。
锚：册＋u；页号、页图 sha256、格框取 book-text main 的 char.json／cord.json（--book-text 指 Book/w/s/u/988g3f0wsu/default）。

用法：python scripts/build_gm2_sj_pick26_1202.py --book-text <…/988g3f0wsu/default> [--bt-rev <sha>]
"""
import argparse, csv, datetime, json
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); ap.add_argument("--bt-rev", default="")
a = ap.parse_args()
OUT = Path(__file__).resolve().parents[1] / "human-review/sj-pick26-1202/v1"; SRC = OUT / "source"; BT = Path(a.book_text)
PAGE = "JUEBU9oTQVzmmDjGHHyyko"
picks = list(csv.DictReader(open(SRC / "page-picks.tsv", encoding="utf-8"), delimiter="\t"))
prior = json.load(open(SRC / "prior-events.json", encoding="utf-8"))
evs = {json.loads(l)["target"]["key"]: json.loads(l) for l in open(SRC / "events-H-sheldon-1202-sj26.jsonl", encoding="utf-8")}
cache = {}
def vol(v):
    if v not in cache:
        ch = json.loads((BT / f"{v}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{v}.cord.json").read_text(encoding="utf-8"))
        byu = {}
        for p in ch["pages"]:
            for c in p["columns"]:
                for x in c["cells"]:
                    if x.get("u") is not None: byu[x["u"]] = (p.get("page"), x)
        boxes, imgs = {}, {}
        for p in co["pages"]:
            imgs[p["page"]] = p["image"]
            for x in p.get("cells", []): boxes[x["a"]] = x["box"]
        cache[v] = (byu, boxes, imgs)
    return cache[v]
out = []
for r in picks:
    key, res = r["cell"], r["result"]; v = key.split(":")[0]
    us = {(e["target"].get("anchor") or {}).get("u") for e in prior[key]} - {None}
    assert len(us) == 1, (key, us); u = us.pop()
    sj = [e for e in prior[key] if str(e["batch"]).startswith(("SJ-wiki", "SJ-ref2"))]
    sj = max(sj, key=lambda e: e["ts"]) if sj else None
    byu, boxes, imgs = vol(v)
    page, x = byu.get(u, (None, None))
    if page is None: page = int(key.split(":")[1])
    img = imgs.get(page) or {}
    anc = {"book": "988g3f0wsu", "vol": v, "u": u, "page": page, "cell_key_at_labeling": key,
           "cell_key_now": x and x.get("a"), "page_image_sha256": img.get("sha256"), "page_image_size": [img.get("width"), img.get("height")]}
    bx = boxes.get(x["a"]) if x else None
    if bx and img.get("width"):
        W = img["width"]; anc.update(space="raw_page_px@top-right", bbox=[W - (bx[0] + bx[2]), bx[1], W - bx[0], bx[1] + bx[3]],
                                     bbox_note="cord.json 格框（含余量），x 从页右边量", bbox_xywh_top_left=bx)
    ts = datetime.datetime.fromtimestamp(int(r["t_ms"]) / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    exp = {"char": res[5:]} if res.startswith("pick:") else ({"char": "?", "kind": "unrecognized"} if res == "unknown" else {"char": "seg", "kind": "seg_defect"})
    it = {"id": f"988g3f0wsu/vol{v}/u{u}", "anchor": anc, "expected": exp,
          "input": {"sj_self_judged": sj and sj["payload"].get("shape") or (sj and sj["payload"].get("v")), "sj_batch": sj and sj["batch"],
                    "booktext_char_now": x and x.get("c")},
          "label_origin": "human", "labeler": "sheldon", "labeled_via": f"artifact:{PAGE}", "ts": ts,
          "central_event": (evs.get(key) or {}).get("id"), "status": "active" if anc["page_image_sha256"] and x else "stale"}
    if res == "seg": it["note"] = "用户点「切分有问题」：不是字金标，转切分线（CV2）"
    out.append(it)
(OUT / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in out), encoding="utf-8")
from collections import Counter
meta = {"name": "human-review/sj-pick26-1202", "version": "1.0.0", "created": "2026-12-02", "owner": "GM2",
        "source": f"Artifact {PAGE}（CV0 第二十五批），收回清单 ai-team domain/CV/CV0/标注调度/收回/史記26格选字-1202.tsv",
        "book_text_rev": a.bt_rev, "label_origin_values": ["human"], "labeler": "sheldon",
        "counts": {"items": len(out), "by_kind": dict(Counter("pick" if not i["expected"].get("kind") else i["expected"]["kind"] for i in out)),
                   "active": sum(i["status"] == "active" for i in out), "changed_vs_sj": sum(1 for i in out if i["expected"]["char"] not in ("?", "seg") and i["input"]["sj_self_judged"] != i["expected"]["char"])}}
(OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(meta["counts"], ensure_ascii=False))
