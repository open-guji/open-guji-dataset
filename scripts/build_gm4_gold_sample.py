"""GM4：「逐格定字」金标抽样页（Artifact 6f8e1036…，Sheldon 11-07 点）→ human-review/gold-sample-1108/v1。

输入是 Artifact 读回的页内数据快照 source/page-data.json（items 文字信息＋labels 标注）；图没入库。
用法：python scripts/build_gm4_gold_sample.py human-review/gold-sample-1108/v1
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

out = Path(sys.argv[1])
d = json.loads((out / "source" / "page-data.json").read_text(encoding="utf-8"))
items = []
for it in d["items"]:
    lab = d["labels"][it["id"]]
    book, page, col, slot = re.match(r"(vol\d+):(\d+):(\d+):(\w+)$", it["id"]).groups()
    old = re.search(r"旧键 (\S+?)（页 (\d+)→(\d+)", it["fact"])
    ts = datetime.fromtimestamp(lab["at"] / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    kind = "cut_defect" if "切分缺陷" in it["fact"] else "ruling_confirm"
    accepted_default = lab["pick"] == it["pre"] and not lab["_v"].get("wrong")
    rec = {
        "id": f"goldsample:{it['id']}",
        "anchor": {"book": it["kind"], "ws": "siku-zongmu", "page": int(page), "col": int(col), "slot": slot,
                   "key": it["id"], "key_space": "rebind7 现格号（cv rebind7 后，非永久 u）",
                   "old_key": old.group(1) if old else None, "u": None, "bbox": None, "page_sha": None},
        "input": {"question": it["fact"], "context_left": it["left"], "context_right": it["right"],
                  "ref_char": it["ref_char"], "preselected": it["pre"], "cur": it.get("cur"), "cur_ref": it.get("cur_ref")},
        "expected": {"char": lab["pick"], "verdict": lab["verdict"], "other": lab["other"] or None, "wrong": bool(lab["_v"].get("wrong"))},
        "label_origin": "human", "labeler": "Sheldon", "labeled_via": "gold_sample_page", "ts": ts,
        "stratum": "试点·" + kind,
        "status": "uncertain" if (kind == "cut_defect" and it["id"].startswith("vol05")) else "active",
        "notes": ("接受预选字（点「对」）" if accepted_default else "改判（点「错」并给字）") + "；7 条总共 20 秒，试点",
    }
    items.append(rec)
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for r in items:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
meta = {"name": "human-review/gold-sample-1108", "version": "1.0.0", "schema_version": 1, "created": "2026-11-30",
        "description": "殿本 rebind7 后 7 个格的逐格定字金标抽样（试点）：5 条人裁字复核＋2 条切分截断复查", "status": "pilot",
        "total_samples": len(items), "sample_unit": "格", "label_origin_counts": {"human": len(items)},
        "labeler": "Sheldon", "date": "2026-11-07/08", "source": d["artifact"],
        "anchor_gaps": "u、bbox、页图 sha 未换算（待 ZM 补（随 #181，册号同时改新写法））；键为 rebind7 现格号，旧键见 anchor.old_key",
        "build_command": "python scripts/build_gm4_gold_sample.py human-review/gold-sample-1108/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(items), [i["expected"]["char"] for i in items])
