# -*- coding: utf-8 -*-
"""殿本 06 官宫定字金标入库（CV4，2026-11-30）。
输入：cards.jsonl（建页时冻结的候选，含机器定字、bbox、页图 sha）、verdicts.jsonl（标注页读回；未点＝同意机器定字）、
      uid 账（feedback/uid/06.jsonl，取每页最后一条的 map）。
输出：char-groups/gold/guan/items.jsonl 追加 v2 行（已有同格的跳过）、decide-bench/gate-cases/dianben-gold.jsonl。
用法：build_cv4_guan_vol06_1130.py cards.jsonl verdicts.jsonl uid06.jsonl [--labeler ... --at ...]"""
import json, sys, pathlib
cards, verd, uid = sys.argv[1:4]
ROOT = pathlib.Path(__file__).resolve().parents[1]
V = {"g": "官", "gg": "宫", "o": "其他", "idk": None}
vd = {}
for l in open(verd, encoding="utf-8"):
    if l.strip():
        d = json.loads(l); vd[d["id"]] = d["verdict"]
last = {}
for l in open(uid, encoding="utf-8"):
    d = json.loads(l); last[d["page"]] = d["map"]
gold_path = ROOT / "char-groups/gold/guan/items.jsonl"
have = {json.loads(l)["cell"] for l in open(gold_path, encoding="utf-8") if l.strip()}
items, cases, stat = [], [], {}
for l in open(cards, encoding="utf-8"):
    c = json.loads(l); i = c["id"]
    v = vd.get(i)
    if v == "idk":
        stat["拿不准（不收）"] = stat.get("拿不准（不收）", 0) + 1; continue
    ch = V[v] if v else ("官" if c["cluster"] == "官" else "宫" if c["cluster"] == "宫" else "其他")
    changed = bool(v)
    u = last.get(c["page"], {}).get(i)
    row = {"book": "96mid1ogzk", "vol": "06", "u": u, "cell": i, "char": ch, "group": "guan", "src": "human", "label_origin": "human", "status": "active",
           "by": "Sheldon（CV4 标注页，按机器定字聚类、全对不点；看图只按刻形）", "at": "2026-11-30", "stratum": c["cluster"] + ("·对照" if c["control"] else ""),
           "machine_char": c["machine_char"], "machine_admit": c["admit"], "human_changed_machine": changed, "split": "test",
           "anchor": {"book": "96mid1ogzk", "vol": "vol06", "page": c["page"], "page_img": c["page_img"], "content_sha": c["content_sha"],
                      "space": "raw_page_px@top-right", "bbox": c["bbox_page_raw_top_right"], "cut_pack": "cv0.7.116-c23-g24-m3-rename", "cell_at_cut": i, "u": u},
           "version": "v2", "note": "殿本 06 官宫金标；宮宫同字记宫；对照格＝3a 前三含官宫但机器定字不是官宫"}
    stat[ch] = stat.get(ch, 0) + 1
    if i not in have:
        items.append(row)
    if ch in ("官", "宫"):
        cases.append({"book": "96mid1ogzk", "cell": i, "u": u, "category": "gold_char", "expect": "gold_char", "gold": ch, "channel": "guan-vol06-1130"})
with open(gold_path, "a", encoding="utf-8") as f:
    for r in items:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
# 旧 7 格（06 册，v1）也进回归例
for l in open(gold_path, encoding="utf-8"):
    r = json.loads(l)
    if r["vol"] == "06" and r["char"] in ("官", "宫") and r["cell"] not in {c["cell"] for c in cases}:
        cases.append({"book": "96mid1ogzk", "cell": r["cell"], "u": r["u"], "category": "gold_char", "expect": "gold_char", "gold": r["char"], "channel": "guan-v1"})
with open(ROOT / "decide-bench/gate-cases/dianben-gold.jsonl", "w", encoding="utf-8") as f:
    for r in cases:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("新增金标", len(items), "回归例", len(cases), stat)
