"""全唐文新册分片 decide-bench/qtw-new（CV4，2026-11-30）：031、046（cv 0.9.4 起的新册）人裁金标。

用法：python decide-bench/tools/build_qtw_new.py <分片目录> <产物根> <gold-031.jsonl> <pack-031.jsonl> <gold-046.jsonl> <pack-046.jsonl> …
<产物根>：含 <册>/_raw_index.json 的目录（册包取回处，如 <书仓>/products），给每格挂页图 sha256（全唐文没有 u 账，anchor.u=null）
输入：select_gold.py（事件人裁，按原图框绑格）与 gold_from_pack.py（包内 channel=human 的格）的输出，按 vol 配对给。
合并：同页、框 IoU>0.5 视为同格；事件人裁优先，包内人裁补缺；两边字不同的格记 status=disputed（不评测，留待人核）。
收 agree_ref／no_ref／override_ref／dataset 与包内人裁；differ_unclear（人裁字≠参校本且无推翻痕迹）收为 stratum=人裁·异于参校·待核、status=review，不评测。
"""
import collections, json, sys
from pathlib import Path

out = Path(sys.argv[1]); prod = Path(sys.argv[2]); files = sys.argv[3:]
raw = {}
assert len(files) % 2 == 0


def iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    i = max(0, x2 - x1) * max(0, y2 - y1)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0


items, cnt = [], collections.Counter()
for k in range(0, len(files), 2):
    gold = [json.loads(l) for l in open(files[k])]
    _v = Path(files[k]).stem.split("-")[-1]
    raw[_v] = json.load(open(prod / _v / "_raw_index.json"))
    pack = [json.loads(l) for l in open(files[k + 1])]
    merged = []
    for g in gold:
        if g.get("char") and not g.get("defect"):
            merged.append(dict(g, _src="event"))
    for p in pack:
        if not p.get("char") or p.get("defect"):
            continue
        pg = p["id"].split(":")[1]
        m = [x for x in merged if x["id"].split(":")[1] == pg and iou(x["bbox"], p["bbox"]) > 0.5]
        if not m:
            merged.append(dict(p, _src="pack"))
        elif m[0]["char"] != p["char"]:
            m[0]["_disputed"] = p["char"]
    for g in merged:
        cls = g["cls"].replace("包内人裁·", "")
        status = "active"
        if g.get("_disputed"):
            status, stratum = "disputed", "人裁·事件与包内不一致"
        elif cls == "differ_unclear":
            status, stratum = "review", "人裁·异于参校·待核"
        else:
            stratum = ("包内人裁·" if g["_src"] == "pack" else "人裁·") + cls
        _, pg, col, slot = g["id"].split(":", 3)
        items.append({
            "id": f"{g['book_ws']}:{g['id']}",
            "anchor": {"ws": g["book_ws"], "book": g["vol"], "u": None, "page": int(pg), "key_at_freeze": g["id"],
                       "page_image_sha256": raw[g["vol"]][f"{pg}.png"]["sha256"], "space": "raw_page_px@top-right", "bbox": [round(v, 1) for v in g["bbox"]]},
            "input": {"ref_char": g.get("ref"), "cls": cls, "batch": g.get("batch"), "reason": g.get("reason")},
            "expected": {"char": g["char"]},
            "label_origin": "human", "stratum": stratum, "status": status, "book_title": "全唐文",
            "source_events": [g["event"]] if g.get("event") else [],
            "history": [{"ts": "2026-11-30", "change": "created",
                         "why": "decide-bench 全唐文新册（CV4）：事件人裁＋包内人裁，未逐格抽审" + (f"；包内字 {g['_disputed']}" if g.get("_disputed") else "")}],
        })
        cnt[(g["vol"], status, stratum)] += 1
out.mkdir(parents=True, exist_ok=True)
(out / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")
print(len(items))
for k, n in sorted(cnt.items()):
    print(*k, n)
