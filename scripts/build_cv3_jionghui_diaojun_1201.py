"""CV3：全唐文 迥迴 14 格、釣鈞 4 格人裁入 char-groups/gold（2026-12-01）。

来源：Q4 组内判别器在 nearform-qtw 上与 gold 不一致的格，出 near_pair 标注页，Sheldon 2026-12-01 逐格点完。
原始点选在各组 `source-1201/decisions.json`（v：a＝对里第一个字、b＝第二个、neither＝都不是，pick＝他填的字）。
锚：按标注时格号在 book-text 现行 char.json 里找到那一格取 u，从 cord.json 取格框与页图 sha256
（文本那一格的字须在本组的字里，否则不挂、记 stale）。

用法：python scripts/build_cv3_jionghui_diaojun_1201.py --book-text <book-text 检出>
"""
import argparse, datetime, json, subprocess
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("--book-text", required=True); a = ap.parse_args()
BOOK = "995ejelvk0"
BT = Path(a.book_text) / "Book/v/k/0" / BOOK / "default"
ROOT = Path(__file__).resolve().parent.parent
rev = subprocess.run(["git", "-C", a.book_text, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
NF = {}
for line in (ROOT / "glyph-match/nearform-qtw/items.jsonl").read_text(encoding="utf-8").splitlines():
    it = json.loads(line); NF[it["pair"], it["id"]] = it
GROUPS = {"jionghui": ("迥迴", "迥", "迴", "迥迴𮞉逈廻"), "diaojun": ("釣鈞", "釣", "鈞", "釣鈞鈎")}
cache = {}


def vol(v):
    if v not in cache:
        ch = json.loads((BT / f"{v}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{v}.cord.json").read_text(encoding="utf-8"))
        cells = {c["a"]: c for p in ch["pages"] for col in p["columns"] for c in col["cells"]}
        box = {x["a"]: x["box"] for p in co["pages"] for x in p.get("cells", [])}
        img = {p["page"]: p["image"] for p in co["pages"]}
        cache[v] = (cells, box, img, ch.get("version"))
    return cache[v]


for g, (pair, ca, cb, ok) in GROUPS.items():
    d = ROOT / "char-groups/gold" / g; out = []
    for dec in json.loads((d / "source-1201/decisions.json").read_text(encoding="utf-8")):
        _, v, key = dec["id"].split(":", 2); page = int(key.split(":")[0])
        char = {"a": ca, "b": cb}.get(dec["v"]) or (dec.get("pick") or None if dec["v"] == "neither" else None)
        nf = NF[pair, f"{v}:{key}"]; cells, box, img, ver = vol(v); c = cells.get(key)
        it = {"book": BOOK, "vol": v, "u": None, "cell": f"{v}:{key}", "char": char, "group": g, "pair": pair,
              "src": "human", "label_origin": "human", "status": "active" if char else "uncertain",
              "by": "Sheldon（CV3 near_pair 标注页逐格点选，看图只按刻形）", "at": "2026-12-01",
              "labeled_at": datetime.datetime.fromtimestamp(dec["t"] / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "verdict": dec["v"], "stratum": "Q4 判别器与 nearform gold 不一致的格", "stratum_weight": None,
              "silver": nf["gold"], "silver_src": "nearform-qtw:" + nf["label_src"], "split": nf.get("split"), "version": "v1"}
        if c is not None and c.get("c") in ok and "u" in c:
            it["u"] = c["u"]; it["u_src"] = "book-text char.json"
            it["anchor"] = {"book": BOOK, "vol": v, "u": c["u"], "page": page, "cell_key_at_labeling": key,
                            "page_image_sha256": img[page]["sha256"], "page_image_size": [img[page]["width"], img[page]["height"]],
                            "bbox_xywh": box.get(key), "char_json_version": ver, "book_text_rev": rev, "text_char": c.get("c")}
        else:
            it["status"] = "stale"
        out.append(it)
    out.sort(key=lambda x: [int(t) if t.isdigit() else t for t in x["cell"].split(":")])
    (d / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
    print(g, len(out), {s: sum(x["status"] == s for x in out) for s in ("active", "uncertain", "stale")},
          "文本字≠人裁:", [(x["cell"], x["anchor"]["text_char"], x["char"]) for x in out if x.get("anchor") and x["anchor"]["text_char"] != x["char"]])
