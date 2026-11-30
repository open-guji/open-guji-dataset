"""史記 02/03/18 decide 多册测试集 shiji-multi v1（CV4，2026-11-30）。
由 decide-bench/human-rulings/988g3f0wsu（11,805 格人裁金标）按册抽出，不新增标注。
用法：python scripts/build_shiji_decide_multi_1130.py <u2cell 目录（SJ bench取数 u2cell/）>
"""
import gzip, json, random, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "decide-bench"
OUT = R / "shiji-multi" / "v1"; OUT.mkdir(parents=True, exist_ok=True)
U2 = Path(sys.argv[1])
VOLS = ("02", "03", "18")
SAMPLE_QUICK = 300           # 整册快审人裁每册随机抽数（seed 固定）
gm4 = {(l.split("\t")[0], int(l.split("\t")[1])) for l in open(OUT / "gm4_u_only_1129.tsv", encoding="utf-8").read().splitlines()[1:]}   # GM4-human-1129-sj-a 436 条（中心库 events 取）
inc = collections.defaultdict(list)
for l in open(R / "gate-cases/shiji-incidents.jsonl", encoding="utf-8"):
    e = json.loads(l)
    if e.get("u") and e.get("cell"):
        inc[(e["cell"].split(":")[0].zfill(2), int(e["u"]))].append(e["category"])
rows = [json.loads(l) for l in open(R / "human-rulings/988g3f0wsu/items.jsonl", encoding="utf-8")]
by = collections.defaultdict(list)
for r in rows:
    a = r["anchor"]
    if a["vol"] in VOLS and r["status"] == "active":
        by[a["vol"]].append(r)
rnd = random.Random(1130)
out = []
for v in VOLS:
    quick = [r for r in by[v] if r["stratum"] == "整册快审人裁"]
    must = [r for r in by[v] if r["stratum"] != "整册快审人裁" or (v, r["anchor"]["u"]) in gm4 or (v, r["anchor"]["u"]) in inc]
    ids = {r["id"] for r in must}
    rest = [r for r in quick if r["id"] not in ids]
    pick = sorted(rnd.sample(rest, min(SAMPLE_QUICK, len(rest))), key=lambda r: r["anchor"]["u"])
    for r in must + pick:
        a = r["anchor"]; tags = []
        if (v, a["u"]) in gm4: tags.append("gm4_u_only_1129")
        if (v, a["u"]) in inc: tags += ["incident:" + c for c in inc[(v, a["u"])]]
        if not a.get("bbox"): tags.append("no_bbox")
        out.append({"id": r["id"], "anchor": {"ws": "988g3f0wsu", "book": v, "u": a["u"], "page": a["page"], "page_image_sha256": a["page_image_sha256"],
                    "cord_box_xywh": a["cord_box_xywh"], "bbox": a.get("bbox"), "space": a.get("space"), "key_at_freeze": a["key_at_freeze"]},
                    "expected": r["expected"], "label_origin": r["label_origin"], "stratum": r["stratum"], "tags": tags,
                    "sample": "必收" if r in must else "整册快审抽样", "source_events": r["source_events"]})
with open(OUT / "items.jsonl", "w", encoding="utf-8") as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
# guards_check --human 用：cell\tchar（u 经 SJ 身份账 u2cell 落到现行 main 切分的格号；对不上的不写）
miss = 0
with open(OUT / "human_by_cell.tsv", "w", encoding="utf-8") as f:
    for v in VOLS:
        m = {}
        for l in gzip.open(U2 / f"{v}.u2cell.tsv.gz", "rt", encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if p[0].isdigit(): m[int(p[0])] = p[1]
        for r in out:
            if r["anchor"]["book"] == v:
                c = m.get(r["anchor"]["u"])
                if c: f.write(f"{c}\t{r['expected']['char']}\n")
                else: miss += 1
cnt = collections.Counter((r["anchor"]["book"], r["stratum"]) for r in out)
meta = {"name": "decide-bench/shiji-multi", "version": "1.0.0", "created": "2026-11-30", "owner": "CV4", "source": "decide-bench/human-rulings/988g3f0wsu v0.1.0（不新增标注）",
        "books": {"988g3f0wsu": list(VOLS)}, "counts": {"items": len(out), "by_vol_stratum": {f"{k[0]}|{k[1]}": v for k, v in sorted(cnt.items())},
        "gm4_u_only_1129": sum("gm4_u_only_1129" in r["tags"] for r in out), "incident": sum(any(t.startswith("incident:") for t in r["tags"]) for r in out),
        "no_bbox": sum("no_bbox" in r["tags"] for r in out), "u_not_in_u2cell": miss},
        "sampling": f"必收：非整册快审层全部＋GM4 u-only 436 格＋事故回归例命中格；整册快审每册随机 {SAMPLE_QUICK}（random.Random(1130)，排除必收）。必收部分可当总体，抽样部分不能估全册错率。"}
json.dump(meta, open(OUT / "metadata.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(meta["counts"], ensure_ascii=False, indent=1))
