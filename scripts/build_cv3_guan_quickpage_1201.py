#!/usr/bin/env python3
"""殿本宫官 26 格（Sheldon 2026-11-26 快速确认页点选；ZM 12-01 补写人裁 confirm，批 zm-human-gongguan-20261201）
并入 char-groups/gold/guan/items.jsonl，version v3。幂等：已有同 (vol, u) 的 v3 行先去掉再加。

    python3 scripts/build_cv3_guan_quickpage_1201.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "char-groups" / "gold" / "guan"
SRC = ROOT / "source-zm-quickpage-1126"
TAG = "zm-quickpage-1126"
csv.field_size_limit(10 ** 8)

rows = list(csv.DictReader(open(SRC / "26格清单.tsv", encoding="utf-8"), delimiter="\t"))
ruling_ts = "2026-11-26T23:28:25Z"          # 裁定批 llm-ctx-20261126-ZM-gongguan-user 的写入时刻（逐格点选时刻未留）
out = []
for r in rows:
    sa = json.loads(r["seed_admit"])
    vol = f"{int(r['册']):02d}"
    out.append({
        "book": "96mid1ogzk", "vol": vol, "u": int(r["u"]), "cell": r["现行格号"], "char": r["所点字"],
        "group": "guan", "src": "human", "label_origin": "human", "status": "active",
        "by": "Sheldon（ZM 快速确认页，宫官组逐格点选；宮宫同字记宫）", "at": "2026-11-26", "labeled_at": ruling_ts,
        "stratum": "难例：整理本／机器放行字与刻形可疑不一致的宫官格（非随机抽样）", "stratum_weight": None,
        "machine_char": sa.get("char"), "machine_admit": bool(sa.get("admit")), "machine_channel": sa.get("channel"),
        "text_char_at_1201": r["现字"], "human_changed_machine": sa.get("char") != r["所点字"],
        "split": None, "tag": TAG,
        "anchor": {"book": "96mid1ogzk", "vol": vol, "u": int(r["u"]), "page": int(r["现行格号"].split(":")[1]),
                   "page_image_sha256": r["页图sha"], "space": "page_px@top-left", "bbox_xywh": json.loads(r["bbox_xywh"]),
                   "cut_pack": "cv0.7.116-c38/c39-g24-m3-rename", "cell_at_cut": r["现行格号"],
                   "cell_at_labeling": r["旧格号"], "crop": f"source-zm-quickpage-1126/char_patch/{r['字块图']}"},
        "events": {"ruling_batch": "llm-ctx-20261126-ZM-gongguan-user", "confirm_batch": "zm-human-gongguan-20261201"},
        "version": "v3",
        "note": "难例样本，不代表总体分布；量准确率可用，估总体放错率不可用",
    })
p = ROOT / "items.jsonl"
old = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
keep = [x for x in old if x.get("tag") != TAG]
dup = {(x["vol"], x.get("u")) for x in keep} & {(x["vol"], x["u"]) for x in out}
assert not dup, dup
p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in keep + out), encoding="utf-8")
print(f"guan: 原 {len(keep)} 行 + 新 {len(out)} 行；宫 {sum(x['char']=='宫' for x in out)}、官 {sum(x['char']=='官' for x in out)}；"
      f"人改机器 {sum(x['human_changed_machine'] for x in out)}")
