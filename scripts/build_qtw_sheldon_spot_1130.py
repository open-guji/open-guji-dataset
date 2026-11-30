"""decide-bench/human-gold-1130 v2：全唐文 Sheldon 11-30 抽查 3 格（CV4 转）。

输入：source/CV4-抽查3格-Sheldon给字.tsv；u 取中心库 feedback/uid/<册>.jsonl（--uid 目录）；
框取册包 cell_shrink bbox_page（raw_page_px@top-right），页图 sha256 取包里 _raw_index.json（--packs，guji products pack fetch 的 main 包）。
用法：python scripts/build_qtw_sheldon_spot_1130.py --uid <中心库>/feedback/uid --packs <册包根> --out decide-bench/human-gold-1130/v2
"""
import argparse, csv, json
from pathlib import Path

PACKS = {"031": "cv0.9.4-c80-g-a7720e-k13-qtw031-ms5", "046": "cv0.9.4-c81-g-350dd9-k13-qtw046-ms7-a3"}
ap = argparse.ArgumentParser()
ap.add_argument("--uid", required=True); ap.add_argument("--packs", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
rows = list(csv.DictReader(open(out / "source/CV4-抽查3格-Sheldon给字.tsv", encoding="utf-8"), delimiter="\t"))
items = []
for r in rows:
    cell = r["cell"].split(":", 1)[1]
    vol, page = cell.split(":")[:2]; page = int(page)
    u = None
    for l in open(Path(a.uid) / f"{vol}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if d["page"] == page and cell in d["map"]:
            u = d["map"][cell]
    box = None
    for c in json.load(open(Path(a.packs) / vol / "cell_shrink" / f"p{page:04d}.json", encoding="utf-8"))["char_index"]["columns"]:
        for x in c["chars"]:
            if x["id"] == cell:
                box = x["bbox_page"]
    img = json.load(open(Path(a.packs) / vol / "_raw_index.json", encoding="utf-8")).get(f"{page}.png") or {}
    items.append({"id": f"qtw:{vol}:u{u}", "label_origin": "human", "labeler": "Sheldon（CV4 抽查，看图给字）",
                  "labeled_at": "2026-11-30", "batch": "qtw-spot-cv4-1130", "stratum": "AI 放行抽查（放行错疑似格）",
                  "status": "active" if (u is not None and box and img.get("sha256")) else "stale",
                  "input": {"machine_char": r["machine_char"]}, "expected": {"char": r["sheldon"]},
                  "anchor": {"book": "995ejelvk0", "vol": vol, "u": u, "page": page, "page_img": f"{page}.png",
                             "content_sha": img.get("sha256"), "space": "raw_page_px@top-right", "bbox": box,
                             "cell_at_cut": cell, "cut_pack": PACKS[vol]},
                  "note": r["note"]})
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
meta = {"name": "decide-bench/human-gold-1130", "version": "2.0.0", "schema_version": 1, "created": "2026-11-30",
        "description": "全唐文 Sheldon 11-30 抽查 3 格（CV4 转）：AI 放行错疑似格的人裁正字",
        "total_samples": len(items), "sample_unit": "字格", "label_origin": "human", "labeler": "Sheldon",
        "date_range": "2026-11-30", "status_counts": {s: sum(i["status"] == s for i in items) for s in {i["status"] for i in items}},
        "qtw_packs": PACKS,
        "build_command": "python scripts/build_qtw_sheldon_spot_1130.py --uid <中心库>/feedback/uid --packs <册包根> --out decide-bench/human-gold-1130/v2"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
