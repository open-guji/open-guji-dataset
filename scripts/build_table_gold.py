#!/usr/bin/env python3
"""表格页金标：由 guji-format 样例（char.json＋cord.json）转成 `table/<书id>/items.jsonl`，一页一条。

用法：
  python3 scripts/build_table_gold.py --samples <guji-format>/examples/spec-samples/tables \\
      --source shiji-08-109 --images images.json --out table/988g3f0wsu/items.jsonl
  加 --check 只比对，不写（内容不同退出码 1）。

- `--images`：{页号: 图 sha256}。样例的 cord v0.5 只有画布尺寸，不带图指纹，要另给（来源见 table/README.md）。
- 重跑结果固定；只覆盖同一批页，`history` 保留旧文件里的。人校过的条目（label_origin=human）不覆盖，只报出来。
- 坐标、行列、字都照抄样例；算出来的只有 `kind`（按 cells[].lane 是不是全为注）。
"""
import argparse
import json
import sys
from pathlib import Path

#: 样例目录 → 金标里的册别名（与 layout/items.jsonl 同一写法）
SOURCES = {"shiji-08-109": {"book": "sj08", "ws": "988g3f0wsu", "vol": "08", "source_rev": None,
                            "tags": {109: ["half", "gap"], 110: ["join"], 111: [], 112: ["half"]}}}
NOTE_LANES = {"solo", "right", "left"}


def _char(x, boxes):
    """[字, 框]；注文多一项 "note"。没有框的（正文列有的页没量）框写 null。"""
    out = [x["c"], boxes.get(x["a"])]
    return out + ["note"] if x.get("lane") in NOTE_LANES else out


def _kind(chars):
    n = sum(len(c) == 3 for c in chars)
    return "blank" if not chars else "main" if n == 0 else "note" if n == len(chars) else "mixed"


def convert(char: dict, cord: dict, src: dict, sha: dict[str, str]) -> list[dict]:
    parts = {}                                            # (页, 块) → 整表定义里的这一段
    for t in char.get("tables", []):
        for i, p in enumerate(t["parts"]):
            parts[p["page"], p.get("tab", 1)] = (t, p, i)
    rows = []
    for pc, pk in zip(char["pages"], cord["pages"], strict=True):
        assert pc["page"] == pk["page"], (pc["page"], pk["page"])
        page, boxes = pc["page"], {c["a"]: c["box"] for c in pk["cells"]}
        lines: dict[tuple, dict[int, list]] = {}
        body = []
        for col in pc["columns"]:
            if col.get("kind") != "table":
                body.append({"col": col["col"], "chars": [_char(x, boxes) for x in col["cells"]]})
                continue
            s, t, n = col["pos"]
            assert col["col"] == col["tab"] * 1_000_000 + s * 10_000 + t * 100 + n, col["col"]
            got = lines.setdefault((col["tab"], s, t), {})
            assert n == len(got) + 1, f"{page} 页 {col['pos']} 短行号不连续"
            got[n] = {"kind": "", "chars": [_char(x, boxes) for x in col["cells"]], **{k: col[k] for k in ("dir", "rot", "seg") if col.get(k)}}
        tables, cells = [], []
        for tc, tk in zip(pc.get("tables", []), pk.get("tables", []), strict=True):
            tab = tc["tab"]
            assert tab == tk["tab"]
            t, part, i = parts[page, tab]
            head = t.get("head", {})
            tables.append({"tab": tab, "box": tk["box"], "size": tc["size"], "merge": tc.get("merge", []),
                           "head": {"strips": head.get("strips", 0) if i == 0 else 0, "tiers": head.get("tiers", 0)},
                           "join": bool(part.get("join"))})
            for c in tk["cells"]:
                ls = lines.pop((tab, *c["at"]), {})
                cells.append({"tab": tab, "at": c["at"], "box": c["box"],
                              "lines": [{**v, "kind": _kind(v["chars"])} for _, v in sorted(ls.items())]})
        assert not lines, f"{page} 页有字的格在 cord 里没有格框：{sorted(lines)}"
        cells.sort(key=lambda c: (c["tab"], *c["at"]))
        cv = pk["canvas"]
        rows.append({
            "id": f"table:{src['ws']}:{src['vol']}:{page}",
            "anchor": {"book": src["book"], "page": page, "space": "raw_page_px@top-left"},
            "input": {"image_sha256": sha[str(page)], "width": cv["width"], "height": cv["height"],
                      "canvas": f"{src['vol']}/{cv['seq']}"},
            "expected": {"tables": tables, "cells": cells, "body_cols": body},
            "label_origin": "vision", "status": "active", "stratum": "shiji-shibiao", "tags": src["tags"].get(page, []),
            "source_events": [],
            "history": [{"ts": "2026-12-27T00:00:00Z", "change": "labeled",
                         "why": "看书影录字、量框；用户看过叠框预览，说标注很准；没有逐字校对"}]})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", type=Path, required=True)
    ap.add_argument("--source", choices=sorted(SOURCES), required=True)
    ap.add_argument("--images", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    d = a.samples / a.source
    new = convert(json.loads((d / "char.json").read_text(encoding="utf-8")),
                  json.loads((d / "cord.json").read_text(encoding="utf-8")), SOURCES[a.source],
                  json.loads(a.images.read_text(encoding="utf-8")))
    old = {}
    if a.out.exists():
        old = {r["id"]: r for r in map(json.loads, a.out.read_text(encoding="utf-8").splitlines())}
    out = dict(old)
    for r in new:
        o = old.get(r["id"])
        if o and o["label_origin"] == "human":
            print(f"跳过人校过的 {r['id']}", file=sys.stderr)
            continue
        if o:
            r["history"] = o["history"]
        out[r["id"]] = r
    text = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in out.values())
    if a.check:
        same = a.out.exists() and a.out.read_text(encoding="utf-8") == text
        print("一致" if same else "不一致")
        return 0 if same else 1
    a.out.write_text(text, encoding="utf-8")
    for r in new:
        e = r["expected"]
        ls = [l for c in e["cells"] for l in c["lines"]]
        n = sum(len(l["chars"]) for l in ls)
        print(r["id"], f"格 {len(e['cells'])}（空格 {sum(not c['lines'] for c in e['cells'])}）",
              f"短行 {len(ls)}（空行 {sum(l['kind'] == 'blank' for l in ls)}、注 {sum(l['kind'] == 'note' for l in ls)}、混 {sum(l['kind'] == 'mixed' for l in ls)}）",
              f"表内字 {n}，正文列 {len(e['body_cols'])} 列 {sum(len(b['chars']) for b in e['body_cols'])} 字")
    return 0


if __name__ == "__main__":
    sys.exit(main())
