#!/usr/bin/env python3
"""共用测试页表的生成与守卫（CV2，2026-11-30；跨板块接口对齐第六节、第十三节③⑤⑥⑦⑧）。

唯一权威是 testsets/<书>/pages.yaml。页单只改 pages.yaml，再跑本脚本生成：
  python testsets/gen.py bench     # 重写 char-segmentation/cut-bench/<书>/bench.json 的 vols.pages、splits、pages_ref、pages_sha
  python testsets/gen.py testset   # 重写 splits/testset.yaml（生成物，勿手改；scripts/testset.py 的读口不变）
  python testsets/gen.py check     # 守卫：入库的生成物与 pages.yaml 再生成的结果不一致就退出 1

规则：
- cut-bench 的 vols.pages＝pages.yaml 里 gold 含 cut-bench 的页；splits＝其中没写 cut_split: none 的页按 tier 分
  （random／hard；regress 档有 cut-bench 金标时进 splits.regress）。cut_split: none 的页只冻结、不计 2d 分。
  每册的 source、pack、pack_label 留在 bench.json（不是页单）；page_image_sha256 取自 pages.yaml。
- pages_sha 算法与 cv open_guji_cv/eval/testset.py 的 pages_sha 相同（vol、page、tier、split 四字段，按 vol、page 排序，
  逐行 json 用换行连起来，sha256 前 16 位）；装了 cv 时 check 会拿 cv 的函数再对一遍。
- splits/testset.yaml：test 的整册条目取 volumes.test，「册:页」条目＝split=test 而所在册不在 volumes.test 的页；
  dev 取 volumes.tune；also_exclude 取 testsets/_common.yaml。
"""
import hashlib, json, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
TS = ROOT / "testsets"
CUT = ROOT / "char-segmentation" / "cut-bench"
TIERS = ("random", "hard", "regress")


def books():
    return sorted(p.parent.name for p in TS.glob("*/pages.yaml"))


def load(book):
    d = yaml.safe_load((TS / book / "pages.yaml").read_text(encoding="utf-8"))
    seen = set()
    for p in d["pages"]:
        k = (str(p["vol"]), int(p["page"]))
        assert k not in seen, f"{book}: {k} 重复"
        seen.add(k)
        assert p["tier"] in TIERS, f"{book}: {k} tier {p['tier']!r}"
        assert p["split"] in ("test", "tune", "blind"), f"{book}: {k} split {p['split']!r}"
    return d


def pages_sha(pages):
    rows = sorted(({"vol": str(p["vol"]), "page": int(p["page"]), "tier": p.get("tier"), "split": p.get("split")}
                   for p in pages), key=lambda r: (r["vol"], r["page"]))
    text = "\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def bench_json(book, d):
    """按 pages.yaml 重出 cut-bench/<书>/bench.json 的内容（其余键原样保留）。"""
    f = CUT / book / "bench.json"
    meta = json.loads(f.read_text(encoding="utf-8"))
    old = meta.get("vols") or {}
    vols, splits = {}, {}
    for p in sorted(d["pages"], key=lambda p: (str(p["vol"]), int(p["page"]))):
        if "cut-bench" not in (p.get("gold") or []):
            continue
        v, n = str(p["vol"]), int(p["page"])
        assert v in old, f"{book}: 册 {v} 在 bench.json 里没有 source／pack 记录，先补册信息"
        x = vols.setdefault(v, {**{k: val for k, val in old[v].items() if k not in ("pages", "page_image_sha256")},
                                "pages": [], "page_image_sha256": {}})
        x["pages"].append(n)
        if p.get("page_image_sha256"):
            x["page_image_sha256"][str(n)] = p["page_image_sha256"]
        if p.get("cut_split") != "none":
            splits.setdefault(p["tier"], {}).setdefault(v, []).append(n)
    for x in vols.values():      # 键序固定：pages 在前
        pages, sha = x.pop("pages"), x.pop("page_image_sha256")
        rest = dict(x); x.clear(); x.update({"pages": pages, **rest, "page_image_sha256": sha})
    out = {}
    for k, val in meta.items():
        if k in ("pages_ref", "pages_sha"):
            continue
        out[k] = vols if k == "vols" else {t: splits[t] for t in TIERS if t in splits} if k == "splits" else val
        if k == "book":
            out["pages_ref"] = f"testsets/{book}/pages.yaml@{d['version']}"
            out["pages_sha"] = pages_sha(d["pages"])
    return json.dumps(out, ensure_ascii=False, indent=1) + "\n"


def testset_yaml():
    common = yaml.safe_load((TS / "_common.yaml").read_text(encoding="utf-8"))
    L = ["# 训练评测隔离清单（CV2、CV3 共用）。**生成物，勿手改**：由 testsets/<书>/pages.yaml 经 `python testsets/gen.py testset` 生成。",
         "# 规矩：test 里的册和页，不进任何模型的训练、校准、调参，也不进评测时的字形库；dev 用来调参、拟校准表、看错例；",
         "#       没列出的册都是 train。条目可以是整册或「册＋pages」；按页的 test 条目从该册的 dev／train 里扣掉。",
         "# 读法：scripts/testset.py（load()、is_test(书, 册, 页)、vols(书, 集)）。要改清单改 testsets/<书>/pages.yaml。",
         f"version: {common['testset_version']}", "books:"]
    for book in books():
        d = load(book)
        vol = d.get("volumes") or {}
        L.append(f"  {d['book_id']}:            # {d['book']}")
        tv = [str(x["vol"]) for x in vol.get("test") or []]
        L.append("    test:")
        for x in vol.get("test") or []:
            L.append("      - " + json.dumps({"vol": str(x["vol"]), "why": x.get("why", "")}, ensure_ascii=False))
        by = {}
        for p in d["pages"]:
            if p["split"] == "test" and str(p["vol"]) not in tv:
                by.setdefault(str(p["vol"]), []).append(int(p["page"]))
        for v in sorted(by):
            L.append("      - " + json.dumps({"vol": v, "pages": sorted(by[v]), "why": f"testsets/{book}/pages.yaml 的 split=test 页"}, ensure_ascii=False))
        dev = vol.get("tune") or []
        L.append("    dev:" + (" []" if not dev else ""))
        for x in dev:
            L.append("      - " + json.dumps({"vol": str(x["vol"]), "why": x.get("why", "")}, ensure_ascii=False))
    L.append(f"also_exclude: {common['also_exclude']}")
    return "\n".join(L) + "\n"


def targets():
    out = {CUT / b / "bench.json": bench_json(b, load(b)) for b in books() if (CUT / b / "bench.json").is_file()}
    out[ROOT / "splits" / "testset.yaml"] = testset_yaml()
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    t = targets()
    if cmd == "check":
        # splits/testset.yaml 还没入库（dataset #217 合并前）时不查它；入库后必须与生成结果一致
        t = {f: s for f, s in t.items() if f.is_file() or f.name == "bench.json"}
        bad = [str(f.relative_to(ROOT)) for f, s in t.items() if not f.is_file() or f.read_text(encoding="utf-8") != s]
        try:
            from open_guji_cv.eval.testset import pages_sha as cv_sha
            bad += [f"{b}: pages_sha 与 cv 的算法不一致" for b in books() if cv_sha(load(b)["pages"]) != pages_sha(load(b)["pages"])]
        except ImportError:
            pass
        print("\n".join(f"与 pages.yaml 不一致：{b}" for b in bad) or f"对得上（{len(t)} 个生成物）")
        sys.exit(1 if bad else 0)
    for f, s in t.items():
        if (cmd == "bench") == (f.name == "bench.json") and cmd in ("bench", "testset"):
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(s, encoding="utf-8")
            print("已写", f.relative_to(ROOT))


if __name__ == "__main__":
    main()
