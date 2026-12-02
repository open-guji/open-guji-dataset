"""脉经第 1 册形近簇快审 275 格收存（CV4，2026-12-02）→ decide-bench/maijing/near-1202。

  python scripts/build_cv4_maijing_near_1202.py --pack1 <第 1 册冻结包产物根/1>

输入（都在 near-1202/）：page-items.jsonl（上页格：冻结格号、机器字、组）、raw-review.tsv（标注页 `review` 集合收回，CV0 原件）、
ubind.json（格号→u：按 manager crop.load_boxes 取的原图框（含备选列换列）对身份账 feedback/uid/1.jsonl 现存 u 框 IoU，最低 0.776、无重 u）。
输出：items.jsonl（点「对」的格 expected.char＝机器字；点「不对」后选字页定了字的格 expected.char＝选的字，严格码位）、
seg.jsonl（选字页标切分错的格，status=seg_defect，不计分）。raw-pick.tsv 是选字页收回原件。
split：页在 testsets/maijing/pages.yaml 第 1 册 split=test → test，否则 tune。**不并进上层 items.jsonl（已冻结的 1.0.0 测试集）**。
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "decide-bench/maijing/near-1202"
WS = "99k3i35yww"
PAGE = "https://claude.ai/artifact/4pCvwGSFb6ZWK6EFgBVFBd"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack1", required=True)
    a = ap.parse_args()
    raw_idx = json.loads((Path(a.pack1) / "_raw_index.json").read_text(encoding="utf-8"))
    pages = yaml.safe_load((ROOT / "testsets/maijing/pages.yaml").read_text(encoding="utf-8"))
    test_pages = {int(p["page"]) for p in pages["pages"] if str(p["vol"]) == "1" and p["split"] == "test"}
    sel = {json.loads(l)["id"]: json.loads(l) for l in (D / "page-items.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    ub = json.loads((D / "ubind.json").read_text(encoding="utf-8"))
    old = {}
    for l in (ROOT / "decide-bench/book-human/99k3i35yww/vol1-u/items.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(l)
        old[r["anchor"]["u"]] = r
    with (D / "raw-review.tsv").open(encoding="utf-8") as f:
        rev = {r["cell"]: r for r in csv.DictReader(f, delimiter="\t")}
    assert set(rev) == set(sel), "收回格与上页格不一致"
    with (D / "raw-pick.tsv").open(encoding="utf-8") as f:       # 不对 9 格的组内选字页（12-02 第二页）收回
        pick = {r["cell"]: r for r in csv.DictReader(f, delimiter="\t")}
    PICK_PAGE = "https://claude.ai/artifact/XbvdVTjUpRqVa19CYbonqr"
    ok, seg, wrong = [], [], []
    for key, s in sel.items():
        r, b = rev[key], ub[key]
        page = int(key.split(":")[1])
        sha = (raw_idx.get(f"{page}.png") or {}).get("sha256")
        o = old.get(b["u"])
        row = {"id": f"{WS}:{key}",
               "anchor": {"ws": WS, "book": "1", "page": page, "u": b["u"], "key_at_freeze": key, "space": "raw_page_px@top-right",
                          "bbox": b["bbox"], "cord_box_xywh": b["cord"], "page_image_sha256": sha, "bind_iou": b["iou"]},
               "group": s["group"], "machine": {"char": s["pre"], "admit": s["admit"], "channel": s["channel"]},
               "label_origin": "human", "by": "Sheldon", "level": "human", "labeled": "2026-12-02",
               "stratum": f"形近簇快审·{s['group']}", "split": "test" if page in test_pages else "tune",
               "status": "active", "source": {"page": PAGE, "collection": "review", "how": r["how"], "t_ms": int(r["t_ms"])}}
        if o:
            row["prior_label"] = {"shard": "decide-bench/book-human/99k3i35yww/vol1-u", "id": o["id"], "expected": o["expected"]}
        if r["verdict"] == "ok":
            row["expected"] = {"char": s["pre"]}
            ok.append(row)
        elif key in pick and pick[key]["result"].startswith("pick:"):
            ch = pick[key]["result"][5:]
            row["expected"] = {"char": ch, "machine_char_rejected": s["pre"]}
            row["source"]["pick"] = {"page": PICK_PAGE, "collection": "review", "t_ms": int(pick[key]["t_ms"])}
            row["history"] = [{"ts": "2026-12-02", "change": f"簇页点不对（机器字 {s['pre']}）→ 选字页定 {ch}"}]
            ok.append(row)
        elif key in pick and pick[key]["result"] == "seg":
            row["expected"] = {"verdict": "seg_defect", "machine_char_rejected": s["pre"]}
            row["status"] = "seg_defect"          # 切分错：不计分（CV0 转 CV2）
            row["source"]["pick"] = {"page": PICK_PAGE, "collection": "review", "t_ms": int(pick[key]["t_ms"])}
            seg.append(row)
        else:
            row["expected"] = {"verdict": "wrong", "machine_char_rejected": s["pre"]}
            row["status"] = "pending_char"
            wrong.append(row)
    assert not wrong, f"还有没选字的格：{[x['id'] for x in wrong]}"
    (D / "wrong.jsonl").unlink(missing_ok=True)
    for name, rows in (("items.jsonl", ok), ("seg.jsonl", seg)):
        (D / name).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sorted(rows, key=lambda x: x["id"])), encoding="utf-8")
    print(len(ok), len(seg), sum(x["split"] == "test" for x in ok), sum("prior_label" in x for x in ok + seg))


if __name__ == "__main__":
    main()
