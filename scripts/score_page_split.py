"""page-split 金标评分：拿一版页表（拆页结果）对金标，查中缝在不在版心上、下框有没有裁进来。
用法：
  python scripts/score_page_split.py --remote            # 取 blob.open-guji.com 上各册最新页表
  python scripts/score_page_split.py --tables <目录>      # 本地页表 <书id>_<册>.json
退出码：有不过的条目 → 1。
判据：gutter_off／control：右半 crop 左边与左半 crop 右边都落在版心两线之间（各留 8px）；
frame_bottom_missing：crop 下边 ≥ 金标下框线。坐标：DjVu 整页原尺寸像素、左上原点。"""
import argparse, json, sys, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent / "page-split" / "items.jsonl"
BLOB = "https://blob.open-guji.com/pack/source/pages"
def latest(book, vol):
    last = None
    for r in range(1, 50):
        try:
            req = urllib.request.Request(f"{BLOB}/{book}/{vol}/r{r:03d}.json", headers={"User-Agent": "guji-dataset/score_page_split"})
            last = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            break
    return last
def crop_of(table, seq):
    p = next((p for p in table["pages"] if p["seq"] == seq), None)
    if p is None: return None
    c = next((o["crop"] for o in p.get("ops", []) if "crop" in o), None)
    return None if c is None else [c[0], c[1], c[0] + c[2], c[1] + c[3]]
def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--remote", action="store_true"); g.add_argument("--tables")
    ap.add_argument("--items", default=str(HERE)); a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items) if l.strip()]
    cache, bad, n = {}, [], 0
    for it in items:
        if it.get("status") != "active": continue
        b, v = it["anchor"]["book"], it["anchor"]["vol"]
        if (b, v) not in cache:
            cache[(b, v)] = latest(b, v) if a.remote else json.load(open(Path(a.tables) / f"{b}_{v}.json"))
        t = cache[(b, v)]; n += 1; e = it["expected"]
        if t is None:
            bad.append((it["id"], it["kind"], "取不到页表")); continue
        if it["kind"] in ("gutter_off", "control"):
            L, R = e["gutter_lines_x"]; rs = it["pages"]["right"]["seq"]
            ls = it["pages"].get("left", {}).get("seq") or rs[:4] + ("b" if rs[-1] == "a" else "d")
            cr, cl = crop_of(t, rs), crop_of(t, ls)
            xs = [x for x in ((cr or [None])[0], (cl or [None, None, None])[2]) if x is not None]
            if not xs or any(not (L - 8 <= x <= R + 8) for x in xs):
                bad.append((it["id"], it["kind"], f"拆线 {xs} 不在版心 [{L},{R}]"))
        elif it["kind"] == "frame_bottom_missing":
            c = crop_of(t, it["pages"]["seq"])
            if c is None or c[3] < e["frame_bottom_y_max"]:
                bad.append((it["id"], it["kind"], f"crop 下边 {c and c[3]} < 下框 {e['frame_bottom_y_max']}"))
    for x in bad: print("✗", *x)
    print(f"page-split：{n} 条，过 {n - len(bad)}，不过 {len(bad)}")
    sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
