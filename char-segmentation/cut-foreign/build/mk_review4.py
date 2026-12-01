"""第三轮人审页（训练册、新旧模型分歧难例）：python mk_review4.py <out_dir>"""
import json, sys
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
out = Path(sys.argv[1]); (out / "img").mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1201)
V = "/home/user/vols/"
SRC = {"sj10": ("史記·10", V + "sj10/img"), "sj11": ("史記·11", V + "sj11/img"), "sj25": ("史記·25", V + "sj25/img"),
       "qtw039": ("全唐文·039", V + "qtw039/img"), "qtw050": ("全唐文·050", V + "qtw050/img"), "qtw054": ("全唐文·054", V + "qtw054/img"),
       "mbj2": ("朱·2", V + "mbj2/img"), "mj2": ("脉经·2", "/home/user/mj2/img"), "hs01": ("汉书·01", V + "hs01/img")}
rows = []
for l in open("real_pred.jsonl"):
    r = json.loads(l)
    if r["src"] == "hs01" and 39 <= r["page"] <= 96: continue        # 目录／职名页先不管
    r["A"], r["B"] = max(r["a"]), max(r["b"]); r["vname"] = SRC[r["src"]][0]
    r["key"] = f"{r['src']}:{r['page']}:{r['col']}:{r['slot']}{r['sub'] or ''}"
    rows.append(r)
STRATA = [("both_hi", lambda r: r["A"] >= 0.5 and r["B"] >= 0.5, 50), ("new_only", lambda r: r["A"] >= 0.5 and r["B"] < 0.3, 55),
          ("old_only", lambda r: r["B"] >= 0.5 and r["A"] < 0.3, 55), ("mid", lambda r: 0.25 <= max(r["A"], r["B"]) < 0.5, 45),
          ("heur_only", lambda r: r["nb"] >= 0.15 and max(r["A"], r["B"]) < 0.25, 35), ("ctl", lambda r: True, 36)]
picked, seen = [], set()
for why, pred, n in STRATA:
    c = [r for r in rows if r["key"] not in seen and pred(r)]
    byb = {}
    for r in c: byb.setdefault(r["book"], []).append(r)
    pop = {b: len(v) for b, v in byb.items()}
    lists = {b: list(rng.permutation(len(v))) for b, v in byb.items()}; k = 0
    while k < n and any(lists.values()):
        for b, li in lists.items():
            if li and k < n:
                r = byb[b][li.pop()]; seen.add(r["key"]); picked.append((r, why, pop[b])); k += 1
    print(why, "池子", pop, "取", k)
order = rng.permutation(len(picked)); items, meta, tiles = [], [], []; cache = {}
for n, j in enumerate(order):
    r, why, pop = picked[j]; p = f"{SRC[r['src']][1]}/{r['page']}.png"
    if p not in cache:
        if len(cache) > 8: cache.clear()
        cache[p] = Image.open(p).convert("L")
    im = cache[p]; x0, y0, x1, y1 = r["box"]; w, h = x1 - x0, y1 - y0
    P_ = h / max(0.3, r["hp"] or 1)
    cx0, cy0 = max(0, int(x0 - 0.5 * w)), max(0, int(y0 - 0.9 * P_)); cx1, cy1 = min(im.width, int(x1 + 0.5 * w)), min(im.height, int(y1 + 0.9 * P_))
    crop = im.crop((cx0, cy0, cx1, cy1)); s = 300 / crop.height
    crop = crop.resize((max(1, int(crop.width * s)), 300))
    cid = f"{r['vname']}:{r['page']}:{r['col']}:{r['slot']}{r['sub'] or ''}"
    ip = out / "img" / (r["key"].replace(":", "_") + ".png"); crop.save(ip)
    bx = [(x0 - cx0) * s, (y0 - cy0) * s, (x1 - cx0) * s, (y1 - cy0) * s]
    items.append({"id": cid, "vol": r["vname"], "page": r["page"], "col": r["col"], "img": str(ip), "screen": f"s{n // 12:02d}",
                  "compact": True, "show_w": int(crop.width * 150 / 300), "cells": [{"key": cid, "kind": "char", "box": bx}]})
    meta.append({**{k: r[k] for k in ("key", "src", "book", "vname", "page", "col", "slot", "sub", "box", "a", "b", "nb", "out", "hl", "hp", "aop", "ch", "clean")},
                 "id": cid, "why": why, "stratum_pop": pop, "n": n, "img": p})
    t = crop.convert("RGB"); d = ImageDraw.Draw(t); d.rectangle([bx[0], bx[1], bx[2] - 1, bx[3] - 1], outline=(255, 0, 0), width=2)
    tl = Image.new("RGB", (190, 334), "white"); tl.paste(t.crop((0, 0, 186, 300)), (2, 32))
    ImageDraw.Draw(tl).text((2, 4), f"#{n} {why} new{r['A']:.2f} old{r['B']:.2f}\n {r['src']} {r['aop']}", fill=(0, 0, 0)); tiles.append(tl)
open(out / "items.jsonl", "w").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items))
open(out / "meta.jsonl", "w").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in meta))
for k in range(0, min(len(tiles), 48), 16):
    cv = Image.new("RGB", (8 * 190, 2 * 334), "white")
    for i, t in enumerate(tiles[k:k + 16]): cv.paste(t, ((i % 8) * 190, (i // 8) * 334))
    cv.save(out / f"z_{k // 16:02d}.png")
print(len(items), Counter(m["why"] for m in meta), Counter(m["vname"] for m in meta))
