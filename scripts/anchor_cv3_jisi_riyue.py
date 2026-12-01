"""CV3：char-groups/gold/jisi、riyue 里只有 u 的史記看图金标补稳定锚（2026-12-01，CV0 要求，做法同 #239）。

按 book-text 现行 char.json 用 u 找到那一格，从 cord.json 取格框与页图 sha256，写进每行的 `anchor`。
已有 anchor 的行不动；`char` 一个不改。核对：u 在该册找得到、且现行格号＝标注时的格号才挂框；
格号变了照样按 u 挂（u 是身份），另记 `cell_now`；u 找不到记 status=stale。
现行文本那一格的字记在 anchor.text_char（这两组是文意格，文本字与金标字可以不同，不据此判 stale）。

用法：python scripts/anchor_cv3_jisi_riyue.py --book-text <book-text 检出>
"""
import argparse, collections, json, subprocess
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); a = ap.parse_args()
BT = Path(a.book_text) / "Book/w/s/u/988g3f0wsu/default"
ROOT = Path(__file__).resolve().parent.parent / "char-groups/gold"
rev = subprocess.run(["git", "-C", a.book_text, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
cache = {}


def vol(n):
    if n not in cache:
        ch = json.loads((BT / f"{n:02d}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{n:02d}.cord.json").read_text(encoding="utf-8"))
        byu = {c["u"]: (p["page"], c) for p in ch["pages"] for col in p["columns"] for c in col["cells"] if "u" in c}
        box = {(p["page"], x["a"]): x["box"] for p in co["pages"] for x in p.get("cells", [])}
        img = {p["page"]: p["image"] for p in co["pages"]}
        cache[n] = (byu, box, img, ch.get("version"))
    return cache[n]


st = collections.Counter()
for g in ("jisi", "riyue"):
    f = ROOT / g / "items.jsonl"; out = []
    for line in f.read_text(encoding="utf-8").splitlines():
        it = json.loads(line)
        if it.get("book") != "988g3f0wsu" or it.get("anchor") or it.get("u") is None:
            out.append(it); st[g, "不动"] += 1; continue
        n = int(it["vol"]); byu, box, img, ver = vol(n)
        hit = byu.get(it["u"])
        if hit is None:
            it["status"] = "stale"; it.setdefault("history", []).append({"ts": "2026-12-01", "change": "未能补锚", "why": "现行 char.json 该册无此 u"})
            out.append(it); st[g, "stale"] += 1; continue
        page, c = hit; key = it["cell"].split(":", 1)[1]
        an = {"book": it["book"], "vol": n, "u": it["u"], "page": page, "cell_key_at_labeling": key,
              "page_image_sha256": img[page]["sha256"], "page_image_size": [img[page]["width"], img[page]["height"]],
              "bbox_xywh": box.get((page, c["a"])), "char_json_version": ver, "book_text_rev": rev, "text_char": c.get("c")}
        if c["a"] != key:
            an["cell_now"] = c["a"]; st[g, "格号变了"] += 1
        if an["bbox_xywh"] is None:
            st[g, "无框"] += 1
        it["anchor"] = an; it.setdefault("label_origin", "human"); it.setdefault("status", "active")
        it.setdefault("history", []).append({"ts": "2026-12-01", "change": "补锚 u／框／页图 sha", "why": "CV0 要求按 11-29 规矩补稳定锚"})
        out.append(it); st[g, "补锚"] += 1
        st[g, "文本字＝金标字" if c.get("c") == it["char"] else "文本字≠金标字"] += 1
    f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
print(dict(st))
