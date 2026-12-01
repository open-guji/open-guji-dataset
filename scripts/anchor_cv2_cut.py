"""给 CV2 切字各评测集补稳定锚（Sheldon 11-29 规矩：金标挂 u＋页图 bbox＋页图 sha256，格号只备查）。

对 cut-frame、shrink-ink、band-ink 每格、cut-bench 每页每格：
- page_image_sha256／page_image_size：冻结原图（bench 冻结的 data_full/<册>/<页>.png）的 sha256 与宽高；
- bbox_xywh：把本仓 raw_page_px@top-right 的 [x0,y0,x1,y1] 换成 page_image_px@top-left 的 [x,y,w,h]；
- u：book-text 现行 <册>.cord.json 同页、页图 sha 相同时，取与本格 IoU 最大的 book-text 格（IoU≥0.5）的 u，记 u_iou；
  页图 sha 不同（换过图）或该书没有 book-text（汉书）时 u 为 null，并写明原因。
用法：python scripts/anchor_cv2_cut.py --book-text <book-text 检出> --raw <书短名>=<原图根，下含 <册>/<页>.png> ... [--write]
      [--cut-bench-only 书短名,...]  只补这些书的 cut-bench（不碰 cut-frame／shrink-ink／band-ink 与别的书）。
本地没有冻结原图的页一律跳过、保留原有的锚，不会写成 null（2026-12-01 起）。cut-bench 的页图 sha 表由 testsets/gen.py 生成，本脚本不再写 bench.json。
"""
import argparse, hashlib, json, sys
from pathlib import Path
from PIL import Image

BOOKS = {"dianben": ("96mid1ogzk", "g/z/k", lambda v: f"{int(v):03d}"), "shiji": ("988g3f0wsu", "w/s/u", lambda v: str(int(v))),
         "qtw": ("995ejelvk0", "v/k/0", lambda v: f"{int(v):03d}"), "maijing": ("99k3i35yww", "y/w/w", lambda v: str(int(v))),
         "mbj": ("98y6h42f41", "f/4/1", lambda v: str(int(v))), "hanshu": ("988g89tszv", None, None)}
ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); ap.add_argument("--raw", action="append", default=[])
ap.add_argument("--write", action="store_true"); ap.add_argument("--cut-bench-only", default="")
a = ap.parse_args(); ONLY = set(filter(None, a.cut_bench_only.split(",")))
D = Path(__file__).resolve().parent.parent / "char-segmentation"
RAW = dict(x.split("=", 1) for x in a.raw)
_img, _bt = {}, {}

def img(book, vol, page):
    k = (book, vol, page)
    if k not in _img:
        p = None
        for v in (vol, vol.zfill(2), str(int(vol)) if vol.isdigit() else vol):
            q = Path(RAW.get(book, "/nonexistent")) / v / f"{page}.png"
            if q.exists(): p = q; break
        if p is None: _img[k] = None
        else:
            with Image.open(p) as im: w, h = im.size
            _img[k] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "w": w, "h": h}
    return _img[k]

def bt(book, vol):
    k = (book, vol)
    if k not in _bt:
        bid, sh, vf = BOOKS[book]; _bt[k] = None
        if sh:
            base = Path(a.book_text) / f"Book/{sh}/{bid}/default/{vf(vol)}"
            cp, hp = Path(str(base) + ".cord.json"), Path(str(base) + ".char.json")
            if cp.exists() and hp.exists():
                co, ch = json.loads(cp.read_text()), json.loads(hp.read_text())
                u = {x["a"]: x.get("u") for p in ch["pages"] for c in p["columns"] for x in c["cells"]}
                _bt[k] = {p["page"]: (p["image"], [(x["a"], x["box"], u.get(x["a"])) for x in p.get("cells", [])]) for p in co["pages"]}
    return _bt[k]

def iou(b1, b2):
    x0, y0 = max(b1[0], b2[0]), max(b1[1], b2[1]); x1, y1 = min(b1[0] + b1[2], b2[0] + b2[2]), min(b1[1] + b1[3], b2[1] + b2[3])
    i = max(0, x1 - x0) * max(0, y1 - y0); return i / max(1e-9, b1[2] * b1[3] + b2[2] * b2[3] - i)

stat = {}
def anchor(book, vol, page, box):
    """box＝raw_page_px@top-right [x0,y0,x1,y1]"""
    im = img(book, vol, page); out = {"book_id": BOOKS[book][0], "vol": vol, "page": page, "space": "page_image_px@top-left"}
    if im is None:
        out.update(page_image_sha256=None, bbox_xywh=None, u=None, u_note="本地没有冻结原图，未补"); stat["no_image"] = stat.get("no_image", 0) + 1; return out
    W = im["w"]; xywh = [round(W - box[2], 1), round(box[1], 1), round(box[2] - box[0], 1), round(box[3] - box[1], 1)]
    out.update(page_image_sha256=im["sha256"], page_image_size=[im["w"], im["h"]], bbox_xywh=xywh)
    t = bt(book, vol)
    if t is None: out.update(u=None, u_note="该书无 book-text 字格表"); stat["no_bt"] = stat.get("no_bt", 0) + 1; return out
    if page not in t: out.update(u=None, u_note="book-text 无此页"); stat["no_page"] = stat.get("no_page", 0) + 1; return out
    bimg, cells = t[page]
    if bimg.get("sha256") != im["sha256"]:
        out.update(u=None, u_note="book-text 页图与冻结原图 sha 不同"); stat["sha_diff"] = stat.get("sha_diff", 0) + 1; return out
    best = max(((iou(xywh, c[1]), c) for c in cells), default=(0, None), key=lambda z: z[0])
    if best[0] >= 0.5 and best[1][2] is not None:
        out.update(u=best[1][2], u_iou=round(best[0], 3), u_match="iou", book_text_cell=best[1][0]); stat["u"] = stat.get("u", 0) + 1
        return out
    # 本格是整格（格四边形）而 book-text 是紧框时 IoU 低：book-text 格中心落在本格内、且其面积 ≥70% 在本格内，唯一一个才认
    inside = []
    for c in cells:
        cx, cy = c[1][0] + c[1][2] / 2, c[1][1] + c[1][3] / 2
        if xywh[0] <= cx <= xywh[0] + xywh[2] and xywh[1] <= cy <= xywh[1] + xywh[3]:
            cov = iou_cover(c[1], xywh)
            if cov >= 0.7: inside.append((cov, c))
    if len(inside) == 1 and inside[0][1][2] is not None:
        cov, c = inside[0]
        out.update(u=c[2], u_iou=round(iou(xywh, c[1]), 3), u_cover=round(cov, 3), u_match="contain", book_text_cell=c[0]); stat["u_contain"] = stat.get("u_contain", 0) + 1
    else:
        why = "book-text 无对应格（多为空格／空白位）" if not inside else f"本格内有 {len(inside)} 个 book-text 格"
        out.update(u=None, u_note=why); stat["no_u"] = stat.get("no_u", 0) + 1
    return out

def iou_cover(b, box):
    """b 落在 box 内的面积占 b 的比例"""
    x0, y0 = max(b[0], box[0]), max(b[1], box[1]); x1, y1 = min(b[0] + b[2], box[0] + box[2]), min(b[1] + b[3], box[1] + box[3])
    return max(0, x1 - x0) * max(0, y1 - y0) / max(1e-9, b[2] * b[3])

def quadbox(q):
    xs = [p[0] for p in q]; ys = [p[1] for p in q]; return [min(xs), min(ys), max(xs), max(ys)]

def rw(p, rows):
    if a.write:
        with open(p, "w") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")

# cut-frame、shrink-ink：一行一格
for name in (() if ONLY else ("cut-frame", "shrink-ink")):
    stat.clear(); rows = [json.loads(l) for l in open(D / name / "items.jsonl")]
    for r in rows:
        box = r.get("tight") or r.get("algo_tight") or (quadbox(r["quad"]) if r.get("quad") else None)
        if img(r["book"], r["vol"], r["page"]) is None and r.get("anchor"): stat["kept"] = stat.get("kept", 0) + 1; continue
        r["anchor"] = anchor(r["book"], r["vol"], r["page"], box)
    rw(D / name / "items.jsonl", rows); print(name, len(rows), dict(stat))
# band-ink：一行一列，cells 各补
stat.clear(); rows = [] if ONLY else [json.loads(l) for l in open(D / "band-ink/items.jsonl")]
for r in rows:
    if img(r["book"], r["vol"], r["page"]) is None: stat["kept"] = stat.get("kept", 0) + 1; continue
    for c in r["cells"]:
        an = anchor(r["book"], r["vol"], r["page"], c["ink"])
        c["u"] = an.get("u"); c["u_match"] = an.get("u_match"); c["bbox_xywh"] = an.get("bbox_xywh")
    r["page_image_sha256"] = an.get("page_image_sha256"); r["page_image_size"] = an.get("page_image_size")
if not ONLY: rw(D / "band-ink/items.jsonl", rows); print("band-ink", len(rows), dict(stat))
# cut-bench：bench.json 加页图 sha 表；每格加 u（按格四边形）
for bdir in sorted((D / "cut-bench").iterdir()):
    if not (bdir / "bench.json").exists() or (ONLY and bdir.name not in ONLY): continue
    stat.clear(); book = bdir.name; bj = json.loads((bdir / "bench.json").read_text())
    for f in sorted(bdir.glob("*-[0-9]*.jsonl")):
        vol = f.name.split("-")[0]; page = int(f.stem.split("-")[1])
        if img(book, vol, page) is None: stat["kept_pages"] = stat.get("kept_pages", 0) + 1; continue
        rows = [json.loads(l) for l in open(f)]
        for r in rows:
            for c in r.get("cells", []):
                if not c.get("quad"): continue
                an = anchor(book, vol, page, quadbox(c["quad"]))
                c["u"] = an.get("u")
                if an.get("u_match"): c["u_match"] = an["u_match"]
        rw(f, rows)
    print("cut-bench", book, dict(stat))
