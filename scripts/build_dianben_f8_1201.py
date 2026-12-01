"""decide-bench/human-gold-1130 v4：殿本待审 F 类 8 格 Sheldon 定字页（CV3，2026-11-30 洛杉矶点）。

页：guji-manager review-pages char_card 1.6.5（一格一卡、带整列图），读回文档在 source/复核页读回/。
每格挂 u＋页图 sha256＋cell_shrink 字框（页原始像素、原点页右上）。
用法：python scripts/build_dianben_f8_1201.py --packs <册包根（含 44/cell_shrink）> --pages <原图根（含 44/236.png）> --out decide-bench/human-gold-1130/v4
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image

U = {"44:236:7:11": 38084, "45:118:9:6b": 17990, "67:128:7:6": 19786, "69:76:2:21": 12294,
     "69:76:3:18": 12310, "69:76:4:18": 12329, "94:54:8:14": 7608, "98:152:6:14": 24583}
ap = argparse.ArgumentParser(); ap.add_argument("--packs"); ap.add_argument("--pages"); ap.add_argument("--out")
a = ap.parse_args(); out = Path(a.out)
cards = {s["id"]: s for c in json.loads((out / "source/dianben-f8.cards.json").read_text("utf-8")) for s in c["samples"]}
docs = {d["id"]: d for d in (json.loads(p.read_text("utf-8")) for p in sorted((out / "source/复核页读回").glob("*.json")))}
items = []
for cid, u in U.items():
    vol, page, col, idx = cid.split(":")
    ci = json.loads((Path(a.packs) / vol / "cell_shrink" / f"p{int(page):04d}.json").read_text("utf-8"))
    ci = ci.get("char_index") or ci["cell_shrink"]["char_index"]
    box = next(ch["bbox_page"] for c in ci["columns"] for ch in c["chars"] if ch["id"].endswith(f"{page}:{col}:{idx}"))
    pg = Path(a.pages) / vol / f"{int(page)}.png"
    d = docs[cid]; v = d["v"]; clear = v.startswith("pick:")
    it = {"id": f"96mid1ogzk:{vol}:u{u}", "label_origin": "human",
          "labeler": "Sheldon（char_card 定字页，看图＋整列图）", "labeled_at": "2026-11-30",
          "batch": "dianben-f8-1201", "stratum": "殿本待审·库内 0–2 例生僻字",
          "status": "active" if clear else "uncertain",
          "input": {"ref_char": cards[cid].get("pre"), "pending_reason": cards[cid].get("kind"), "ctx": cards[cid].get("ctx")},
          "expected": {"char": v[5:]} if clear else {"char": None, "verdict": "uncertain"},
          "glyph_lib": ("admit" if not d.get("no_glyph_lib") else "no_glyph_lib") if clear else "none",
          "anchor": {"book": "96mid1ogzk", "vol": vol, "u": u, "page": int(page), "page_img": pg.name,
                     "content_sha": hashlib.sha256(pg.read_bytes()).hexdigest(), "page_image_size": list(Image.open(pg).size),
                     "space": "raw_page_px@top-right", "bbox": [round(float(x), 2) for x in box], "cell_at_cut": cid}}
    items.append(it)
(out / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), "utf-8")
from collections import Counter
meta = {"name": "decide-bench/human-gold-1130", "version": "4.0.0", "schema_version": 1, "created": "2026-12-01",
        "description": "殿本待审 F 类 8 格生僻字定字页：定字 6（入库 2、不入库 4）＋看不清 2",
        "total_samples": len(items), "sample_unit": "字格",
        "status_counts": dict(Counter(i["status"] for i in items)), "label_origin_counts": {"human": len(items)},
        "glyph_lib_counts": dict(Counter(i["glyph_lib"] for i in items)),
        "labeler": "Sheldon", "date_range": "2026-11-30..2026-11-30",
        "build_command": "python scripts/build_dianben_f8_1201.py --packs <册包根> --pages <原图根> --out decide-bench/human-gold-1130/v4"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), "utf-8")
print(meta)
