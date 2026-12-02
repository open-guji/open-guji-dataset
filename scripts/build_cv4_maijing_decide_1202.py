"""脉经定字测试集 decide-bench/maijing（CV4，2026-12-02）：从 decide-bench/book-human/99k3i35yww 现成人标冻结，不新标。

  python scripts/build_cv4_maijing_decide_1202.py --pack1 <第 1 册冻结包解开的产物根/1> --ledger1 <中心库 feedback/uid/1.jsonl> \
      [--wenyi <己已巳日曰文意核对 json>] --out decide-bench/maijing

做法
- 测试集（items.jsonl，跑分用）：`vol1-u`（带 u）里 verdict=confirm、有字的人裁，按 `bbox_xywh`（cord，左上原点）换成原图右上原点框，
  对冻结包 row_segment 的 quad_page 做 IoU（≥0.5、次格 <0.2）定 `key_at_freeze`；页须在 testsets/maijing/pages.yaml 且 split=test。
- `events-no-u` 第 01 册无 u 的老人裁：旧格号 `01:页:列:格` → 身份账最早一行（11-25 init）同格号的 u 与框，再按框 IoU 绑格；
  绑上且与 vol1-u 不重格的只进调参集、status=uncertain：11-18 旧格号与 11-25 身份账首行切分不全一致，同格不同批次字不同的有 12 处
  （如 1:28:10:10 卜／下，1118q 批格号整体错位、后来另出 rebind 批），不能当测试金标。第 02–06 册：第 2 册 11-27 重切、第 3–6 册没有产物包与身份账，挂不上，全剔并计数。
- 调参集（tune.jsonl，不进跑分）：测试页之外的第 1 册格。
- `glyph-human` 不收：那 3,515 例就是本书字形库（h1:3514）本身，进测试集等于考库里原题；只计数。
- 己已巳、日曰：金标按文意字（Sheldon 12-01：己已巳全书混刻、一律按文意录字）；给 --wenyi 时按核对结果改字并留 history。
- Sheldon 11-26 在 decide-bench/large 上复核过的脉经格（history change=audited）：同格字不同时以复核字为准（只有 1:51:2:2 埶→熱）。
- 其余字一律严格码位（金标即 Sheldon 定的码位，不做异体折叠）。
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "decide-bench/book-human/99k3i35yww"
WS = "99k3i35yww"
JISI = set("己已巳日曰")


def cells(pack: Path, page: int, cache: dict = {}) -> list:
    if page in cache:
        return cache[page]
    f, out = pack / "row_segment" / f"p{page:04d}.json", []
    if f.exists():
        vol = pack.name
        for col in json.loads(f.read_text(encoding="utf-8"))["cells"]["columns"]:
            for cl in col.get("cells") or []:
                q = cl.get("quad_page")
                if not q or cl.get("kind") in ("blank", None):
                    continue
                xs, ys = [p[0] for p in q], [p[1] for p in q]
                out.append((f"{vol}:{page}:{col['col']}:{cl['slot']}{cl.get('sub') or ''}", [min(xs), min(ys), max(xs), max(ys)]))
    cache[page] = out
    return out


def iou(p, q) -> float:
    ix = max(0.0, min(p[2], q[2]) - max(p[0], q[0]))
    iy = max(0.0, min(p[3], q[3]) - max(p[1], q[1]))
    u = (p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - ix * iy
    return ix * iy / u if u > 0 else 0.0


def page_w(pack: Path, page: int) -> int | None:
    f = pack / "page_survey" / f"p{page:04d}.json"
    return json.loads(f.read_text(encoding="utf-8"))["page_survey"]["width"] if f.exists() else None


def bind(pack: Path, page: int, xywh) -> tuple[str | None, list | None, float]:
    w = page_w(pack, page)
    if w is None:
        return None, None, 0.0
    x, y, bw, bh = xywh
    box = [w - x - bw, y, w - x, y + bh]                       # cord（左上原点）→ 原图右上原点（同 quad_page）
    c = sorted(((iou(box, b), k) for k, b in cells(pack, page)), reverse=True)
    if not c:
        return None, box, 0.0
    ok = c[0][0] >= 0.5 and (len(c) < 2 or c[1][0] < 0.2)
    return (c[0][1] if ok else None), [round(v, 2) for v in box], round(c[0][0], 3)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack1", required=True)
    ap.add_argument("--ledger1", required=True)
    ap.add_argument("--wenyi", help="己已巳日曰文意核对：{id: {char, why, model}}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pack = Path(a.pack1)
    raw_idx = json.loads((pack / "_raw_index.json").read_text(encoding="utf-8"))
    pages = yaml.safe_load((ROOT / "testsets/maijing/pages.yaml").read_text(encoding="utf-8"))
    test_pages = {int(p["page"]): p for p in pages["pages"] if str(p["vol"]) == "1" and p["split"] == "test"}
    wenyi = json.loads(Path(a.wenyi).read_text(encoding="utf-8")) if a.wenyi else {}
    audited: dict[str, tuple[str, str]] = {}                       # large 里 Sheldon 复核过的脉经格：现格号 → (字, 理由)
    for l in (ROOT / "decide-bench/large/items.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(l)
        aud = [h for h in r.get("history") or [] if h.get("change") == "audited"]
        if r["anchor"].get("ws") == WS and aud:
            audited["1:" + r["anchor"]["key_at_freeze"].split(":", 1)[1]] = (r["expected"]["char"], aud[-1]["why"])
    stat = collections.Counter()
    test, tune, dropped = [], [], []
    seen: dict[str, dict] = {}

    def emit(it: dict, key: str, box: list, sc: float, u: int, page: int, src: str, tune_only: bool = False) -> None:
        sha = (raw_idx.get(f"{page}.png") or {}).get("sha256")
        tp = None if tune_only else test_pages.get(page)
        if tp and tp.get("page_image_sha256") and sha and tp["page_image_sha256"] != sha:
            stat[f"{src}:页图sha与页表不符"] += 1
            dropped.append({"id": it["id"], "why": "页图 sha 与 testsets 页表不符"})
            return
        ch = it["expected"]["char"]
        hist = list(it.get("history") or [])
        w = wenyi.get(it["id"])
        if ch in JISI and w and w.get("char") and w["char"] != ch:
            hist.append({"ts": "2026-12-02", "change": f"expected.char {ch}→{w['char']}",
                         "why": f"己已巳／日曰按文意录字（Sheldon 12-01）：{w.get('why', '')}（{w.get('model', '')}）"})
            stat["文意改字"] += 1
            ch = w["char"]
        if key in audited and audited[key][0] != ch:
            hist.append({"ts": "2026-12-02", "change": f"expected.char {ch}→{audited[key][0]}",
                         "why": f"沿用 decide-bench/large 2026-11-26 复核：{audited[key][1]}"})
            stat["沿用large复核改字"] += 1
            ch = audited[key][0]
        row = {"id": f"{WS}:{key}", "anchor": {"ws": WS, "book": "1", "page": page, "u": u, "key_at_freeze": key,
                                              "space": "raw_page_px@top-right", "bbox": box,
                                              "cord_box_xywh": it["anchor"].get("bbox_xywh"), "page_image_sha256": sha, "bind_iou": sc},
               "expected": {"char": ch}, "label_origin": "human", "by": it.get("by", "Sheldon"),
               "stratum": f"{src}·{it.get('stratum') or ''}".rstrip("·"),
               "status": "uncertain" if tune_only else "active", "split": "test" if tp else "tune",
               "source": {"shard": f"decide-bench/book-human/99k3i35yww/{src}", "id": it["id"]},
               "source_events": it.get("source_events") or [],
               "history": hist + [{"ts": "2026-12-02", "change": "created", "why": "CV4 冻结脉经定字测试集（从 book-human 人标挑出，不新标）"}]}
        if ch in JISI:
            row["tags"] = ["文意字"]
        if key in seen:
            prev = seen[key]
            stat[f"{src}:与已收格重格"] += 1
            if prev["expected"]["char"] != ch:
                stat[f"{src}:重格且字不同·剔"] += 1
                dropped.append({"id": it["id"], "why": f"与 {prev['id']} 同格（{key}）字不同：{prev['expected']['char']}≠{ch}"})
            return
        seen[key] = row
        (test if tp else tune).append(row)
        stat[f"{src}:{'test' if tp else 'tune'}"] += 1

    # 1) vol1-u
    for l in (SRC / "vol1-u/items.jsonl").read_text(encoding="utf-8").splitlines():
        it = json.loads(l)
        an, ex = it["anchor"], it["expected"]
        if it.get("status") != "active" or ex.get("verdict") != "confirm" or not ex.get("char"):
            stat[f"vol1-u:非字金标({ex.get('verdict')})"] += 1
            continue
        key, box, sc = bind(pack, int(an["page"]), an["bbox_xywh"])
        if not key:
            stat["vol1-u:框绑不上冻结包格"] += 1
            dropped.append({"id": it["id"], "why": f"框绑不上（最高 IoU {sc}）"})
            continue
        emit(it, key, box, sc, int(an["u"]), int(an["page"]), "vol1-u")

    # 2) events-no-u：第 01 册按身份账最早一行补 u＋框；其余册挂不上
    led = [json.loads(l) for l in Path(a.ledger1).read_text(encoding="utf-8").splitlines() if l.strip()]
    first: dict[str, tuple[int, list]] = {}
    for r in sorted(led, key=lambda r: r["ts"]):
        for k, u in (r.get("map") or {}).items():
            if k not in first and (r.get("boxes") or {}).get(k):
                first[k] = (u, r["boxes"][k])
    for l in (SRC / "events-no-u/items.jsonl").read_text(encoding="utf-8").splitlines():
        it = json.loads(l)
        an, ex = it["anchor"], it["expected"]
        bo = an.get("book_old") or an.get("book")
        if bo != "01":
            stat[f"events-no-u:第{bo}册挂不上u"] += 1
            continue
        if ex.get("verdict") != "confirm" or not ex.get("char"):
            stat[f"events-no-u:01非字金标({ex.get('verdict')})"] += 1
            continue
        old = an.get("key_at_label") or ""
        nk = "1:" + old.split(":", 1)[1] if ":" in old else None
        if not nk or nk not in first:
            stat["events-no-u:01旧格号在身份账查不到"] += 1
            dropped.append({"id": it["id"], "why": f"旧格号 {old} 在身份账查不到"})
            continue
        u, xywh = first[nk]
        page = int(nk.split(":")[1])
        key, box, sc = bind(pack, page, xywh)
        if not key:
            stat["events-no-u:01框绑不上冻结包格"] += 1
            dropped.append({"id": it["id"], "why": f"框绑不上（最高 IoU {sc}）"})
            continue
        it = {**it, "anchor": {**an, "bbox_xywh": xywh}}
        emit(it, key, box, sc, int(u), page, "events-no-u", tune_only=True)

    g = sum(1 for _ in (SRC / "glyph-human/items.jsonl").open(encoding="utf-8"))
    stat["glyph-human:不收（即本书字形库）"] = g
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    key_order = lambda r: (r["anchor"]["page"], r["anchor"]["u"])                 # noqa: E731
    for name, rows in (("items.jsonl", test), ("tune.jsonl", tune)):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sorted(rows, key=key_order)), encoding="utf-8")
    (out / "dropped.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in dropped), encoding="utf-8")
    (out / "build-stats.json").write_text(json.dumps(dict(sorted(stat.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(sorted(stat.items())), ensure_ascii=False, indent=1))
    print(f"test {len(test)}（{len({r['anchor']['page'] for r in test})} 页）、tune {len(tune)}、剔 {len(dropped)}")


if __name__ == "__main__":
    main()
