"""殿本三张确认页点选 → human-review/dz-pages-1202/v1（ZM-切分，2026-12-02）。

Sheldon 12-02 18:19–18:21Z 在三张 char_card 1.6.7 页点选：九格卡 XoiGMtkjRqZvo1zDXkecuQ（9）、补迁移页 M5GJw4YP1FNCrQh9REeAah（17）、
职名页 CSWY1PjayRsB5aw9Rkre1s（14），共 40 格。源件（只读）：source/page-picks.tsv、source/events-ZM-sheldon-pages-20261202.jsonl
（写进中心库的人裁事件，批 ZM-sheldon-pages-20261202，34 条）。
锚：册＋u；页图 sha256、格框取 book-text main 的 char.json／cord.json。无 u 的 4 格（现行切分无此格）用页坐标＋页图 sha，绑 u 后补。
用法：python scripts/build_zm_dz_pages_1202.py --book-text <…/Book/g/z/k/96mid1ogzk/default> [--bt-rev <sha>]
"""
import argparse, csv, datetime, json
from pathlib import Path
from collections import Counter
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); ap.add_argument("--bt-rev", default="")
a = ap.parse_args()
OUT = Path(__file__).resolve().parents[1] / "human-review/dz-pages-1202/v1"; SRC = OUT / "source"; BT = Path(a.book_text)
BOOK = "96mid1ogzk"
picks = list(csv.DictReader(open(SRC / "page-picks.tsv", encoding="utf-8"), delimiter="\t"))
# 无 u 的 4 格：GM2 12-02 定的 raw_page_px@top-right 坐标与页图 sha（现行切分无此格）
NOU = {"38:66:5:-1": ([858, 85, 960, 195], "241ca1d40297f471363b057d84b1ddb7d1ebe10ef86c44f5f55c8a9ae47dd3b2", [1826, 2590]),
       "38:66:5:6b": ([920, 790, 1009, 892], "241ca1d40297f471363b057d84b1ddb7d1ebe10ef86c44f5f55c8a9ae47dd3b2", [1826, 2590]),
       "05:115:2:6a": ([279, 660, 363, 772], "6025ec45a90ec5358f540ac44b3aed98af7cf48846cb01e3748d47a4fda05446", [1817, 2582]),
       "01:46:2:-1": ([280, 94, 449, 209], "2d07ad6d084d0e4eb173e658061d8cd8de4cc12cf26ae7f474a3793ccc61e1a8", [1860, 2730])}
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
    ts = datetime.datetime.fromtimestamp(int(r["t_ms"]) / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    if res.startswith("pick:"): exp = {"char": res[5:]}
    elif res == "notchar": exp = {"char": "-", "kind": "not_a_char"}
    elif res.startswith("unknown"): exp = {"char": "?", "kind": "unrecognized", "user_typed": res.split(":", 1)[1] if ":" in res else ""}
    else: exp = {"char": "seg", "kind": "seg_defect"}
    page_no = int(key.split(":")[1])
    if r["u"]:
        u = int(r["u"]); byu, boxes, imgs = vol(v); page, x = byu.get(u, (None, None))
        if page is None: page = page_no
        img = imgs.get(page) or {}
        anc = {"book": BOOK, "vol": f"vol{v}", "u": u, "page": page, "cell_key_at_labeling": key, "cell_key_now": x and x.get("a"),
               "page_image_sha256": img.get("sha256"), "page_image_size": [img.get("width"), img.get("height")]}
        bx = boxes.get(x["a"]) if x else None
        if bx and img.get("width"):
            W = img["width"]; anc.update(space="raw_page_px@top-right", bbox=[W - (bx[0] + bx[2]), bx[1], W - bx[0], bx[1] + bx[3]],
                                         bbox_note="cord.json 格框（含余量），x 从页右边量", bbox_xywh_top_left=bx)
        iid = f"{BOOK}/vol{v}/u{u}"; status = "active" if anc["page_image_sha256"] and x else "stale"
    else:
        bb, sha, size = NOU.get(key, (None, None, None))
        anc = {"book": BOOK, "vol": f"vol{v}", "u": None, "page": page_no, "cell_key_at_labeling": key, "cell_key_now": None,
               "page_image_sha256": sha, "page_image_size": size}
        if bb: anc.update(space="raw_page_px@top-right", bbox=bb, bbox_note="手估；现行切分无此格，重切补出格、按 IoU≥0.5 且页图 sha 相同绑 u")
        iid = f"{BOOK}/vol{v}/p{page_no}-{key.split(':',2)[2].replace(':','-')}-nou"; status = "pending_u" if bb else "void"
    it = {"id": iid, "anchor": anc, "expected": exp, "input": {"card_char": r["card_char"]},
          "label_origin": "human", "labeler": "sheldon", "labeled_via": f"artifact:{r['label_page']}", "ts": ts,
          "central_event": r["central_event"] or None, "status": status}
    if key == "05:21:4:12":
        it["status"] = "void"; it["note"] = "用户点「切分有问题」，但看现行包 12a=撫 切对、12b 本空；卡上画的是旧无 sub 整格框。不算切分缺陷（CV0 12-02 结）"
    if status == "stale": it["note"] = "book-text main 暂无此格（不是字的格本就无字；选字格待落库），格框用不上，绑定以 u 为准"
    if res.startswith("unknown"): it["note"] = "用户点看不清（写 职）：进难认登记，没写字裁决"
    if iid.endswith("-nou") and status == "pending_u": it["note"] = "现行切分无此格、无 u；用户点选字见 expected；绑 u 后补写人裁"
    out.append(it)
(OUT / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in out), encoding="utf-8")
meta = {"name": "human-review/dz-pages-1202", "version": "1.0.0", "created": "2026-12-02", "owner": "ZM-切分",
        "source": "Artifacts XoiGMtkjRqZvo1zDXkecuQ（九格）、M5GJw4YP1FNCrQh9REeAah（补迁移 17）、CSWY1PjayRsB5aw9Rkre1s（职名页 14）；读回表 ai-team domain/文本/降待审/殿本/用户点选读回-2026-12-02.md",
        "book_text_rev": a.bt_rev, "label_origin_values": ["human"], "labeler": "sheldon",
        "counts": {"items": len(out), "by_kind": dict(Counter(i["expected"].get("kind", "pick") for i in out)),
                   "by_status": dict(Counter(i["status"] for i in out))}}
(OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(meta["counts"], ensure_ascii=False))
