"""ZM：殿本 11-20 字组文意试验的金标（前 20 册人裁 889 格＋快速确认页 28 格，共 917 格）→ human-review/zm-wenyi-gold-1120/v1。

源 source/items-20261120.json 用的是当时的格号（册:页:列:格，会漂）。这里先查账把旧格号换成 u（u_table.tsv，由
`guji uid show <册> --cell <旧格号> --json` 逐格得出），再按 book-text 现行 char.json／cord.json 挂 u＋页图 bbox＋页图 sha256。
用法：python scripts/build_zm_wenyi_gold_1120.py --book-text <book-text 检出> --out human-review/zm-wenyi-gold-1120/v1
u_table.tsv 重建：对 items-20261120.json 里每个 key 跑 guji uid show（见 README）。
"""
import argparse, csv, json, subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--book-text", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
BT = Path(a.book_text) / "Book/g/z/k/96mid1ogzk/default"
src = json.loads((out / "source/items-20261120.json").read_text(encoding="utf-8"))
utab = {}
for r in csv.DictReader((out / "u_table.tsv").open(encoding="utf-8"), delimiter="\t"):
    utab[r["旧格号"]] = int(r["u"]) if r["u"] else None
cache = {}
EXTRA = {"宫官": "宮"}


def vol(v):
    if v not in cache:
        n = int(v[3:])
        ch = json.loads((BT / f"{n:03d}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{n:03d}.cord.json").read_text(encoding="utf-8"))
        flat = [(p["page"], x) for p in ch["pages"] for c in p["columns"] for x in c["cells"]]
        byu = {x["u"]: (pg, x) for pg, x in flat if x.get("u") is not None}
        boxes, imgs = {}, {}
        for p in co["pages"]:
            imgs[p["page"]] = p["image"]
            for x in p.get("cells", []):
                boxes[x["a"]] = x["box"]
        seq = "".join((x.get("c") or "□")[:1] for _, x in flat)
        cache[v] = (byu, boxes, imgs, flat, seq)
    return cache[v]


items, st = [], {}
for s in src:
    if s["kind"] not in ("gold", "qp"):
        continue
    v = s["key"].split(":")[0]
    u = utab.get(s["key"])
    byu, boxes, imgs, flat, seq = vol(v)
    s["grp"] = s["grp"] + EXTRA.get(s["grp"], "")      # 宮 是 宫 的繁写，同组
    it = {"id": f"siku:{v}:u{u}" if u else f"siku:{s['key']}", "label_origin": "human",
          "labeler": "前 20 册人裁（含 Sheldon 快速确认页）" if s["kind"] == "gold" else "Sheldon 快速确认页",
          "stratum": s["kind"], "group": s["grp"], "status": "active",
          "input": {"context_left": s["L"], "context_right": s["R"]},
          "expected": {"char": s["human"]}}
    bad = u is None or u not in byu or byu[u][1].get("c") not in s["grp"]
    rebind = None
    if bad:      # 职名页等改过号：按前后各 6–10 字的上下文在现文里找唯一一格，且该格的字在本组内才认
        for n in (10, 8, 6):
            hit = [i for i in range(len(seq)) if seq[max(0, i - n):i] == s["L"][-n:] and seq[i + 1:i + 1 + n] == s["R"][:n]]
            if len(hit) == 1 and flat[hit[0]][1].get("c") in s["grp"]:
                rebind = flat[hit[0]][1]["u"]
                break
            if hit:
                break
    if rebind is not None:
        u = rebind
        it["id"] = f"siku:{v}:u{u}"
    if rebind is None and bad:
        it["status"] = "stale"
        it["anchor"] = {"book": "96mid1ogzk", "vol": v, "cell_key_at_labeling": s["key"]}
        it["note"] = ("账上没有这格的 u，上下文也没找到唯一一格" if u is None else
                      f"现文该 u 是「{byu[u][1].get('c')}」，不在字组「{s['grp']}」内，上下文也没找到唯一一格；金标疑记在错格上") if u in byu or u is None else "u 在现行切分里找不到"
    else:
        pg, x = byu[u]
        key = x["a"]
        img = imgs.get(pg) or {}
        it["anchor"] = {"book": "96mid1ogzk", "vol": v, "u": u, "page": pg, "space": "page_image_px@top-left",
                        "bbox_xywh": boxes.get(key), "page_image_sha256": img.get("sha256"),
                        "page_image_size": [img.get("width"), img.get("height")], "cell_key_at_labeling": s["key"]}
        it["input"]["book_text_char"] = x.get("c")
        if rebind is not None:
            it["anchor"]["rebind"] = "context_match"
    st[it["status"]] = st.get(it["status"], 0) + 1
    items.append(it)
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=a.book_text, capture_output=True, text=True).stdout.strip()
grp = {}
for it in items:
    grp[it["group"]] = grp.get(it["group"], 0) + 1
differ = sum(1 for it in items if it["input"].get("book_text_char") and it["input"]["book_text_char"] != it["expected"]["char"])
meta = {"name": "human-review/zm-wenyi-gold-1120", "version": "1.1.0", "schema_version": 1, "created": "2026-11-30",
        "description": "殿本 12 个形近字组（日曰 己已巳 千干于 木本 予子于 聞間問閒 入人 二一 戌戊戍 而面 末未 宫官）前 20 册人裁金标，用来回测 AI 文意判字；按 u＋页图 bbox＋页图 sha 挂锚",
        "total_samples": len(items), "sample_unit": "字格", "status_counts": st, "group_counts": grp,
        "label_origin": "human", "date": "2026-11-20", "book_text_commit": head,
        "book_text_char_differs_from_gold": differ,
        "build_command": "python scripts/build_zm_wenyi_gold_1120.py --book-text <book-text 检出> --out human-review/zm-wenyi-gold-1120/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: meta[k] for k in ("total_samples", "status_counts", "book_text_char_differs_from_gold")}, ensure_ascii=False))
