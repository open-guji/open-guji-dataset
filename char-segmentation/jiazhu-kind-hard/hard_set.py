"""小注格类型难例集：cut-bench 金标格里，现行几何判据判错类型的格，加分类器与金标不一致的格（疑金标错，待人看）。
    python hard_set.py --work <bench work> --book <书id> --model m.pt --out hard_<书>.jsonl
一行一格：book、vol、page、col、slot（金标格号，a/b 并成一格）、bbox_raw_tr（raw_page_px@top-right 的 x0,y0,x1,y1）、
page_image_sha256、gold（大字／雙行／半格，来自 cut-bench 金标）、baseline（现行判的）、net（分类器判的）与概率、tag、source。
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
import torch

from harvest import crop, xfit
from kinds_eval import NAME, line, slots
from train import net, predict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--book", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    bdir = next(p for p in (work / "bench").iterdir() if (p / "gold").exists())
    bj = json.loads((bdir / "bench.json").read_text(encoding="utf-8"))
    pred_root = work / "pred" / "ws" / "products"
    m = net(); m.load_state_dict(torch.load(a.model)); m.eval()
    rows = []
    for gf in sorted((bdir / "gold").glob("*.jsonl")):
        vol, page = gf.stem.rsplit("-", 1)
        page = int(page)
        cand = list((bdir / "data_full").glob(f"*/{page}.png"))
        imgs = [c for c in cand if c.parent.name.lstrip("0").replace("vol", "") == vol.lstrip("0").replace("vol", "")] or cand
        img = cv2.imread(str(imgs[0]), cv2.IMREAD_GRAYSCALE) if imgs else None
        if img is None:
            continue
        W = img.shape[1]
        sha = hashlib.sha256(imgs[0].read_bytes()).hexdigest()
        pf = pred_root / vol / "row_segment" / f"p{page:04d}.json"
        pcols = {}
        if pf.exists():
            pd = json.loads(pf.read_text(encoding="utf-8"))
            pd = pd["cells"] if "cells" in pd else pd
            pcols = {c["col"]: c for c in pd["columns"]}
        for ln in gf.read_text(encoding="utf-8").splitlines():
            g = json.loads(ln)
            if g.get("label_origin") not in ("human", "checked") or g.get("status") != "active":
                continue
            gs = slots(g["cells"], "quad")
            if not gs:
                continue
            slot_ids = sorted({c["slot"] for c in g["cells"] if c.get("kind") not in (None, "blank")},
                              key=lambda s_: min(p[1] for c in g["cells"] if c["slot"] == s_ for p in c["quad"]))
            pc = pcols.get(g["col"])
            ps = slots(pc["cells"], "quad_page") if pc else []
            lo = min(s[0] for s in gs + ps); hi = max(s[1] for s in gs + ps)
            pa = line(ps, lo, hi)
            fx = xfit([(s[0], s[1], s[3], s[4]) for s in gs if s[2] != 2] or [(s[0], s[1], s[3], s[4]) for s in gs])
            X, meta = [], []
            for k, (y0, y1, cl, sx0, sx1) in enumerate(gs):
                x0, x1 = (sx0, sx1) if cl != 2 else fx((y0 + y1) / 2)
                p = crop(img, W - x1, W - x0, y0, y1)
                if p is None:
                    continue
                seg = pa[int(y0 - lo):int(y1 - lo)]
                base = int(np.bincount(seg, minlength=4).argmax()) if len(seg) else 3
                X.append(p); meta.append((k, y0, y1, cl, x0, x1, base))
            if not X:
                continue
            pr = predict(m, np.stack(X))
            for (k, y0, y1, cl, x0, x1, base), p in zip(meta, pr):
                q = int(p.argmax())
                if base == cl and q == cl:
                    continue
                tag = ("现行错、分类器对" if base != cl and q == cl else "现行错、分类器也错" if base != cl
                       else "现行对、分类器不同意（疑金标或分类器错，待人看）")
                rows.append({"book": a.book, "vol": vol, "page": page, "col": g["col"],
                             "slot": slot_ids[k] if k < len(slot_ids) else None,
                             "bbox_raw_tr": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                             "page_image_sha256": sha, "gold": NAME[cl], "gold_origin": g["label_origin"],
                             "baseline": NAME[base], "net": NAME[q], "net_p": [round(float(v), 3) for v in p],
                             "tag": tag, "source": "cut-bench 金标 × cv dev d4ca81c 切字（CV2 Q3，2026-11-30）"})
    Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    from collections import Counter
    print(a.book, len(rows), Counter(r["tag"] for r in rows))


if __name__ == "__main__":
    main()
