"""给 page-edges 打分：对 page-pins/items.jsonl 的某个 ref_state 算召回／查准。（GM1 2026-12-06）

用法：python scripts/score_page_edges_pins.py <扫描结果.tsv> --state pre-fix-1204|post-fix-1206|current-1206n [--book 995ejelvk0]
扫描结果＝ai-team domain/GM/GM1/tools/scan_page_edges.py（或 guji start page-edges 的 TSV）输出，列：册 页 head 首差 末差 类别 …
只统计该 state 里属于被扫册的页；「标出」＝该页出现在 TSV 里（任何类别）。bad 页被标出＝命中；ok 页被标出＝误报。
金标很小（见 page-pins/README.md），区间用 Wilson 95%，只当回归护栏，不当达标线。
"""
import argparse, csv, json, math
from pathlib import Path

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)

ap = argparse.ArgumentParser(); ap.add_argument("tsv"); ap.add_argument("--state", required=True); ap.add_argument("--book", default="995ejelvk0")
a = ap.parse_args()
D = Path(__file__).resolve().parent.parent / "page-pins"
flag = {}
for r in list(csv.reader(open(a.tsv, encoding="utf-8"), delimiter="\t"))[1:]:
    flag[(r[0], int(r[1]))] = r[5]
items = [json.loads(l) for l in open(D / "items.jsonl", encoding="utf-8")]
items = [i for i in items if i["input"]["ref_state"] == a.state and i["anchor"]["book"] == a.book]
scanned_vols = {v for v, _ in flag} or set()
bad = [i for i in items if i["expected"]["verdict"] == "bad"]
ok = [i for i in items if i["expected"]["verdict"] == "ok"]
key = lambda i: (i["anchor"]["vol"], i["anchor"]["page"])
hit = [i for i in bad if key(i) in flag]; fp = [i for i in ok if key(i) in flag]
print(f"state={a.state} 金标 bad {len(bad)} ok {len(ok)}")
lo, hi = wilson(len(hit), len(bad))
print(f"召回 {len(hit)}/{len(bad)}  Wilson95% [{lo:.2f}, {hi:.2f}]；漏：{[key(i) for i in bad if key(i) not in flag]}")
tp = len(hit); n = tp + len(fp)
lo, hi = wilson(tp, n)
print(f"查准 {tp}/{n}  Wilson95% [{lo:.2f}, {hi:.2f}]；误报：{[key(i) for i in fp]}")
