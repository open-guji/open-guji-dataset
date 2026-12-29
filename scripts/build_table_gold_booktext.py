#!/usr/bin/env python3
"""表格页金标：由 book-text 的书文（char.json＋cord.json，表格已入库）转成 `table/<书id>/` 下的条目，一页一条。

用法（检查结果 checks.json 由 `table/README.md`「怎么核的」一节的三道检查得来）：
  python3 scripts/build_table_gold_booktext.py --book-text <仓> --rev <提交> --checks checks.json --splits table/splits.json --out table

- 框、行列、字照抄书文；`convert()` 与样例那几页（build_table_gold.py）共用一份。
- 每格写 `check`：
  `ref`  全格短行都和维基文库参校本的同格（或同行）对得上，机器不看参校独立认字也一致；
  `read` 维基没有这几行（三家注、师古注）或版本不同，机器独立认字一致；
  `eye`  机器认不准、看书影核过；
  `empty` 空格，格里没有剩墨；
  没核上的写 `skip`＋原因：评测时这一格和落在里面的预测都不计分，等修好书文再重转。
- `table/splits.json`：哪些页进 `items.jsonl`（bench 用），`split`＝tune 调参、test 只在验收时跑；其余进 `pool/<冊>.jsonl`，不重复。
- 旧条目不动：label_origin=human 的、和已在 items.jsonl 而不在本次范围里的，原样保留。
"""
import argparse
import json
import subprocess
from pathlib import Path

from build_table_gold import convert

ROOT = Path(__file__).resolve().parent.parent
BOOKS = {"988g3f0wsu": {"path": "Book/w/s/u/988g3f0wsu", "alias": "sj", "stratum": "shiji-biao"},
         "988g89tszv": {"path": "Book/s/z/v/988g89tszv", "alias": "hs", "stratum": "hanshu-biao"}}
WHY = "由书文转出：排框时看过书影，再按格核对维基参校、机器独立认字和漏墨、叠框；没核上的格写 skip 不计分"


def load(repo: Path, rev: str, path: str) -> dict:
    return json.loads(subprocess.check_output(["git", "-C", str(repo), "show", f"{rev}:{path}"]))


def volume(repo: Path, rev: str, ws: str, vol: str, checks: dict, ts: str) -> list[dict]:
    b = BOOKS[ws]
    char, cord = (load(repo, rev, f"{b['path']}/default/{vol}.{k}.json") for k in ("char", "cord"))
    keep = {p["page"] for p in char["pages"] if p.get("tables")}
    for d in (char, cord):
        d["pages"] = [p for p in d["pages"] if p["page"] in keep]
    sha = {str(p["page"]): p["image"]["sha256"] for p in cord["pages"]}
    title = {(q["page"], q.get("tab", 1)): t.get("id") for t in char["tables"] for q in t["parts"]}
    rows = convert(char, cord, {"book": f"{b['alias']}{vol}", "ws": ws, "vol": vol, "source_rev": rev, "tags": {}}, sha)
    for r in rows:
        page, e = r["anchor"]["page"], r["expected"]
        r["stratum"] = b["stratum"]
        r["input"]["source"] = f"open-guji/book-text@{rev[:10]} {vol}.char.json"
        r["history"] = [{"ts": ts, "change": "labeled", "why": WHY}]
        for t in e["tables"]:
            t["id"] = title[page, t["tab"]]
        for c in e["cells"]:
            got = checks.get(f"{page}.{c['tab']}.{c['at'][0]}.{c['at'][1]}", "empty" if not c["lines"] else "skip:没有核对结果")
            if got.startswith("skip:"):
                c["skip"] = got[5:]
            else:
                c["check"] = got
        ls = [x for c in e["cells"] for x in c["lines"]]
        r["tags"] = [n for n, on in (("half", e["body_cols"]), ("gap", any(x["kind"] == "blank" for x in ls)),
                                     ("note", any(x["kind"] in ("note", "mixed") for x in ls)), ("merge", any(t["merge"] for t in e["tables"])),
                                     ("join", any(t["join"] for t in e["tables"])), ("multi-table", len(e["tables"]) > 1)) if on]
    return rows


def dump(rows) -> str:
    return "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--book-text", type=Path, required=True)
    ap.add_argument("--rev", required=True)
    ap.add_argument("--checks", type=Path, required=True, help="{书id: {冊: {页.块.行.列: ref|read|eye|empty|skip:原因}}}")
    ap.add_argument("--splits", type=Path, default=ROOT / "table/splits.json")
    ap.add_argument("--out", type=Path, default=ROOT / "table")
    ap.add_argument("--ts", default="2026-12-28T00:00:00Z")
    a = ap.parse_args()
    checks, splits = json.loads(a.checks.read_text()), json.loads(a.splits.read_text())
    for ws, vols in checks.items():
        f = a.out / ws / "items.jsonl"
        items = {r["id"]: r for r in map(json.loads, f.read_text(encoding="utf-8").splitlines())} if f.exists() else {}
        (a.out / ws / "pool").mkdir(parents=True, exist_ok=True)
        for vol, ck in vols.items():
            sp, pool = {int(p): k for k, ps in splits[ws][vol].items() for p in ps}, []
            for r in volume(a.book_text, a.rev, ws, vol, ck, a.ts):
                old = items.get(r["id"])
                if old and "source" not in old["input"]:            # 样例转出的、人校过的，不动
                    continue
                k = sp.get(r["anchor"]["page"])
                if k:
                    items[r["id"]] = {**r, "split": k}
                else:
                    pool.append(r)
            (a.out / ws / "pool" / f"{vol}.jsonl").write_text(dump(pool), encoding="utf-8")
            print(ws, vol, "bench", len(sp), "其余", len(pool))
        order = sorted(items.values(), key=lambda r: (r["anchor"]["book"], r["anchor"]["page"]))
        f.write_text(dump(order), encoding="utf-8")


if __name__ == "__main__":
    main()
