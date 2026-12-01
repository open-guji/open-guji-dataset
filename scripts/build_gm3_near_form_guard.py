"""GM3：near-form-guard 放行基准金标补锚（2026-12-01）。
gold.tsv（人裁，原样不动，cv bench near-form-admit 读它）按 book-text 现行 char/cord 换成 u＋页图框＋页图 sha256，写 near-form-guard/v1/items.jsonl。
核对：现行 char.json 该格字＝人裁字才记 active；对不上记 stale（格号漂了或文本已改），不挂 u。
用法：python scripts/build_gm3_near_form_guard.py --book-text <book-text 检出> """
import argparse, csv, json, collections
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); a = ap.parse_args()
BT = Path(a.book_text); ROOT = Path(__file__).resolve().parent.parent / "near-form-guard"
R = {"siku-zongmu": ("96mid1ogzk", "Book/g/z/k/96mid1ogzk/default", 3, lambda v: int(v[3:])),
     "988g3f0wsu": ("988g3f0wsu", "Book/w/s/u/988g3f0wsu/default", 2, int),
     "995ejelvk0": ("995ejelvk0", "Book/v/k/0/995ejelvk0/default", 3, int)}
items, st = [], collections.Counter()
for d, (bid, path, w, fn) in R.items():
    cache = {}
    for r in csv.DictReader(open(ROOT / d / "gold.tsv", encoding="utf-8"), delimiter="\t"):
        n = fn(r["册"])
        if n not in cache:
            ch = json.load(open(BT / path / f"{n:0{w}d}.char.json", encoding="utf-8"))
            co = json.load(open(BT / path / f"{n:0{w}d}.cord.json", encoding="utf-8"))
            cells = {c["a"]: c for p in ch["pages"] for col in p["columns"] for c in col["cells"]}
            pg = {p["page"]: p for p in co["pages"]}
            box = {(p["page"], x["a"]): x["box"] for p in co["pages"] for x in p.get("cells", [])}
            cache[n] = (cells, pg, box, ch.get("version"))
        cells, pg, box, ver = cache[n]
        key = r["格"]; c = cells.get(key); gold = r["真字(人裁)"]
        anchor = {"book": bid, "vol": n, "cell_key_at_labeling": key}
        if c is None: status = "stale"; why = "现行 char.json 无此格号"
        elif c["c"] != gold: status = "stale"; why = f"现行格字「{c['c']}」≠人裁字「{gold}」，格号漂了或文本已改"
        else:
            status = "active"; why = ""
            page = int(key.split(":")[0]); p = pg.get(page)
            anchor.update(u=c["u"], page=page)
            if p:
                anchor.update(page_image_sha256=p["image"]["sha256"], page_image_size=[p["image"]["width"], p["image"]["height"]])
            b = box.get((page, key)) or box.get(key)
            if b: anchor["bbox_xywh"] = b
            anchor["char_json_version"] = ver
        st[(d, status)] += 1
        items.append({"id": f"nfg:{bid}:{n}:{key}", "anchor": anchor,
            "input": {"cls": r["类"], "ref_char": r["参校字"], "lib_top": r["库首位"], "lib_top3": r["库候选前3"]},
            "expected": {"char": gold}, "label_origin": "human", "status": status,
            "history": [{"ts": "2026-12-01", "change": "补锚 u／框／页图 sha" if status == "active" else "未能补锚，标 stale", "why": why or "GM3 金标补存"}]})
out = ROOT / "v1"; out.mkdir(exist_ok=True)
with open(out / "items.jsonl", "w", encoding="utf-8") as f:
    for it in items: f.write(json.dumps(it, ensure_ascii=False) + "\n")
meta = {"name": "near-form-guard", "version": "1.0.0", "date": "2026-12-01", "items": len(items),
        "by_book_status": {f"{k[0]}:{k[1]}": v for k, v in st.items()}}
json.dump(meta, open(out / "metadata.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(meta)
