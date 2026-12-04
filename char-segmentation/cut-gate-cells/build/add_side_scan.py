"""把一批「看图定过对错的格」增量加进本分片（不重建已有的页和标签）：
python add_side_scan.py <判定.jsonl> <packs.json> <包根目录模板> <原图根目录模板> <本分片根>

用于 side-scan-1204：Book 用 cv #2588 `foreign_scan --side-min 0.3` 扫 v0.1 册的现行主包，命中的格 CV2 原图 1 倍逐格看定
（`build/side_scan_1204.jsonl`，带 `skip` 的不收）。这批格是检测自己挑出来的，记 `tier: audit`、`split: train`，不进主指标。

- 判定.jsonl：一行一格 `{"key", "book"(短名), "vol", "page", "col", "slot", "sub", "label", "kinds", "cls", …}`；
- packs.json：`{"<短名>:<册>": "<包名>"}`（记进 bench.json 的 src 与标签的 `pack`）；
- 包根目录模板、原图根目录模板：含 `{short}`、`{vol}`，如 `/work/{short}/packs/{vol}`、`/work/{short}/raw/{vol}`。

一页只能冻一次切分：
- 这页还没冻过 → 按现行主包冻进 `pages/<册>.jsonl`，标签进 `labels.jsonl`；
- 这页已经冻过（别的来源、别的切分）→ 同格的框与这次的差 ≤ 6px 就挂在已冻的那页上；差得多的（切分不是同一份）另存
  `<短名>/side_scan_labels.jsonl`（带 `pack`、`page_sha256`，bench 不读，留作回归样本）；
- 人钉的格、已有同键标签的格不收（报出来）。
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from freeze import TOL, freeze_page, to_tl  # noqa: E402

BOOK_ID = {"shiji": "988g3f0wsu", "qtw": "995ejelvk0", "maijing": "99k3i35yww"}
SOURCE = "side-scan-1204"


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def _dump(p: Path, rows: list[dict], compact: bool = False) -> None:
    sep = (",", ":") if compact else (", ", ": ")
    p.write_text("".join(json.dumps(r, ensure_ascii=False, separators=sep) + "\n" for r in rows), encoding="utf-8")


def main(judge, packs_json, prod_tpl, img_tpl, out):
    out = Path(out)
    packs = json.loads(Path(packs_json).read_text(encoding="utf-8"))
    rows = [r for r in _jsonl(Path(judge)) if not r.get("skip")]
    by = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in rows:
        by[r["book"]][str(r["vol"])][int(r["page"])].append(r)
    counts = json.loads((out / "counts.json").read_text(encoding="utf-8"))
    for short, vols in by.items():
        d = out / short
        labels = _jsonl(d / "labels.jsonl")
        have = {x["key"] for x in labels}
        bench = json.loads((d / "bench.json").read_text(encoding="utf-8"))
        extra, st = _jsonl(d / "side_scan_labels.jsonl"), Counter()
        for vol, pages in sorted(vols.items()):
            prod, img = Path(prod_tpl.format(short=short, vol=vol)), Path(img_tpl.format(short=short, vol=vol))
            pack = packs[f"{short}:{vol}"]
            src = f"现行主包 {pack}（2026-12-04 取，side-scan-1204）"
            frozen = _jsonl(d / "pages" / f"{vol}.jsonl")
            fz = {r["page"]: r for r in frozen}
            added = False
            for page, ls in sorted(pages.items()):
                ip = img / f"{page}.png"
                W, H = Image.open(ip).size
                sha = hashlib.sha256(ip.read_bytes()).hexdigest()
                now = freeze_page(prod, page, W, H, {int(l["col"]) for l in ls})
                rec = fz.get(page)
                if rec is not None and rec["page_sha256"] != sha:
                    raise SystemExit(f"{short} {vol} p{page}：已冻那页的原图 sha 与这次的不同")
                cols = rec["columns"] if rec is not None else now
                idx = {(c["col"], x["slot"], x["sub"]): (c, x) for c in cols for x in c["cells"]}
                idx_now = {(c["col"], x["slot"], x["sub"]): (c, x) for c in now for x in c["cells"]}
                kept = 0
                for l in ls:
                    k3 = (int(l["col"]), int(l["slot"]), l.get("sub") or None)
                    c, x = idx_now[k3]
                    box = to_tl(x["bbox_page"], W)
                    if x.get("manual") or c.get("manual_cells"):
                        st["人钉格"] += 1; continue
                    lab = {"key": l["key"], "book": short, "book_id": BOOK_ID[short], "vol": vol, "page": page, "col": k3[0], "slot": k3[1],
                           "sub": k3[2], "box": box, "label": l["label"], "tier": "audit", "split": "train", "source": SOURCE,
                           "kinds": l["kinds"], "cls": l["cls"], "side_old": l["side_old"]}
                    if rec is not None:
                        old = idx.get(k3)
                        same = old is not None and max(abs(a - b) for a, b in zip(to_tl(old[1]["bbox_page"], W), box)) <= TOL
                        if not same:
                            if not any(e["key"] == l["key"] and e["pack"] == pack for e in extra):
                                extra.append({**lab, "pack": pack, "page_sha256": sha})
                            st["页已按别的切分冻过→另存"] += 1; continue
                        if old[1].get("manual") or old[0].get("manual_cells"):
                            st["人钉格"] += 1; continue
                    if l["key"] in have:
                        st["已有同键标签"] += 1; print("已有同键标签", l["key"], file=sys.stderr); continue
                    labels.append(lab); have.add(l["key"]); kept += 1; st["收"] += 1
                if kept and rec is None:
                    frozen.append({"vol": vol, "page": page, "page_sha256": sha, "img_wh": [W, H], "src": src, "columns": now})
                    added = True
            if added:
                frozen.sort(key=lambda r: r["page"])
                (d / "pages").mkdir(exist_ok=True)
                _dump(d / "pages" / f"{vol}.jsonl", frozen, compact=True)
                v = bench["vols"].setdefault(vol, {"pages": [], "src": ""})
                v["pages"] = [r["page"] for r in frozen]
                if src not in v["src"]:
                    v["src"] = "；".join(filter(None, [v["src"], src]))
        labels.sort(key=lambda x: (x["vol"], x["page"], x["col"], x["slot"], x["sub"] or ""))
        _dump(d / "labels.jsonl", labels)
        if extra:
            extra.sort(key=lambda x: (x["vol"], x["page"], x["col"], x["slot"], x["sub"] or ""))
            _dump(d / "side_scan_labels.jsonl", extra)
        (d / "bench.json").write_text(json.dumps(bench, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        c = Counter((x["tier"], x["split"], x["label"]) for x in labels)
        counts[short] = {**counts[short], "labels": len(labels), "pages": sum(len(v["pages"]) for v in bench["vols"].values()),
                         "by": {f"{t}/{s}/{l}": n for (t, s, l), n in sorted(c.items())}}
        print(short, dict(st), counts[short])
    (out / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:6])
