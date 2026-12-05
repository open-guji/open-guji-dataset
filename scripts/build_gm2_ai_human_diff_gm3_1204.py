"""GM2：收 GM3「AI 判字对人裁不同」72 格候选表（2026-12-04）→ human-review/ai-human-diff-gm3-1204/v1。

源表 source/AI与人裁不同-72格.tsv 只有 u、旧格号、AI 字、人裁字，没有真值。GM2 12-05 按 u 在 book-text 现行 char.json／cord.json 补
页号、bbox（页图左上原点像素 xywh）、页图 sha256，下载页图（blob.open-guji.com/sha256/..）裁格放大后逐格看图定真值，写在下面 TRUTH。
真值是 AI（GM2 会话）看图所得，label_origin=ai，不是人金标；kind 见 README。
用法：python scripts/build_gm2_ai_human_diff_gm3_1204.py --book-text <book-text 检出> --out human-review/ai-human-diff-gm3-1204/v1
"""
import argparse, csv, json, subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--book-text", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
BT = Path(a.book_text) / "Book"
BOOK = {"全唐文": ("v/k/0/995ejelvk0", 3, "995ejelvk0", "qtw"), "史記": ("w/s/u/988g3f0wsu", 2, "988g3f0wsu", "shiji-wyg"),
        "殿本": ("g/z/k/96mid1ogzk", 2, "96mid1ogzk", "siku")}

# kind: exact 图上就是这个字；variant_form 同一个字的不同刻形，char 记人裁刻形、equivalents 是 AI 记的正字（人裁与 AI 不算互斥）；
#       context 图上三形（已巳己）分不开，按文意定；uncertain 看图定不了（expected.char 空，给 candidates，评测跳过）
# (char, kind, conf, note, equivalents)   key=(书, 册, u)
T = {}
def t(book, vol, u, ch, kind, conf, note="", eq=None): T[(book, vol, u)] = (ch, kind, conf, note, eq or [])
# 史記
t("史記", 3, 31244, "湯", "exact", "high", "AI 蕩错")
t("史記", 7, 9627, "戌", "exact", "high", "庚戌；AI 戍错")
t("史記", 8, 1883, "戌", "exact", "high", "戊戌；AI 戍错")
t("史記", 8, 19154, "傅", "exact", "high", "傅說；AI 𫝊错")
t("史記", 15, 5155, "大", "exact", "high", "大廟；图无点，AI 太错")
t("史記", 24, 10690, "寳", "variant_form", "low", "寶/寳 图上缺口小、难分，按人裁刻形", ["寶"])
t("史記", 27, 15883, "眀", "variant_form", "low", "左旁内两横像目，按人裁刻形", ["明"])
t("史記", 34, 16957, "眞", "variant_form", "medium", "眞/真", ["真"])
t("史記", 35, 3569, "垂", "exact", "medium", "图残；上下文「臨堂邊垂恐墮墜」，人裁垂对，AI 士错")
t("史記", 35, 3597, "不", "exact", "medium", "图残；「不騎衡」，AI 朕错")
t("史記", 35, 3623, "行", "exact", "medium", "图残；「木行馬」，AI 守错")
t("史記", 41, 13574, "巴", "exact", "high", "巴寡婦清；AI 巳错")
# 全唐文
for u, v in ((2275, 1), (3067, 1), (9173, 2)):
    t("全唐文", v, u, "栁", "variant_form", "medium", "栁/柳 同字异形，人记刻形", ["柳"])
t("全唐文", 6, 23929, "宫", "exact", "high", "图是宮；AI 官错")
t("全唐文", 6, 29539, "誔", "variant_form", "medium", "誕的异形", ["誕"])
for u, v in ((19653, 17), (5570, 21), (724, 22), (7535, 24), (4259, 25), (18779, 25), (19571, 27)):
    t("全唐文", v, u, "已", "context", "medium", "已巳己三形同刻图上分不开，按文意定已（句中虚词）；AI 记巳按文意错")
t("全唐文", 17, 19823, "謩", "exact", "medium", "謩（謨）；AI 暮错")
t("全唐文", 17, 24386, None, "uncertain", "low", "頥/頤 图上左旁难辨", ["頥", "頤"])
t("全唐文", 18, 1589, "𦲷", "variant_form", "medium", "蒞的异形", ["蒞"])
t("全唐文", 18, 5802, "裦", "variant_form", "medium", "褒的异形，AI 褎", ["褎"])
t("全唐文", 19, 2203, "𦫵", "variant_form", "medium", "升的异形", ["升"])
t("全唐文", 19, 2285, "畧", "exact", "high", "經畧使；AI 暑错")
t("全唐文", 19, 21998, "搉", "exact", "high", "搉（榷）；AI 摧错")
t("全唐文", 19, 23645, "𬋖", "variant_form", "low", "AI 爇；图为艹＋埶＋火一类，异形归属待核", ["爇"])
t("全唐文", 20, 2843, "嗚", "exact", "high", "嗚呼；AI 鳴错")
t("全唐文", 20, 23364, "𠎝", "variant_form", "medium", "億的异形", ["億"])
t("全唐文", 20, 23438, None, "uncertain", "low", "𥫃/蟻 左旁图上难辨", ["𥫃", "蟻"])
t("全唐文", 21, 14646, "淩", "exact", "high", "冫＋夌；AI 浚错")
t("全唐文", 21, 18869, "點", "variant_form", "medium", "图上黑＋占，AI 點对；人记 㸃 是异形码", ["㸃"])
for u, v in ((4254, 25), (16723, 26), (6161, 27), (4188, 28)):
    t("全唐文", v, u, "䜿", "variant_form", "medium", "豎的异形，人记刻形", ["豎"])
t("全唐文", 26, 20257, "㧞", "variant_form", "medium", "拔的异形", ["拔"])
t("全唐文", 27, 24267, "𦮇", "variant_form", "medium", "葉的异形", ["葉"])
t("全唐文", 28, 10122, "𨙸", "variant_form", "medium", "郊的异形", ["郊"])
for u, v in ((32175, 40), (24363, 47), (3271, 50), (14115, 52)):
    t("全唐文", v, u, "龯", "variant_form", "medium", "图读作鉞（黃鉞／斧鉞），人记 龯 是刻形码；龯是否即鉞的异形码未核", ["鉞"])
for u, v in ((29646, 42), (7462, 56), (31139, 56)):
    t("全唐文", v, u, "𤓰", "variant_form", "medium", "瓜的异形", ["瓜"])
for u, v in ((3855, 56), (4286, 56), (4257, 57), (4448, 57)):
    t("全唐文", v, u, "𢞛", "variant_form", "medium", "惸的异形", ["惸"])
# 殿本
t("殿本", 1, 9384, "天", "exact", "high", "AI 对，人裁 大错")
t("殿本", 1, 11510, None, "uncertain", "low", "图上是谷形，既不像咨也不像容；留待人看", ["咨", "容"])
t("殿本", 1, 11589, "馤", "exact", "medium", "馣馤（香气），AI 对，人裁 覩错")
t("殿本", 1, 13658, "經", "exact", "high", "夹注格；AI 筵错")
t("殿本", 1, 13672, "衛", "exact", "high", "夹注格；AI 大错")
t("殿本", 1, 13674, "大", "exact", "high", "夹注格；AI 武错")
t("殿本", 1, 13887, "事", "exact", "high", "夹注格；AI 忠错")
t("殿本", 1, 13891, "勇", "exact", "high", "夹注格；AI 碩错")
t("殿本", 1, 13892, "公", "exact", "high", "夹注格；AI 額错")
t("殿本", 1, 19080, "朱", "exact", "medium", "图上无宀头，AI 朱；人裁宋是按文意改，图不支持；文意疑宋，留 note")
t("殿本", 2, 24711, "二", "exact", "high", "两横；AI 一错")
t("殿本", 48, 14039, "飮", "variant_form", "low", "飲/飮 图上难分；现文是餘，两家都说不是餘", ["飲"])
t("殿本", 60, 17764, "于", "exact", "high", "AI 子错")
t("殿本", 82, 10641, "吕", "variant_form", "medium", "呂/吕", ["呂"])
t("殿本", 92, 7928, "太", "exact", "high", "太抵；AI 大错")
t("殿本", 95, 11514, "太", "exact", "high", "太抵；AI 大错")

cache = {}
def vol(b, v):
    if (b, v) not in cache:
        d, w, _, _ = BOOK[b]
        p = BT / d / "default" / f"{int(v):0{w}d}"
        ch = json.loads(Path(str(p) + ".char.json").read_text(encoding="utf-8"))
        co = json.loads(Path(str(p) + ".cord.json").read_text(encoding="utf-8"))
        flat = [x for pg in ch["pages"] for c in pg["columns"] for x in c["cells"]]
        boxes, imgs = {}, {}
        for pg in co["pages"]:
            imgs[pg["page"]] = pg["image"]
            for x in pg.get("cells", []):
                boxes[x["a"]] = x["box"]
        cache[(b, v)] = (flat, boxes, imgs)
    return cache[(b, v)]

rows = list(csv.DictReader((out / "source/AI与人裁不同-72格.tsv").open(encoding="utf-8"), delimiter="\t"))
items = []
for r in rows:
    b, v, u = r["book"], int(r["vol"]), int(r["u"])
    _, w, bid, ws = BOOK[b]
    flat, boxes, imgs = vol(b, v)
    page = int(r["cell"].split(":")[1])
    hit = [i for i, x in enumerate(flat) if x.get("u") == u]
    it = {"id": f"{ws}:vol{v:0{w}d}:u{u}", "label_origin": "ai", "labeler": "GM2 会话看放大格图（2026-12-05）；候选表 GM3 12-04",
          "batch": "ai-human-diff-gm3-1204", "ts": "2026-12-05",
          "input": {"ai_char": r["ai"], "human_char": r["human"], "ai_batch": r["ai_batch"], "pending_reason": r["pending_reason"],
                    "human_ts": r["human_ts"]}}
    if not hit:
        it.update(status="stale", note="book-text 现行 char.json 里已无这个 u（格被重切、u 已换），待重键；不进评测",
                  anchor={"book": bid, "vol": f"{v:0{w}d}", "u": u, "cell_key_at_labeling": r["cell"]})
        items.append(it); continue
    i = hit[0]; x = flat[i]; key = x["a"]; im = imgs.get(page, {})
    ch, kind, conf, note, eq = T[(b, v, u)]
    it["status"] = "uncertain" if kind == "uncertain" else "active"
    it["expected"] = {"char": ch, "kind": kind, "confidence": conf}
    if eq:
        it["expected"]["candidates" if kind == "uncertain" else "equivalents"] = eq
    it["note"] = note
    it["anchor"] = {"book": bid, "vol": f"{v:0{w}d}", "u": u, "page": page, "space": "page_image_px@top-left",
                    "bbox_xywh": boxes.get(key), "page_image_sha256": im.get("sha256"),
                    "page_image_size": [im.get("width"), im.get("height")], "cell_key_at_labeling": r["cell"],
                    "cell_key_now": key}
    before = "".join(y.get("c", "") for y in flat[max(0, i - 6):i]); after = "".join(y.get("c", "") for y in flat[i + 1:i + 7])
    it["input"]["context_book_text"] = f"{before}□{after}"
    it["input"]["book_text_char"] = x.get("c")
    items.append(it)
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=a.book_text, capture_output=True, text=True).stdout.strip()
st, kd = {}, {}
for it in items:
    st[it["status"]] = st.get(it["status"], 0) + 1
    if it.get("expected"): kd[it["expected"]["kind"]] = kd.get(it["expected"]["kind"], 0) + 1
bkc = {}
for it in items: bkc[it["anchor"]["book"]] = bkc.get(it["anchor"]["book"], 0) + 1
differ = [it["id"] for it in items if it.get("expected", {}).get("char") and it["input"].get("book_text_char") not in (it["expected"]["char"], *it["expected"].get("equivalents", []))]
meta = {"name": "human-review/ai-human-diff-gm3-1204", "version": "1.0.0", "schema_version": 1, "created": "2026-12-05",
        "description": "中心库 events 里 AI 判字与人裁不同的 72 格（GM3 12-04 候选），GM2 补 u＋页图 bbox＋页图 sha 并看图定真值；归一批次 22 格已剔除",
        "total_samples": len(items), "sample_unit": "字格", "status_counts": st, "kind_counts": kd, "books": bkc,
        "label_origin": "ai", "labeler": "GM2 会话看图（候选 GM3）", "date": "2026-12-05", "book_text_commit": head,
        "gold_differs_from_book_text": differ,
        "build_command": "python scripts/build_gm2_ai_human_diff_gm3_1204.py --book-text <book-text 检出> --out human-review/ai-human-diff-gm3-1204/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: meta[k] for k in ("total_samples", "status_counts", "kind_counts", "books", "gold_differs_from_book_text")}, ensure_ascii=False))
