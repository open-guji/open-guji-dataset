"""cut-errors：把各书线交来的「人标切分错」清单（raw/*.tsv）归一成 items.jsonl。只整理已有标注，不新标。
用法：python build.py（在本目录跑）。"""
import csv, json, hashlib
from pathlib import Path
R = Path(__file__).parent / "raw"
def rd(n): return list(csv.DictReader(open(R / n, encoding="utf-8-sig"), delimiter="\t"))
def num(s):
    s = (s or "").strip()
    return int(s) if s.isdigit() else (s or None)
def slot_of(s):
    s = (s or "").strip()
    return s.rsplit(":", 1)[-1] if ":" in s else (s or None)
out = []
def add(book, book_id, vol, page, col, slot, u, gran, etype, src, who, verified, positive, status="active", bbox=None, note=None, raw=None):
    out.append(dict(book=book, book_id=book_id, vol=str(vol), page=num(page), col=num(col), slot=slot, u=num(u) if u else None,
                    granularity=gran, error_type=(etype or None), positive=positive, human_verified=verified, labeler=who or None,
                    status=status, bbox_page=bbox, source=src, note=note or None, raw_file=raw))
# 全唐文（QTW）
f = "全唐文-切分错正例.tsv"
for r in rd(f):
    pos = r["正例"].startswith("是")
    add("qtw", "995ejelvk0", r["册"], r["页"], r["列"], slot_of(r["格号"]), r["u"], "cell" if r["粒度"] == "格" else "col",
        r["错误类型"], r["来源"], r["谁标"], True, pos, note="；".join(x for x in (r["切分线复核"], r["备注"], "" if pos else r["正例"]) if x), raw=f)
# 脉经（MJ）
f = "脉经切分错正例.tsv"
for r in rd(f):
    hv = r["人核"]
    add("maijing", "99k3i35yww", r["册"], r["页"], r["列"], r["格"] or None, r["u"], "cell" if r["粒度"] == "格" else "col",
        r["错误类型"], r["来源"], "Sheldon" if hv == "是" else ("MJ" if "MJ" in hv else None), hv != "否", True,
        status="stale" if "旧" in r["来源"] else "active", note="；".join(x for x in (r["备注"], "" if hv in ("是", "否") else hv) if x), raw=f)
# 朱楓林集（MBJ）
f = "朱楓林集-98y6h42f41-人标切分错.tsv"
for r in rd(f):
    bb = [int(x) for x in r["bbox"].split("|")] if r["bbox"] else None
    add("mbj", "98y6h42f41", r["vol"], r["page"], r["col"], r["slot"], r["u"], "cell", r["error_type"], r["source"], "Sheldon", True, True,
        status=r["label_status"], bbox=bb, note="；".join(x for x in (r["human_verdict"], r["pending_reason"]) if x), raw=f)
# 汉书（WYG）
f = "汉书-人标与复核切分错-2026-11-30.tsv"
for r in rd(f):
    human = "快审页人标" in r["来源"]
    # 快审页点的是「字形标错」，不一定是切分错：只有日志判过真切分问题的算正例，其余 positive=None（未定）
    pos = True if (not human or "真切分问题" in r["备注"]) else None
    add("hanshu", r["book_id"], r["册"], r["页"], r["列"], slot_of(r["格号"]), r["u"], "cell", r["错误类型"], r["来源"],
        "Sheldon" if human else "WYG", human, pos, note=r["备注"], raw=f)
# 史記（SJ）
f = "史記-切分错误正例.tsv"
for r in rd(f):
    human = "human" in r["标注者"]
    add("shiji", "988g3f0wsu", r["册"], r["页"], r["列"], slot_of(r["格号"]) if r["格号"] else None, r["u"], "cell" if r["格号"] else "col",
        r["错误类型"], r["来源"], "Sheldon／网站读者" if human else "SJ", human, True, note=r["备注"], raw=f)
# 殿本（ZM）：中心库人裁汇总。stale＝换图源（10-27，GUJI-748）前的旧页号，对现图不对应，只看类型分布
f = "殿本-seg-positives.tsv"
for r in rd(f):
    st = r["当前状态"]
    ledger, fixed = st.startswith("台账"), st.startswith("历史错")   # fixed＝Book 点名的旧列端切错，ZM 核过现包已修好
    status = st if st in ("stale", "retired") else ("fixed" if fixed else "active")
    add("dianben", "96mid1ogzk", r["册"], r["页"], r["列"], r["格号或u"] or None, r["u"], "cell" if r["格号或u"] else "col",
        r["错误类型"], r["来源"], "ZM" if ledger else ("Book 点名" if fixed else "Sheldon"), not ledger, True, status=status,
        note="；".join(x for x in (r["备注"], st if ledger else "") if x), raw=f)
for o in out:
    o["id"] = f"{o['book']}:{o['vol']}:{o['page']}:{o['col']}" + (f":{o['slot']}" if o["slot"] else "") + "#" + hashlib.sha1((o["source"] or "").encode()).hexdigest()[:6]
seen = {}
for o in out:
    n = seen.get(o["id"], 0); seen[o["id"]] = n + 1
    if n: o["id"] += f"-{n+1}"
# 现包是否仍错（检测线程 11-30 脚本初判，没人看过）：按 id 并进来
sw = {r["id"]: r for r in rd("still_wrong-检测线程-1130.tsv")}
for o in out:
    r = sw.get(o["id"])
    if r:
        o["now"] = dict(eval_pack=r["eval_pack"], bbox=json.loads(r["bbox_now_tr"]) if r["bbox_now_tr"].startswith("[") else None,
                        page_sha256=r["page_sha256"] or None, still_wrong=r["still_wrong_script"], score=float(r["score_max"] or 0),
                        verified=False)
(Path(__file__).parent / "items.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
from collections import Counter
c = Counter((o["book"], o["granularity"], o["positive"], o["human_verified"], o["status"]) for o in out)
json.dump({"total": len(out), "by": [[*k, v] for k, v in sorted(c.items(), key=str)]}, open(Path(__file__).parent / "counts.json", "w"), ensure_ascii=False, indent=1)
for k, v in sorted(c.items(), key=str): print(k, v)
print(len(out), "ids unique:", len({o["id"] for o in out}))
