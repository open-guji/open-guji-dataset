"""冻结出口闸格级评测集：python freeze.py <sources.json> <out 目录（本分片根）>

把「人判过对错的字框」连同当时那一页的切分结果（各列各格的框、格距、折线、人钉标记）冻下来。
bench `cut-gate-cell` 拿原图＋这份冻结的切分结果直接调 cut_gate 的格级检测函数，不重跑切分——
所以以后切分怎么改，这些标签都还对得上（标的是「这个框」，不是「这个格号」）。

sources.json：[{"short": "shiji", "book_id": "…", "vol": "42", "prod": "<产物/册>", "img": "<原图目录>", "src": "<产物来源说明>",
               "labels": [{"page", "col", "slot", "sub", "box"(左上原点), "label": "bad|ok", "tier", "split", "source", …}]}]
标签里的 box 与产物里同格的框差 > 6px 的不收（产物不是标注时那一份）。
"""
import hashlib
import os, json, sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

TOL = 6


def to_tl(b, W):
    return [int(round(W - b[2])), int(round(b[1])), int(round(W - b[0])), int(round(b[3]))]


def layer(p, name):
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    return d.get(name) or d


def freeze_page(prod, page, W, H, want_cols):
    f = Path(prod) / "cell_shrink" / f"p{page:04d}.json"
    ci = layer(f, "char_index")
    rs = layer(Path(prod) / "row_segment" / f.name, "cells")
    rcols = {c["col"]: c for c in rs.get("columns") or []}
    cols = []
    for c in ci.get("columns") or []:
        rc = rcols.get(c["col"]) or {}
        rcell = {(x["slot"], x.get("sub") or None): x for x in rc.get("cells") or []}
        cells = []
        for ch in c.get("chars") or []:
            if ch.get("cell_type") != "char" or not ch.get("bbox_page"):
                continue
            r = rcell.get((ch["slot"], ch.get("sub") or None)) or {}
            o = {"slot": ch["slot"], "sub": ch.get("sub") or None, "bbox_page": [round(float(v), 2) for v in ch["bbox_page"]]}
            if "manual" in (r.get("flags") or []):
                o["manual"] = True
            if c["col"] in want_cols and (r.get("seam_top") is not None or r.get("seam_bottom") is not None) and ch.get("bbox_col"):
                o["bbox_col"] = [float(v) for v in ch["bbox_col"]]
                o["x0"] = float(r["x0"])
                o["seam_top"], o["seam_bottom"] = r.get("seam_top"), r.get("seam_bottom")
            cells.append(o)
        col = {"col": c["col"], "period": rc.get("period"), "cells": cells}
        if "manual_cells" in (rc.get("flags") or []):
            col["manual_cells"] = True
        cols.append(col)
    return cols


def main(src_json, out):
    out = Path(out)
    srcs = json.loads(Path(src_json).read_text(encoding="utf-8"))
    by_short = defaultdict(list)
    for s in srcs:
        by_short[s["short"]].append(s)
    counts = {}
    only = set(filter(None, os.environ.get("ONLY", "").split(",")))   # 只重建这几本（别的书原样留着，counts.json 只换这几项）
    if only and (out / "counts.json").exists():
        counts = json.loads((out / "counts.json").read_text(encoding="utf-8"))
    for short, group in by_short.items():
        if only and short not in only:
            continue
        d = out / short
        (d / "pages").mkdir(parents=True, exist_ok=True)
        labels, bench, drop = [], {"book": group[0]["book_id"], "short": short, "vols": {}}, Counter()
        vol_pages, vol_src = defaultdict(list), defaultdict(list)     # 同一册可以有几个来源（各管各的页；同页不能冻两次）
        for s in group:
            vol, prod, img = str(s["vol"]), Path(s["prod"]), Path(s["img"])
            by_page = defaultdict(list)
            for l in s["labels"]:
                by_page[int(l["page"])].append(l)
            pages = []
            for page in sorted(by_page):
                ip = img / f"{page}.png"
                if not ip.exists() or not (prod / "cell_shrink" / f"p{page:04d}.json").exists():
                    drop["缺原图或产物"] += len(by_page[page]); continue
                W, H = Image.open(ip).size
                cols = freeze_page(prod, page, W, H, {int(l["col"]) for l in by_page[page]})
                idx = {(c["col"], x["slot"], x["sub"]): x for c in cols for x in c["cells"]}
                kept = 0
                for l in by_page[page]:
                    x = idx.get((int(l["col"]), int(l["slot"]), l.get("sub") or None))
                    if x is None:
                        drop["产物里没有这格"] += 1; continue
                    box = to_tl(x["bbox_page"], W)
                    if max(abs(a - b) for a, b in zip(box, l["box"])) > TOL:
                        drop["框与标注时不同"] += 1; continue
                    if x.get("manual") or next(c for c in cols if c["col"] == int(l["col"])).get("manual_cells"):
                        drop["人钉格"] += 1; continue
                    key = f"{short}:{vol}:{page}:{l['col']}:{l['slot']}{l.get('sub') or ''}"
                    labels.append({"key": key, "book": short, "book_id": s["book_id"], "vol": vol, "page": page, "col": int(l["col"]),
                                   "slot": int(l["slot"]), "sub": l.get("sub") or None, "box": box,
                                   **{k: v for k, v in l.items() if k not in ("page", "col", "slot", "sub", "box")}})
                    kept += 1
                if not kept:
                    continue
                rec = {"vol": vol, "page": page, "page_sha256": hashlib.sha256(ip.read_bytes()).hexdigest(), "img_wh": [W, H],
                       "src": s["src"], "columns": cols}
                pages.append(rec)
            if pages:
                dup = {r["page"] for r in pages} & {r["page"] for r in vol_pages[vol]}
                if dup:
                    raise SystemExit(f"{short} 册 {vol} 的页 {sorted(dup)} 出现在两个来源里：同一页只能冻一次切分")
                vol_pages[vol] += pages
                if s["src"] not in vol_src[vol]:
                    vol_src[vol].append(s["src"])
        for vol, pages in vol_pages.items():
            pages.sort(key=lambda r: r["page"])
            with (d / "pages" / f"{vol}.jsonl").open("w", encoding="utf-8") as fo:
                for rec in pages:
                    fo.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")
            bench["vols"][vol] = {"pages": [r["page"] for r in pages], "src": "；".join(vol_src[vol])}
        labels.sort(key=lambda x: (x["vol"], x["page"], x["col"], x["slot"], x["sub"] or ""))
        (d / "labels.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in labels), encoding="utf-8")
        (d / "bench.json").write_text(json.dumps(bench, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        c = Counter((x["tier"], x["split"], x["label"]) for x in labels)
        counts[short] = {"labels": len(labels), "pages": sum(len(v["pages"]) for v in bench["vols"].values()),
                         "by": {f"{t}/{s}/{l}": n for (t, s, l), n in sorted(c.items())}, "dropped": dict(drop)}
        print(short, counts[short])
    (out / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
