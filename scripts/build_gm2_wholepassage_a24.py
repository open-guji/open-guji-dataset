"""GM2：殿本（96mid1ogzk）日曰、己已巳 整段文意判字试点的 A24 金标（2026-11-08）→ context-correction/wholepassage-a24-1108/v1。

源表 source/试点结果-金标-A24-2026-11-08.tsv 用的是当时 r7 产物的格号（页:列:格），会漂；这里按 book-text 现行
char.json／cord.json 换成 u＋页图 bbox＋页图 sha256，并用当时记下的 8 字上下文（source/试点结果-待金标清单.md）核对对上的是同一格。
用法：python scripts/build_gm2_wholepassage_a24.py --book-text <book-text 检出> --out context-correction/wholepassage-a24-1108/v1
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--book-text", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
BT = Path(a.book_text) / "Book/g/z/k/96mid1ogzk/default"
src = out / "source"
ctx = {}
for ln in (src / "试点结果-待金标清单.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+:\d+:\d+) \((vol\d+)-\d+\) \|.*\| ([^|]*【[^】]*】[^|]*) \|\s*$", ln)
    if m:
        ctx[(m[2], m[1])] = m[3].strip()
rows = []
for ln in (src / "试点结果-金标-A24-2026-11-08.tsv").read_text(encoding="utf-8").splitlines():
    f = ln.split("\t")
    if ln.startswith("#") or f[0] == "格" or len(f) < 9:
        continue
    rows.append(dict(zip(["cell", "vol", "layer", "machine", "ref", "admit", "gold", "ok", "basis"], f)))
cache = {}


def vol(v):
    if v not in cache:
        n = int(v[3:])
        ch = json.loads((BT / f"{n:03d}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{n:03d}.cord.json").read_text(encoding="utf-8"))
        flat = [x for p in ch["pages"] for c in p["columns"] for x in c["cells"]]
        boxes, imgs = {}, {}
        for p in co["pages"]:
            imgs[p["page"]] = p["image"]
            for x in p.get("cells", []):
                boxes[x["a"]] = x["box"]
        cache[v] = (ch, flat, {x["a"]: i for i, x in enumerate(flat)}, boxes, imgs)
    return cache[v]


GROUP = {"日": "日曰", "曰": "日曰", "己": "己已巳", "已": "己已巳", "巳": "己已巳"}
items = []
for r in rows:
    ch, flat, idx, boxes, imgs = vol(r["vol"])
    key = r["cell"]
    i = idx.get(key)
    page = int(key.split(":")[0])
    pending = r["gold"].startswith("待")
    lean = re.search(r"A24 傾向 (\S)", r["basis"])
    it = {"id": f"siku:{r['vol']}:{key}", "label_origin": "ai", "labeler": "A24（CV4 前身），看放大裁图＋整段文意",
          "batch": "wholepassage-pilot-1108", "ts": "2026-11-08",
          "stratum": {"放行": "新法放行且与整理本不同", "分歧": "新法两路分歧"}.get(r["layer"], r["layer"]),
          "status": "uncertain" if pending else "active",
          "input": {"machine_char_r7": r["machine"], "ref_char": r["ref"], "wholepassage_admit": r["admit"], "basis": r["basis"],
                    "context_at_labeling": ctx.get((r["vol"], key))},
          "expected": {"char": None if pending else r["gold"]}}
    if pending:
        it["expected"]["candidates"] = list(GROUP.get(r["machine"], "")) or None
        it["expected"]["ai_lean"] = lean[1] if lean else None
        it["note"] = "A24 定不了（图上三形分不开、文意两读），留给 Sheldon；评测跳过"
    if i is None:
        it["status"] = "stale"
        it["anchor"] = {"book": "96mid1ogzk", "vol": r["vol"], "cell_key_at_labeling": key, "product_at_labeling": "r7"}
    else:
        x = flat[i]
        it["id"] = f"siku:{r['vol']}:u{x.get('u')}"   # 按 u 起名，不用旧格号
        img = imgs.get(page) or {}
        before = "".join(y.get("c", "") for y in flat[max(0, i - 8):i])
        after = "".join(y.get("c", "") for y in flat[i + 1:i + 9])
        it["anchor"] = {"book": "96mid1ogzk", "vol": r["vol"], "u": x.get("u"), "page": page,
                        "space": "page_image_px@top-left", "bbox_xywh": boxes.get(key),
                        "page_image_sha256": img.get("sha256"), "page_image_size": [img.get("width"), img.get("height")],
                        "cell_key_at_labeling": key, "product_at_labeling": "r7"}
        it["input"]["context_book_text"] = f"{before}□{after}"
        it["input"]["book_text_char"] = x.get("c")
        c = ctx.get((r["vol"], key))
        if c:                                         # 当时的 8 字窗口与现文核对：前后各至少 6 字相同才认是同一格
            b0, a0 = c.split("【", 1)[0], c.split("】", 1)[1]
            sb = sum(p in (q, "□") for p, q in zip(b0[::-1], before[::-1]))   # 当时没定的字记成 □，算对上
            sa = sum(p in (q, "□") for p, q in zip(a0, after))
            if min(sb, sa) < 6:
                it["status"] = "stale"
                it["note"] = f"现文上下文对不上（前 {sb}/8、后 {sa}/8），待重键"
    items.append(it)
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=a.book_text, capture_output=True, text=True).stdout.strip()
st = {}
for it in items:
    st[it["status"]] = st.get(it["status"], 0) + 1
differ = [it["id"] for it in items if it["expected"].get("char") and it["input"].get("book_text_char")
          and it["expected"]["char"] != it["input"]["book_text_char"]]
meta = {"name": "context-correction/wholepassage-a24-1108", "version": "1.0.0", "schema_version": 1, "created": "2026-11-30",
        "description": "殿本日曰、己已巳 整段文意判字试点（A31，11-08）里风险最高的格，A24 看放大裁图＋整段文意定的字；按 u＋页图 bbox＋页图 sha 挂锚",
        "total_samples": len(items), "sample_unit": "字格", "status_counts": st, "label_origin": "ai",
        "labeler": "A24（CV4 前身）", "date": "2026-11-08", "volumes": len({it['anchor']['vol'] for it in items}),
        "pages": len({(it['anchor']['vol'], it['anchor'].get('page')) for it in items}),
        "book_text_commit": head, "gold_differs_from_book_text": differ,
        "build_command": "python scripts/build_gm2_wholepassage_a24.py --book-text <book-text 检出> --out context-correction/wholepassage-a24-1108/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: meta[k] for k in ("total_samples", "status_counts", "volumes", "pages", "gold_differs_from_book_text")}, ensure_ascii=False))
