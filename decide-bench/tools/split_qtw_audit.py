# -*- coding: utf-8 -*-
"""qtw-new v0.2.0 抽查层改名并生成 decide-guards 回归例（CV4，2026-11-30）。
1) items.jsonl：stratum「抽查·review」→「抽查·送审首选」（这些格是 admit=false 的送审格，不是放行通道）；
2) bad_flags.jsonl：channel「review」→「送审(未放行)」，补 kind=audit_unadmitted_top1／audit_admitted_wrong；
3) gate-cases/qtw-newvol-audit.jsonl：抽查 195 格（category wrong_admit_audit，放行则字须＝金标）＋点错 16 格
   （category audit_bad_char，不放行或放行字≠机器错字）；放行点错的 7 格带 known_exception，待 QTW 补正字后回填。
幂等：可重复运行。"""
import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
Q = D / "qtw-new"
REV = "送审(未放行)"
KNOWN = "放行错（抽查点错，无正字）：待 QTW 形近字线补正字、CV4 定位通道后修；修后复测移除（CV4 2026-11-30）"
items = [json.loads(l) for l in (Q / "items.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
cases = []
for it in items:
    if it["stratum"] == "抽查·review":
        it["stratum"] = "抽查·送审首选"
        it["history"].append({"ts": "2026-11-30", "change": "stratum 改名", "why": "该层是 admit=false 的送审格首选字，不是放行通道，放行错率不计入（CV4）"})
    if it["stratum"].startswith("抽查·") and it["status"] == "active":
        ch = it["stratum"].split("·", 1)[1]
        ch = REV if ch == "送审首选" else ch
        cases.append({"book": it["anchor"]["ws"], "vol": it["anchor"]["book"], "cell": it["anchor"]["key_at_freeze"], "u": None,
                      "category": "wrong_admit_audit", "channel": ch, "human": it["expected"]["char"], "written": None, "expect": "admit_equals_human",
                      "note": "全唐文新册放行抽查（qtw-new v0.2.0，人审整页默认对）：不放行，或放行字＝金标"})
(Q / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")
# QTW 形近字线 11-30 回填（两路盲判一致才写 AI 级事件，rev 1934494）；其余拿不准的留 Sheldon
QTW = {"031:40:3:16": ("匕", "AI 事件已写：七→匕"), "046:83:4:20a": ("千", "AI 事件已写：干→千"),
       "046:146:5:22": ("忘", "QTW 复核：图就是「忘」，机器字对，属抽查误点"), "046:111:1:1": ("忘", "QTW 复核：图就是「忘」，机器字对，属抽查误点"),
       "031:43:8:2": (None, "QTW 拿不准，留 Sheldon"), "046:139:3:11": (None, "QTW 拿不准（民／氏），留 Sheldon"), "046:87:1:7": (None, "QTW 拿不准（一／二），留 Sheldon")}
bad = [json.loads(l) for l in (Q / "bad_flags.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
for b in bad:
    unadm = b["channel"] in ("review", REV)
    b["channel"] = REV if unadm else b["channel"]
    b["kind"] = "audit_unadmitted_top1" if unadm else "audit_admitted_wrong"
    b["vol"] = b["key"].split(":")[0]
    if b["key"] in QTW:
        b["qtw_char"], b["qtw_status"] = QTW[b["key"]]
    if b.get("qtw_char") == b["machine_char"]:
        cases.append({"book": "995ejelvk0", "vol": b["vol"], "cell": b["key"], "u": None, "category": "wrong_admit_audit", "channel": b["channel"],
                      "human": b["qtw_char"], "written": None, "expect": "admit_equals_human",
                      "note": "抽查误点，QTW 复核机器字对（AI 级，非人裁）：不放行或放行字＝忘"})
        continue
    c = {"book": "995ejelvk0", "vol": b["vol"], "cell": b["key"], "u": None, "category": "audit_bad_char", "channel": b["channel"],
         "human": None, "written": b["machine_char"], "expect": "not_admit_or_char_ne_written",
         "note": "全唐文新册放行抽查点错（无正字）：不放行，或放行字≠机器错字"}
    if not unadm:
        c["known_exception"] = KNOWN
        if b.get("qtw_char"):
            c["qtw_char"] = b["qtw_char"]
    cases.append(c)
(Q / "bad_flags.jsonl").write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in bad), encoding="utf-8")
(D / "gate-cases" / "qtw-newvol-audit.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
print(len(cases), sum(1 for c in cases if c["category"] == "audit_bad_char"), sum(1 for c in cases if c.get("known_exception")))
