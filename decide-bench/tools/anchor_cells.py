"""给事故格取「原图框＋页图 sha」锚（CV4，2026-12-17，复盘 P0-1 修复准入门用）。

格号会随重切分漂，回归格要用锚锁：页号、框（`raw_page_px@top-right`，取 row_segment 的 `quad_page` 外接框，同 `gold_from_pack.py`）、
页图 sha256（册包 `_raw_index.json` 里该页原图）。取出的行按 `gate-cases/*.jsonl` 的格式写，`written`／`human`／`expect` 等由调用方给。

用法：
  python decide-bench/tools/anchor_cells.py <册包根> <册> <页:列:格 …> --cut-pack <包名> --book <书 id> \\
      --category <类别> --written <错字> [--human <对字>] [--channel 通道] [--label-origin ...] --note "…" >> rows.jsonl
`<册包根>` 是 `guji products pack fetch <册> -w <工作区> --root <dir>` 取回的目录（里面有 `<册>/row_segment/`）；格号写 `页:列:格`（如 `104:3:15`，夹注带 a／b）。
"""
import argparse, json, sys
from pathlib import Path


def box(q):
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]


def anchor(root: Path, vol: str, page: int, cut_pack: str):
    raw = json.loads((root / vol / "_raw_index.json").read_text(encoding="utf-8"))
    ent = next((v for k, v in raw.items() if k.split(".")[0].lstrip("0") == str(page)), None)
    if ent is None:
        raise SystemExit(f"_raw_index.json 里没有第 {page} 页")
    cells = {}
    d = json.loads((root / vol / "row_segment" / f"p{page:04d}.json").read_text(encoding="utf-8"))["cells"]
    for col in d["columns"]:
        for cl in col.get("cells") or []:
            if cl.get("quad_page"):
                cells[f"{vol}:{page}:{col['col']}:{cl['slot']}{cl.get('sub') or ''}"] = box(cl["quad_page"])
    return ent, cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("vol"); ap.add_argument("cells", nargs="+")
    ap.add_argument("--cut-pack", required=True); ap.add_argument("--book", required=True)
    ap.add_argument("--category", required=True); ap.add_argument("--written", required=True)
    ap.add_argument("--human", default=None); ap.add_argument("--channel", default=None)
    ap.add_argument("--group", default=None); ap.add_argument("--expect", default="block_or_review")
    ap.add_argument("--label-origin", default="silver_prev_release"); ap.add_argument("--note", default="")
    a = ap.parse_args()
    for c in a.cells:
        page = int(c.split(":")[0]); key = f"{a.vol}:{c}"
        ent, cells = anchor(Path(a.root), a.vol, page, a.cut_pack)
        if key not in cells:
            print(f"# 没有框：{key}", file=sys.stderr); continue
        print(json.dumps({"book": a.book, "vol": a.vol, "cell": key, "u": None, "category": a.category, "group": a.group,
                          "channel": a.channel, "human": a.human, "written": a.written, "expect": a.expect,
                          "label_origin": a.label_origin,
                          "anchor": {"page": page, "bbox": cells[key], "space": "raw_page_px@top-right",
                                     "page_image_sha256": ent["sha256"], "page_image_bytes": ent["size"],
                                     "cut_pack": a.cut_pack, "key_at_freeze": key}, "note": a.note}, ensure_ascii=False))


if __name__ == "__main__":
    main()
