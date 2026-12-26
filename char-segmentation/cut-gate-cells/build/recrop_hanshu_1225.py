"""汉书 01:61、26:10、26:11 换图后把冻结切分和标签平移到新页图（2026-12-25，CV2）。

页表 r004（GUJI-806，拆页中缝对准版心）改了这三页的裁切范围，源件没变：新旧页图在重叠区逐像素相同，只差横向平移。
bench `cut-gate-cell` 按页图 sha 认页，换图后这三页（89 格，其中坏格 42）记成缺样本。
标的是「这个框切得对不对」，框里的墨没变，标签不用重看，只平移坐标：
  pages 的 bbox_page 是右上原点，加新旧右边缘之差；labels 的 box 是左上原点，加新旧左边缘之差。y 不变。
只平移 sha 还是旧值的页，可重复跑。用法：python recrop_hanshu_1225.py <页图目录，放 <sha>.png，要新旧两张，逐像素核过才写>
"""
import hashlib
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1] / "hanshu"
# (册, 页): (旧 sha, 旧裁切 x, 旧宽, 新 sha, 新裁切 x, 新宽)；裁切取自页表 r003／r004 的 ops.crop，两版的 y、高相同
MOVES = {
    ("01", 61): ("c5ac5807a776cd262b74f0aa9ab2c84642cc2e008bb163a930c9b604cbe7219e", 264, 1884,
                 "8389a82ef4ff2929fd60d8fdfc1aeab4bcb5a16123cb84d95bb53724a3924fec", 264, 1763),
    ("26", 10): ("8919e482a8518812facd00493f520c80a5d3fbf391909bd2d0488598efeff02d", 1894, 1942,
                 "c3cd2426839bc627a5ae61ef1bc9e706cb4f7583ce60260c4afc1bcf70707348", 2056, 1780),
    ("26", 11): ("37afc0af1f5d92e48c46952b1f060af47d40ec3704e8f468079ce865fb78cb68", 0, 1894,
                 "7665538a353a8feb2e2fb4eda8d7d34f28b6adabb96e2151ec387a1145ec8409", 0, 2056),
}


def load(img_dir: Path, sha: str):
    f = img_dir / f"{sha}.png"
    if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
        raise SystemExit(f"{f} 内容与文件名的 sha 不符")
    return cv2.imread(str(f), cv2.IMREAD_GRAYSCALE)


def rows_of(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def dump(rows: list[dict], path: Path, compact: bool) -> None:
    sep = (",", ":") if compact else None
    path.write_text("".join(json.dumps(r, ensure_ascii=False, separators=sep) + "\n" for r in rows), encoding="utf-8")


def main(img_dir: Path) -> None:
    moved = {}
    for vol in sorted({v for v, _ in MOVES}):
        path = ROOT / "pages" / f"{vol}.jsonl"
        rows = rows_of(path)
        for r in rows:
            m = MOVES.get((vol, r["page"]))
            if not m or r["page_sha256"] != m[0]:
                continue
            old_sha, ox, ow, new_sha, nx, nw = m
            old, new = load(img_dir, old_sha), load(img_dir, new_sha)
            lo, hi = max(ox, nx), min(ox + ow, nx + nw)
            if (old.shape != (new.shape[0], ow) or new.shape[1] != nw
                    or (old[:, lo - ox:hi - ox] != new[:, lo - nx:hi - nx]).any()):
                raise SystemExit(f"{vol}:{r['page']} 新旧页图不是纯平移，不能只挪坐标")
            dr, dl = (nx + nw) - (ox + ow), ox - nx
            for c in r["columns"]:
                for x in c["cells"]:
                    a, y0, b, y1 = x["bbox_page"]
                    if a + dr < 0 or b + dr > nw:
                        raise SystemExit(f"{vol}:{r['page']} 第 {c['col']} 列平移后出了新页图")
                    x["bbox_page"] = [round(a + dr, 2), y0, round(b + dr, 2), y1]
            r["page_sha256"], r["img_wh"] = new_sha, [nw, new.shape[0]]
            r["recrop"] = {"from_sha256": old_sha, "dx_top_right": dr, "dx_top_left": dl, "why": "页表 r004 换图（GUJI-806）"}
            moved[(vol, r["page"])] = dl
        dump(rows, path, True)
    path = ROOT / "labels.jsonl"
    rows, n = rows_of(path), 0
    for l in rows:
        dl = moved.get((l["vol"], l["page"]))
        if dl is not None:
            l["box"] = [l["box"][0] + dl, l["box"][1], l["box"][2] + dl, l["box"][3]]
            n += 1
    dump(rows, path, False)
    print("平移页", sorted(moved), "标签", n)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
