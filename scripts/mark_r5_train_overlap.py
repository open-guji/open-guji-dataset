#!/usr/bin/env python3
"""给殿本甲层（004-siku-v2-human/rare.jsonl 与 char-candidates 甲层）里疑与 r5 训练例是同一个物理字的格打标 `train_overlap: "r5"`。

背景（CV3 2026-12-01 人裁泄漏自查，CV0 定）：r5（cv `models/glyph_cnn_r5`）的真刻例训练集是 `cache/glyph_bench` 的 seen_train 档，
全部来自殿本 vol01 **旧图源**；004 分片是新图源，同一个物理字两边各有一张不同扫描的图。口径：新旧图源页号差 2（新＝旧−2），
同页同列、格号差 ≤2、同字，且训练那一格在 seen_train 档 → 打标。评测侧打标格不计分、剔掉数单报；不重训。

用法：python scripts/mark_r5_train_overlap.py <glyph_bench/items.jsonl>   # 取自 guji-workspace `_shared/train_bundle.zip`
局限：训练包是 2026-10-14 重打的，不是 09-17 训练当时那份，可能差几格。
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RARE = ROOT / "char-clustering/samples/004-siku-v2-human/rare.jsonl"
CANDS = ROOT / "char-candidates/items.jsonl"
PAGE_SHIFT, SLOT_TOL, TAG = 2, 2, "r5"


def num(t) -> int:
    m = re.match(r"-?\d+", str(t))
    return int(m.group()) if m else -999


def main() -> int:
    tr = collections.defaultdict(list)
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        i = json.loads(line)
        if i["split"] != "seen_train":
            continue
        v, p, c, s = i["id"].split(":")[-4:]
        tr[(v, num(p), num(c))].append((num(s), i["char"]))

    def hit(vol: str, page: int, col: int, slot: int, ch: str) -> bool:
        return any(cc == ch and abs(ss - slot) <= SLOT_TOL for ss, cc in tr.get((vol, page + PAGE_SHIFT, col), ()))

    rows, n = [json.loads(x) for x in RARE.read_text(encoding="utf-8").splitlines() if x.strip()], 0
    marked = set()
    for r in rows:
        _, v, p, c, s = r["id"].split(":")
        r.pop("train_overlap", None)
        if hit(v, num(p), num(c), num(s), r["char"]):
            r["train_overlap"] = TAG
            marked.add((int(re.sub(r"\D", "", v)), f"{p}:{c}:{s}"))
            n += 1
    RARE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    rows, m = [json.loads(x) for x in CANDS.read_text(encoding="utf-8").splitlines() if x.strip()], 0
    for r in rows:
        st = r.setdefault("stratum", {})
        st.pop("train_overlap", None)
        if r["id"].startswith("A:96mid1ogzk:") and (int(r["vol_n"]), r["id"].split(":", 3)[3]) in marked:
            st["train_overlap"] = TAG
            m += 1
    CANDS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"rare.jsonl 打标 {n}；char-candidates 甲层打标 {m}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
