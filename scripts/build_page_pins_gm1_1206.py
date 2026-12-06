"""page-pins 金标（GM1 2026-12-06）：页钉位「页 ↔ 整理本半叶」首末列对不对，用来给 `guji start page-edges` 做召回／查准回归（bench gm1-pins-tool）。

输入在 page-pins/sources/：
  human-1204.json      12-04 sheldon 网站人标（全唐文 060、057 各 30 页；汉书 01 30 页）。ok／bad＋备注。
  ai-postfix-1206.json 12-06 AI 看书影（修复后整理本）：参照文字有改动的页＋新种子页，均判对。
  ai-night-1206.json   12-06 夜 AI 看书影：整行偏移 12 页（bad，分两种缺陷）＋441 清单「仍错」抽样 4 页（ok，假报）。
用法：python scripts/build_page_pins_gm1_1206.py  （重跑结果不变）
"""
import json
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "page-pins"
S = D / "sources"
TS = "2026-12-06T00:00:00Z"
PRE = "qtw_kanripo_grid.txt"          # 12-04 标注时的整理本（回测用它能复现 8 个问题页中的 7 个）
POST = "qtw_kanripo_grid6.txt"        # 12-06 修复后整理本（060／057 现行）
BAD_NOTE_OK = {("060", 89)}           # 人标判对但备注「结尾多出」，按口径记错

items = []
def add(book, vol, page, head, sha, verdict, origin, ref_state, ref_file, defect, note, src, at=None):
    items.append({
        "id": f"pins:{book}:{vol}:{page}:{ref_state}",
        "anchor": {"book": book, "vol": vol, "page": page, "sha256": sha, "head": head},
        "input": {"ref_state": ref_state, "ref_file": ref_file, "source": src},
        "expected": {"verdict": verdict, "defect": defect},
        "label_origin": origin, "status": "active", "note": note,
        "history": [{"change": "created", "ts": at or TS, "why": src}],
    })

for r in json.load(open(S / "human-1204.json", encoding="utf-8")):
    v = r["verdict"]; note = r["note"]
    if (r["vol"], r["page"]) in BAD_NOTE_OK and r["book"] == "995ejelvk0" and v == "ok":
        v = "bad"; note = (note or "") + "（人标判对但备注结尾多出，按错计；口径见 GM1 修复后复核）"
    qtw = r["book"] == "995ejelvk0"
    add(r["book"], r["vol"], r["page"], r["head"], r["sha"], v, "human", "pre-fix-1204" if qtw else "n/a",
        PRE if qtw else None, "fold_chars" if v == "bad" else None, note, "12-04 sheldon 网站人标，每册 30 页", r["at"])

for r in json.load(open(S / "ai-postfix-1206.json", encoding="utf-8")):
    add(r["book"], r["vol"], int(r["page"]), r["head"], r["sha"], "ok", "ai", "post-fix-1206", POST, None,
        "AI 按 1 倍书影看首末列，对整理本该半叶首末行逐字一致", "12-06 GM1 修复后复核，种子 " + r["seed"])

for r in json.load(open(S / "ai-night-1206.json", encoding="utf-8")):
    add("995ejelvk0", r["vol"], r["page"], r["head"], r["sha"], r["verdict"], "ai", "current-1206n", r["ref_file"],
        r["defect"], r["note"], "12-06 夜 GM1 看图（page-edges 重扫候选／441 清单抽样）")

items.sort(key=lambda x: (x["anchor"]["book"], x["anchor"]["vol"], x["anchor"]["page"], x["input"]["ref_state"]))
ids = [i["id"] for i in items]
assert len(ids) == len(set(ids)), "id 重复"
with open(D / "items.jsonl", "w", encoding="utf-8") as f:
    for i in items: f.write(json.dumps(i, ensure_ascii=False, sort_keys=True) + "\n")
from collections import Counter
print(len(items), Counter((i["label_origin"], i["expected"]["verdict"], i["expected"]["defect"]) for i in items))
