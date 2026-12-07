#!/usr/bin/env python3
"""无整理本（无金标）册：把「看过的整列」回收成 cut-bench 金标。

背景：manager doc/1-新书启动/README.md「没有整理本的书」——开书体检抽 30 页看图，看过的整列当天回收成金标，
键＝页号＋原图 sha256，下一册／下一轮改算法就有这本书的小金标。本脚本只做「产物包 → 金标 jsonl」这一步，
不判对错：判定写在 --spec 里（谁看的、看到什么程度、哪些列有疑问不收、哪些列要打标）。

    # 1. 取产物包（只要这三步；GUJI_DATA_TOKEN 用读令牌）
    guji pipeline products pack fetch <册> -w <书仓> --label <标签> --to /tmp/prod --steps row_segment,cell_shrink,border_detect
    # 2. 先 dry-run 看账，再 --write
    python build/recover_ungolded.py --bench char-segmentation/cut-bench --short mbj --vol 1 \
        --pack-vol /tmp/prod/1 --pack-label <标签> --spec <spec.json> [--write]

spec.json（样例见 mbj/reviews/health-1206.json）：
  round        本轮名（写进每列 review）            level      count｜cut（checked_level，没逐列 1 倍看就写 count）
  by / channel / actor_level   谁看的、怎么看的、人还是 ai（ai 的不冒充 human）
  source       写进每列 source 的一句话             groups     {组名: [页…]}（random／hard 等，写成每列 tags: 样本组）
  doubt        ["页:列", …] 有疑问的列：不升 checked，保持 silver／draft，打 tag doubt_<round>
  col_tags     {"页:列": [tag…]}  例：印章格、墨粘连
  pinned_tag   带 manual_cells 旗的列加的 tag（缺省 pinned_ai；人钉的列由人把 label_origin 另改 human）

规则：
- 已是 human／checked（非 needs_fix）的列原样保留，不覆盖（人确认过的历史不丢）；只升 silver／draft／缺的列；
- 空白格（kind blank）不进 L1，与 cv cut_bench.gold_from_pack 一致；
- page_image_sha256 取产物包 _raw_index.json（<页>.png 的 sha256），不用下原图；
- 输出 <bench>/<short>/<vol>-<页4位>.jsonl；bench.json 的页表、页图 sha、splits 由 testsets/gen.py 从 pages.yaml 生成，
  本脚本只打印要加进 pages.yaml 的新页行（--print-pages），不手改生成物。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def cols_of_page(pack_vol: Path, page: int) -> list[dict]:
    pj = f"p{page:04d}.json"
    cells = json.loads((pack_vol / "row_segment" / pj).read_text())["cells"]
    chars = json.loads((pack_vol / "cell_shrink" / pj).read_text())["char_index"]
    tight = {c["col"]: {(ch.get("slot"), ch.get("sub")): ch for ch in c.get("chars", [])} for c in chars["columns"]}
    out = []
    for col in cells["columns"]:
        c = col["col"]
        items = []
        for cell in col.get("cells", []):
            if cell.get("kind") in ("blank", None):
                continue
            t = tight.get(c, {}).get((cell.get("slot"), cell.get("sub")))
            items.append({"slot": cell.get("slot"), "sub": cell.get("sub"), "kind": cell.get("kind"),
                          "quad": cell.get("quad_page"), "tight": t.get("bbox_page") if t else None})
        out.append({"col": c, "flags": col.get("flags") or [], "cells": items})
    return out


def same_geom(a: list[dict], b: list[dict], tol: float = 2.0) -> bool:
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        qx, qy = x.get("quad"), y.get("quad")
        if not qx or not qy:
            return False
        if any(abs(p[1] - q[1]) > tol or abs(p[0] - q[0]) > tol for p, q in zip(qx, qy)):
            return False
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", required=True, help="cut-bench 根（含 <short>/）")
    ap.add_argument("--short", required=True)
    ap.add_argument("--vol", required=True)
    ap.add_argument("--pack-vol", required=True, help="取下来的产物包册目录（含 row_segment／cell_shrink／_raw_index.json）")
    ap.add_argument("--pack-label", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    spec = json.loads(Path(a.spec).read_text())
    pv, d = Path(a.pack_vol), Path(a.bench) / a.short
    raw = json.loads((pv / "_raw_index.json").read_text())
    groups: dict[int, str] = {}
    for g, pages in spec["groups"].items():
        for p in pages:
            groups[int(p)] = g
    doubt = set(spec.get("doubt", []))
    col_tags = spec.get("col_tags", {})
    level = spec.get("level", "count")
    rnd = spec["round"]
    review = {"round": rnd, "label": "ok", "bad": [], "level": level, "by": spec.get("by", ""),
              "channel": spec.get("channel", "agent"), "actor_level": spec.get("actor_level", "ai")}
    stat = dict(upgraded=0, kept=0, doubt=0, new=0, kept_geom_differs=[])
    new_pages = []
    shas = {}
    for page in sorted(groups):
        sha = raw[f"{page}.png"]["sha256"]
        shas[page] = sha
        f = d / f"{a.vol}-{page:04d}.jsonl"
        old = {}
        if f.exists():
            for ln in f.read_text().splitlines():
                if ln.strip():
                    g = json.loads(ln)
                    old[g["col"]] = g
        else:
            new_pages.append(page)
        rows = []
        for c in cols_of_page(pv, page):
            key = f"{page}:{c['col']}"
            o = old.get(c["col"])
            if o and o["label_origin"] in ("human", "checked") and o.get("status") != "needs_fix":
                if not same_geom(o["cells"], c["cells"]):
                    stat["kept_geom_differs"].append(key)
                stat["kept"] += 1
                rows.append(o)
                continue
            tags = list(o["tags"]) if o else []
            tags += [f"sample_{groups[page]}_{rnd}"] + col_tags.get(key, [])
            if "manual_cells" in c["flags"] or "manual" in c["flags"]:
                tags.append(spec.get("pinned_tag", "pinned_ai"))
            row = {"id": key, "page": page, "col": c["col"], "vol": a.vol,
                   "n": len(c["cells"]), "kinds": [i["kind"] for i in c["cells"]], "cells": c["cells"],
                   "page_image_sha256": sha, "pack": a.pack_label}
            if key in doubt:
                row.update(label_origin="silver", status="draft", tags=tags + [f"doubt_{rnd}"])
                stat["doubt"] += 1
            else:
                row.update(label_origin="checked", status="active", checked_level=level, tags=tags,
                           source=spec["source"], review=(o or {}).get("review", []) + [review])
                stat["upgraded"] += 1
            rows.append(row)
        if a.write:
            d.mkdir(parents=True, exist_ok=True)
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(json.dumps(stat, ensure_ascii=False))
    print("新页（要进 testsets/<书>/pages.yaml，并请 GM2／CV0 freeze）:", {p: groups[p] for p in new_pages})
    print("页图 sha（新页）:", {p: shas[p] for p in new_pages})


if __name__ == "__main__":
    main()
