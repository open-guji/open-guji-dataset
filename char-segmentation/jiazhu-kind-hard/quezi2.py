import json, re, sys
from pathlib import Path
from collections import Counter
NUM = "一二三四五六七八九十百千數数兩两廿卅"
tot = Counter(); rows = []
for root in sys.argv[1:]:
    root = Path(root)
    for sf in sorted((root / "seed_admit").glob("p*.json")):
        pg = int(sf.stem[1:]); rf = root / "row_segment" / sf.name
        if not rf.exists(): continue
        rd = json.loads(rf.read_text()); rd = rd.get("cells", rd)
        sd = json.loads(sf.read_text())["seed_admit"]
        chars = {(col["col"], c["slot"], c.get("sub")): (c.get("char") or "?")[:1] for col in sd.get("columns", []) for c in col.get("chars") or []}
        cols = sorted(rd["columns"], key=lambda c: c["col"])
        flat = []  # 跨列连起来的阅读序 (col, slot, sub, kind, char)
        for c in cols:
            run = []
            def flush():
                flat.extend([x for x in run if x[2] == "a"] + [x for x in run if x[2] == "b"]); run.clear()
            for x in c["cells"]:
                if x["kind"] == "blank": continue
                t = (c["col"], x["slot"], x.get("sub"), x["kind"], chars.get((c["col"], x["slot"], x.get("sub")), "?"))
                if x["kind"].startswith("jiazhu"): run.append(t)
                else: flush(); flat.append(t)
            flush()
        s = "".join(t[4] for t in flat)
        for m in re.finditer(f"[闕阙][{NUM}?]{{1,4}}[字行?]", s):
            if not re.search(f"[{NUM}]", m.group()) and not m.group().endswith(("字","行")): continue
            cs = flat[m.start():m.end()]
            big = sum(t[3] == "char" for t in cs)
            t = "全小注" if big == 0 else "全正文" if big == len(cs) else "混"
            tot[t] += 1
            if t != "全小注": rows.append((root.name, pg, m.group(), [f"{a}:{b}{c or ''}:{k[:6]}" for a, b, c, k, _ in cs], s[max(0, m.start()-4):m.end()+4]))
        # 小注里孤零零的 闕（后面不是数字）与正文大字 闕 后紧跟小注
        for i, t in enumerate(flat):
            if t[4] in "闕阙":
                nxt = flat[i+1] if i + 1 < len(flat) else None
                tot[("闕@" + ("小注" if t[3] != "char" else "正文"), "后:" + (("小注" if nxt[3] != "char" else "正文") if nxt else "无"))] += 1
print(dict(tot))
for r in rows: print(*r)
