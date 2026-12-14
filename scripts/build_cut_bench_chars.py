"""给 cut-bench 旁挂字金标 `char-segmentation/cut-bench/<书>/chars.jsonl`（CV3 Q9「实页端到端识字」，2026-11-30）。

一格一行（`split`＝留出用途 test／tune／blind，取自 testsets/<书>/pages.yaml；`tier`＝页的来路 random／hard／regress），只出 bench.json `splits` 里的页、计分列（label_origin human／checked 且 status active）的非空白格。
主键＝page_image_sha256＋bbox_xywh（page_image_px@top-left，取金标 quad 的外接框；CV2 要求，不用 slot 当主键），有 u 带上。
第一行是文件头 `{"_meta": …}`：cut-bench 版本、book-text 提交、产物包标签、各来源档格数。

字（`char`）取 book-text 现行 `<册>.char.json` 里这个 u 的字。来源档（`src`）：
- `human`：产物包 `char_decide`（旧包 `seed_admit`）里这格 provenance＝human（人裁放行）；
- `agree`：不是人裁，且 book-text 字＝产物包放行字＝参校字（`align_ref.chars[].align_char`，没有时取 `coord[].ref_char`）；
- `text` ：其余有字的格（放行字与参校字不同、没有参校字、或 book-text 的字在出包后被改过）；
- `unknown`：没有 u 或 book-text 里没有这个 u（如汉书还没有文本），`char` 为 null。
主指标只在 human＋agree 上算；agree 档有循环论证风险（放行本来就参考了 3a），错误率用抽检页量，写进文件头 `agree_audit`。

用法：python scripts/build_cut_bench_chars.py --book shiji --pack <产物包根，下含 <册>/char_decide…> \
        --book-text <book-text 检出> --raw <原图根，下含 <册>/<页>.png> [--write]
"""
import argparse, hashlib, json, subprocess, sys
from collections import Counter
from pathlib import Path
from PIL import Image

BOOKS = {"dianben": ("96mid1ogzk", "g/z/k", lambda v: f"{int(v):03d}"), "shiji": ("988g3f0wsu", "w/s/u", lambda v: str(int(v))),
         "qtw": ("995ejelvk0", "v/k/0", lambda v: f"{int(v):03d}"), "maijing": ("99k3i35yww", "y/w/w", lambda v: str(int(v))),
         "mbj": ("98y6h42f41", "f/4/1", lambda v: str(int(v))), "hanshu": ("988g89tszv", None, None),
         "houhanshu": ("988g25ri0x", "i/0/x", lambda v: f"{int(v):02d}"), "sanguozhi": ("988g44mdch", "d/c/h", lambda v: f"{int(v):02d}")}


def chapter_file(root: Path, sh: str, bid: str, vf, vol: str) -> Path:
    """book-text 章文件：先按 BOOKS 的位数，没有再试册名原样、不补零、两位、三位（殿本 11-29 起章号由 001 改成 01）。"""
    d = root / f"Book/{sh}/{bid}/default"
    for name in dict.fromkeys((vf(vol), vol, str(int(vol)), f"{int(vol):02d}", f"{int(vol):03d}")):
        if (d / f"{name}.char.json").is_file():
            return d / f"{name}.char.json"
    return d / f"{vf(vol)}.char.json"
ROOT = Path(__file__).resolve().parent.parent
CB = ROOT / "char-segmentation" / "cut-bench"


def box_of(q):
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    return [min(xs), min(ys), max(xs), max(ys)]


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    i = max(0, x1 - x0) * max(0, y1 - y0)
    return i / max(1e-9, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)


def load(f, key):
    if not f.is_file():
        return {}
    d = json.loads(f.read_text(encoding="utf-8"))
    return d.get(key, d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True, choices=sorted(BOOKS))
    ap.add_argument("--pack", required=True)
    ap.add_argument("--pack-label", default="")
    ap.add_argument("--book-text", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--skip-vols", default="", help="这些册先不出（逗号分隔；产物包或原图还取不到的册），文件头 skipped_vols 记下")
    a = ap.parse_args()
    bid, sh, vf = BOOKS[a.book]
    gd = CB / a.book
    bench = json.loads((gd / "bench.json").read_text(encoding="utf-8"))
    ver = json.loads((CB / "metadata.json").read_text(encoding="utf-8"))["version"]
    pages = {}
    skip = {v for v in a.skip_vols.split(",") if v}
    # 留出用途（test／tune／blind）取自共用页表 testsets/<书>/pages.yaml；bench.json 的 splits 键是页的来路 tier（random／hard／regress）
    import yaml
    py = ROOT / "testsets" / a.book / "pages.yaml"
    use = {(str(p["vol"]), int(p["page"])): p.get("split") for p in (yaml.safe_load(py.read_text(encoding="utf-8")).get("pages") or [])} if py.is_file() else {}
    for split, by_vol in bench["splits"].items():
        for vol, ps in by_vol.items():
            if vol in skip:
                continue
            for p in ps:
                pages[(vol, int(p))] = split
    rows, stat = [], Counter()
    bt_cache, anchors, n_bound = {}, {}, 0
    for (vol, page), split in sorted(pages.items(), key=lambda x: (x[0][0], x[0][1])):
        if vol not in bt_cache:
            bt_cache[vol] = {}
            if sh:
                f = chapter_file(Path(a.book_text), sh, bid, vf, vol)
                if f.is_file():
                    for p in json.loads(f.read_text(encoding="utf-8"))["pages"]:
                        for c in p["columns"]:
                            for x in c["cells"]:
                                bt_cache[vol][x["u"]] = (x.get("c"), x["a"])
                                anchors.setdefault(vol, {})[str(x["a"])] = x["u"]
        bt = bt_cache[vol]
        img = Path(a.raw) / vol / f"{page}.png"
        sha = hashlib.sha256(img.read_bytes()).hexdigest()
        want = (bench["vols"][vol].get("page_image_sha256") or {}).get(str(page))
        if want and want != sha:
            sys.exit(f"{vol}:{page} 原图 sha 与 bench.json 不符（换过图源？）")
        with Image.open(img) as im:
            W = im.size[0]
        pv = Path(a.pack) / vol
        pj = f"p{page:04d}.json"
        # 放行产物：新包是 char_decide，cv 0.9.x 的旧包叫 seed_admit（字段相同）
        dec = [x for st in ("char_decide", "seed_admit") if (pv / st / pj).is_file()
               for col in load(pv / st / pj, st).get("columns", []) for x in col["chars"]][:10**9]
        if (pv / "char_decide" / pj).is_file() and (pv / "seed_admit" / pj).is_file():
            dec = [x for col in load(pv / "char_decide" / pj, "char_decide").get("columns", []) for x in col["chars"]]
        geo = {x["id"]: x["bbox_page"] for col in load(pv / "cell_shrink" / pj, "char_index").get("columns", []) for x in col["chars"]}
        ar = load(pv / "align_ref" / pj, "align_ref")
        # 参校字：先取序列对位字（align_char，对上才有），没有再取坐标对位字（coord.ref_char）
        ref = {x["id"]: x.get("ref_char") for x in ar.get("coord") or [] if x.get("ref_char")}
        ref.update({x["id"]: x["align_char"] for x in ar.get("chars") or [] if x.get("align_char")})
        for line in (gd / f"{vol}-{page:04d}.jsonl").read_text(encoding="utf-8").splitlines():
            g = json.loads(line)
            if g.get("label_origin") not in ("human", "checked") or g.get("status") != "active":
                continue
            for cell in g["cells"]:
                if cell.get("kind") in ("blank", None):
                    continue
                b = box_of(cell["quad"])
                tb = cell.get("tight") or b
                best = max(dec, key=lambda x: iou(tb, geo[x["id"]]) if x["id"] in geo else 0, default=None)
                bi = iou(tb, geo[best["id"]]) if best and best["id"] in geo else 0
                pk = best if bi >= 0.5 else None
                u = cell.get("u")
                if u is None and pk:
                    # 金标格没挂 u（后汉书、三国志整列人核时没绑号）：经匹配上的产物格位（<册>:页:列:位[:sub]）查 book-text 锚点补绑
                    u = anchors.get(vol, {}).get(pk["id"].split(":", 1)[1])
                    n_bound += u is not None
                ch = bt.get(u, (None, None))[0] if u is not None else None
                pch = pk.get("char") if pk and pk.get("admit") else None
                rch = ref.get(pk["id"]) if pk else None
                if ch is None:
                    src = "unknown"
                elif pk and pk.get("provenance") == "human" and pch == ch:
                    src = "human"
                elif pch == ch and rch == ch:
                    src = "agree"
                else:
                    src = "text"
                stat[src] += 1
                rows.append({"vol": vol, "page": page, "split": use.get((vol, page), "test"), "tier": split, "page_image_sha256": sha,
                             "bbox_xywh": [round(W - b[2], 1), round(b[1], 1), round(b[2] - b[0], 1), round(b[3] - b[1], 1)],
                             "u": u, "char": ch, "src": src, "kind": cell.get("kind"), "col": g["col"],
                             "slot": cell.get("slot"), "sub": cell.get("sub"), "origin": g["label_origin"],
                             "pack_char": pch, "ref_char": rch, "pack_channel": pk.get("channel") if pk else None})
    # 人裁覆盖：chars_overrides.jsonl 每行 {vol,u,char?,src,note,by,date}，按（册,u）改字与来源档；src=hold 表示暂不计分
    ovp, n_ov = gd / "chars_overrides.jsonl", 0
    if ovp.exists():
        ov = {(str(o["vol"]), o["u"]): o for o in map(json.loads, ovp.read_text(encoding="utf-8").splitlines()) if o}
        for r in rows:
            o = ov.get((str(r["vol"]), r["u"]))
            if o:
                stat[r["src"]] -= 1
                if o.get("char"):
                    r["char"] = o["char"]
                r["src"] = o["src"]; r["override"] = o.get("note", "")
                stat[r["src"]] += 1; n_ov += 1
    audit = json.loads((gd / "chars_audit.json").read_text(encoding="utf-8")) if (gd / "chars_audit.json").exists() else None
    try:
        bt_rev = subprocess.run(["git", "-C", a.book_text, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        bt_rev = ""
    meta = {"_meta": {"cut_bench_version": ver, "book_id": bid, "book_text_commit": bt_rev, "pack": a.pack_label,
                      "space": "page_image_px@top-left", "n": len(rows), "by_src": dict(stat),
                      "pages_ref": bench.get("pages_ref"), "pages_sha": bench.get("pages_sha"), "skipped_vols": sorted(skip),
                      "note": "主键 page_image_sha256＋bbox_xywh；col／slot／sub 只备查（核线位后会变）。主指标只算 src∈{human,agree}，严格按码位（Sheldon 2026-11-30 定，不折叠异体）；src=hold 是待定的异体组，暂不计分。",
                      "agree_audit": audit, "overrides": n_ov, "u_bound_via_pack": n_bound}}
    print(a.book, len(rows), dict(stat), "by tier", dict(Counter((r["tier"], r["src"]) for r in rows)), "by split", dict(Counter(r["split"] for r in rows)))
    if a.write:
        with open(gd / "chars.jsonl", "w", encoding="utf-8") as fh:
            fh.write(json.dumps(meta, ensure_ascii=False) + "\n")
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
