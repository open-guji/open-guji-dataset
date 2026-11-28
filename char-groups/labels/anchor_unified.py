"""给 unified.jsonl 每行补锚点 `anchor`（CV3，2026-11-28，四大步bench工作计划「卡住的」unified 一行）。

unified 的 `id`（册:页:列:格）是 10 月旧切分的格号，现行切分已漂移（殿本 vol01 换过图源，页号都变了），不能再当身份。
锚点按「字格永久编号 u」挂（ai-team domain/文本/字格永久编号u/使用指南.md）：

| `anchor.status` | 含义 | 来源 |
|---|---|---|
| `u` | 有 u：`u`、`u_book`（u 所在册）、`key_at_u`（盖 u 时的格号，只作参考）、`event_u`（带 u 的事件抄件 id）；有框时另带 `page`、`bbox`、`space` | 中心库该人裁事件的 `~u` 抄件（manager `guji uid stamp` 写的，u 在 `target.anchor.u` 或 `payload.u`） |
| `u_void` | 人裁事件有，但 u 迁移时绑不上现行格（格已不在现行账里、有账册人裁无 u 等），`reason` 记理由或清单名 | ai-team `字格永久编号u/*.tsv`（CV0 u_void 扫描、GM2 有账册人裁无u） |
| `unbound` | 人裁事件有，既没 `~u` 抄件也不在 u_void 清单 | — |
| `none` | 没有中心库事件（`variant/`、`review/`、`pair_review/` 本地来源），**补不上**：没事件、没框；按旧格号同页重绑抽样只对一半左右（见下），不用 | — |

按页重绑的抽样（有 u 真值的事件行，vol04 872 行）：旧格号＝现行格号只 431 行（49%）；同页同字取最近格的办法答了的 471 行里对 427（91%），没答 401 行。
都不够当金标，故 `none` 行如实记，不猜。

用法（只读中心库）：
    python char-groups/labels/anchor_unified.py --out unified.anchored.jsonl [--copies u_copies.json] [--void <ai-team domain/文本/字格永久编号u>]
不给 `--copies` 就从中心库拉（要 guji-manager 与读令牌）。缺省只出统计，给 `--write` 才改写 unified.jsonl 本身。
"""
import argparse
import collections
import csv
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = "siku-zongmu"


def pull_copies() -> list[dict]:
    from guji_manager.datastore.d1conn import connect
    c, out, last = connect(), [], ""
    q = ("select id, book, kind, json_extract(target,'$.key'), u, json_extract(target,'$.anchor.bbox'), "
         "json_extract(target,'$.anchor.space'), json_extract(target,'$.anchor.key'), ts from events "
         "where ws=? and id>? and id like '%~u' order by id limit 3000")
    while True:
        r = c.execute(q, [WS, last]).fetchall()
        if not r:
            return out
        for i, bk, kind, key, u, bb, sp, akey, ts in r:
            out.append({"id": i, "book": bk, "kind": kind, "key": key, "u": u,
                        "bbox": json.loads(bb) if isinstance(bb, str) else bb, "space": sp, "anchor_key": akey, "ts": ts})
        last = r[-1][0]


def load_void(d: str | None) -> dict:
    """ai-team 字格永久编号u 目录下各清单：事件 id → 绑不上 u 的理由。"""
    out = {}
    for f in sorted(glob.glob(str(Path(d) / "*.tsv"))) if d else []:
        with open(f, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        col = next((c for c in (rows[0] if rows else {}) if "事件id" in c), None)
        if not col:
            continue
        for row in rows:
            e = (row.get(col) or "").split("~")[0]
            why = (row.get("u_void理由") or "").strip()
            if e and not (row.get("u") or "").strip() and (e not in out or why):      # 有具体理由的清单优先
                out[e] = why or Path(f).stem
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unified", default=str(HERE / "unified.jsonl"))
    ap.add_argument("--copies")
    ap.add_argument("--void")
    ap.add_argument("--out")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    copies = json.load(open(a.copies, encoding="utf-8")) if a.copies else pull_copies()
    by = collections.defaultdict(list)
    for x in copies:
        if x.get("u") is not None:
            by[x["id"].split("~")[0]].append(x)
    void = load_void(a.void)
    lines = Path(a.unified).read_text(encoding="utf-8").splitlines()
    st, out = collections.Counter(), []
    for ln in lines:
        r = json.loads(ln)
        ev = (r.get("event") or "").split("~")[0]
        if not ev:
            anc = {"status": "none"}
        elif by.get(ev):
            x = max(by[ev], key=lambda y: (y["ts"] or "", y["id"]))       # 同一原件多份抄件时取最新
            if len({(y["book"], y["u"]) for y in by[ev]}) > 1:
                st["u:多份抄件 u 不同，取最新"] += 1
            anc = {"status": "u", "u": int(x["u"]), "u_book": x["book"], "key_at_u": x["key"], "event_u": x["id"]}
            if x.get("bbox"):
                anc |= {"page": int(str(x["key"]).split(":")[1]), "bbox": x["bbox"], "space": x.get("space") or "raw_page_px@top-right"}
        elif ev in void:
            anc = {"status": "u_void", "reason": void[ev]}
        else:
            anc = {"status": "unbound"}
        st[anc["status"]] += 1
        r["anchor"] = anc
        out.append(json.dumps(r, ensure_ascii=False))
    text = "\n".join(out) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    if a.write:
        Path(a.unified).write_text(text, encoding="utf-8")
    print(json.dumps({"行": len(lines), **st}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
