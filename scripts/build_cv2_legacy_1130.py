"""CV2（前身 A22）早期殿本切字人审页补存进 dataset，并按 book-text 现行字格表补 u（Sheldon 11-29 规矩）。

- frame-recall（新分片，v1）：11-05「带框提查全」看图单 150 块（DXAkUQwYU5iyM5awUsByZn），Sheldon 点 带框 69／干净 81；
- stain-ruler（新分片，v1）：11-12「污渍尺子」看图单 250 块抽样、217 块有标（5zaZ1FF4VHiJz9vTm2QT66）；
- frame-end-crop（已有，补 u）：11-04/05 列端带框／切笔看图单两批（#63）。
挂锚：当时格号 vol:页:列:格 对 book-text 现行 <册>.char.json 的 a，**且当时记下的字与 book-text 字相同**才挂 u（match=key+char）；
没有当时的字（stain-ruler）只按格号挂 u_candidate（match=key_only，未核字，评测前要人看）。页图 sha、bbox 取 book-text 现行 cord（现行图源 rev5）。
用法：python scripts/build_cv2_legacy_1130.py --book-text <检出> --src <原始材料目录> [--write]
"""
import argparse, json, glob, shutil, collections
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); ap.add_argument("--src", required=True); ap.add_argument("--write", action="store_true")
a = ap.parse_args(); S = Path(a.src); D = Path(__file__).resolve().parent.parent / "char-segmentation"
BT = Path(a.book_text) / "Book/g/z/k/96mid1ogzk/default"; _c = {}

def vol(v):
    if v not in _c:
        n = int(v.replace("vol", "")); ch = json.loads((BT / f"{n:03d}.char.json").read_text()); co = json.loads((BT / f"{n:03d}.cord.json").read_text())
        cells = {x["a"]: x for p in ch["pages"] for c in p["columns"] for x in c["cells"]}
        box = {x["a"]: x["box"] for p in co["pages"] for x in p.get("cells", [])}
        img = {p["page"]: p["image"] for p in co["pages"]}
        _c[v] = (cells, box, img)
    return _c[v]

def anchor(key, char=None):
    v, pg, col, slot = key.split(":")[:4]; cells, box, img = vol(v); k = f"{pg}:{col}:{slot}"; x = cells.get(k)
    out = {"book_id": "96mid1ogzk", "vol": v, "cell_key_at_labeling": key, "page": int(pg)}
    if x is None: out.update(u=None, match="none", note="book-text 现行无此格号"); return out
    im = img.get(int(pg), {})
    base = {"page_image_sha256": im.get("sha256"), "page_image_size": [im.get("width"), im.get("height")], "space": "page_image_px@top-left",
            "bbox_xywh": box.get(k), "book_text_char": x.get("c")}
    if char is None:
        out.update(u=None, u_candidate=x.get("u"), match="key_only", note="当时没记字，只按格号对上，未核字", **base)
    elif char == x.get("c"):
        out.update(u=x.get("u"), match="key+char", **base)
    else:
        out.update(u=None, u_candidate=x.get("u"), match="char_diff", note=f"当时字「{char}」与 book-text「{x.get('c')}」不同，格号已漂", **base)
    return out

def wj(p, rows):
    if a.write:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")

# ---- frame-recall
src = {json.loads(l)["id"]: json.loads(l) for l in open(S / "fr/items.jsonl")}
lab = {}
for f in glob.glob(str(S / "fr_raw/i_*.json")):
    d = json.load(open(f)); lab[d["cell"]] = d
rows, st = [], collections.Counter()
for cid, it in src.items():
    l = lab.get(cid); cr = it["crops"][0]
    an = anchor(cid, it.get("char")); st[an["match"]] += 1
    rows.append({"id": cid, "book": "dianben", "char": it.get("char"), "label": l["label"] if l else None, "label_how": l["how"] if l else None,
                 "labeled_at_ms": l["t"] if l else None, "labeler": "Sheldon", "input": it.get("input"),
                 "crop": {"file": f"crops/{Path(cr['img']).name}", "sha16": cr["sha"]}, "anchor": an})
wj(D / "frame-recall/v1/items.jsonl", rows)
if a.write:
    shutil.copytree(S / "fr/crops", D / "frame-recall/v1/crops", dirs_exist_ok=True); shutil.copy(S / "fr/sampling.json", D / "frame-recall/v1/sampling.json")
    (D / "frame-recall/v1/source").mkdir(exist_ok=True)
    with open(D / "frame-recall/v1/source/review_glyph.jsonl", "w") as f:
        for k in sorted(lab): f.write(json.dumps(lab[k], ensure_ascii=False) + "\n")
print("frame-recall", len(rows), collections.Counter(r["label"] for r in rows), dict(st))
# ---- stain-ruler
man = json.loads((S / "manifest.json").read_text())
lab = {}
for f in glob.glob(str(S / "stain_raw/i_*.json")):
    d = json.load(open(f)); lab[d["cell"]] = d
rows, st = [], collections.Counter()
for it in man["items"]:
    l = lab.get(it["id"]); an = anchor(it["id"]); st[an["match"]] += 1
    rows.append({"id": it["id"], "book": "dianben", "label": l["label"] if l else None, "label_how": l["how"] if l else None,
                 "labeled_at_ms": l["t"] if l else None, "labeler": "Sheldon" if l else None, "stratum": it["stratum"], "weight": it["weight"],
                 "score": it["score"], "why": it["why"], "crop": {"sha16": it["sha"], "file": None}, "anchor": an})
wj(D / "stain-ruler/v1/items.jsonl", rows)
if a.write:
    (D / "stain-ruler/v1/source").mkdir(parents=True, exist_ok=True)
    with open(D / "stain-ruler/v1/source/review_glyph.jsonl", "w") as f:
        for k in sorted(lab): f.write(json.dumps(lab[k], ensure_ascii=False) + "\n")
    (D / "stain-ruler/v1/source/manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1)); shutil.copy(S / "score.py", D / "stain-ruler/v1/source/score.py")
print("stain-ruler", len(rows), collections.Counter(r["label"] for r in rows), dict(st))
# ---- frame-end-crop 补 u
p = D / "frame-end-crop/items.jsonl"; rows = [json.loads(l) for l in open(p)]; st = collections.Counter()
for r in rows:
    an0 = r["anchor"]; key = f"{an0['book']}:{an0['page']}:{an0['col']}:{an0['slot']}" + (an0.get("sub") or "")
    an = anchor(key, (r.get("expected") or {}).get("char")); st[an["match"]] += 1
    r["anchor_u"] = an
wj(p, rows); print("frame-end-crop", len(rows), dict(st))
