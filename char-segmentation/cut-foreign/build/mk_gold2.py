"""第二轮人审（rev3，84 格）并进 open-guji-dataset char-segmentation/cut-foreign（0.2.0）。"""
import json, hashlib
from pathlib import Path
from PIL import Image
from collections import Counter
DS = Path("/home/user/open-guji-dataset/char-segmentation/cut-foreign")
BOOK = {"maijing·1": ("maijing", "99k3i35yww", "1"), "maijing·2": ("maijing", "99k3i35yww", "2"), "mbj·1": ("mbj", "98y6h42f41", "1")}
lab = {d["key"]: d["label"] for d in json.load(open("rev3/labels.json"))}
meta = [json.loads(x) for x in open("rev3/meta.jsonl")]
old = [json.loads(l) for l in open(DS / "items.jsonl")]
assert all("round" not in r for r in old), "已并过，别重跑"
for r in old:
    r["round"] = 1
    # major＝按第二轮「只算大错」口径是不是错：第一轮判好的一定不是；第一轮带邻字档判错的算是；带框线／横线档判错的口径不同，待重审（null）
    r["major"] = False if r["label"] == "ok" else (True if r["stratum"] == "nb" else None)
have = {r["key"]: r for r in old}; new = []; sha_c = {}
for m in meta:
    book, bid, vol = BOOK[m["vname"]]
    if m["img"] not in sha_c:
        sha_c[m["img"]] = (hashlib.sha256(Path(m["img"]).read_bytes()).hexdigest(), Image.open(m["img"]).size)
    sha, (W, H) = sha_c[m["img"]]
    x0, y0, x1, y1 = m["box"]
    key = f"{book}:{vol}:{m['page']}:{m['col']}:{m['slot']}{m['sub'] or ''}"
    if key in have:                                   # 两轮都审过的同一格同一框：以第二轮为准，留第一轮的标签备查
        o = have[key]; assert o["bbox_page"] == [W - x1, y0, W - 1 - x0, y1 - 1], key
        o["label_round1"] = o["label"]; o["label"] = lab[m["key"]]; o["major"] = lab[m["key"]] == "bad"; o["round"] = 2; o["stratum_round2"] = m["why"]
        continue
    split = "blind" if int(hashlib.sha1(key.encode()).hexdigest(), 16) % 3 == 0 else "tune"
    new.append({"key": key, "book": book, "book_id": bid, "vol": vol, "page": m["page"], "col": m["col"], "slot": m["slot"], "sub": m["sub"],
                "page_sha256": sha, "img_wh": [W, H], "bbox_page": [W - x1, y0, W - 1 - x0, y1 - 1],
                "label": lab[m["key"]], "major": lab[m["key"]] == "bad", "stratum": m["why"], "split": split, "round": 2,
                "score_at_build": {"nb": round(m["nb"], 4), "out": round(m["out"], 4), "hl_rows": m["hl"],
                                   "cellq_m5": {"foreign": round(m["pf"], 3), "trunc": round(m["pt"], 3), "merge": round(m["pm"], 3), "split": round(m["ps"], 3)}}})
with open(DS / "items.jsonl", "w") as fo:
    for r in old + new: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
cnt = {}
for r in old + new:
    d = cnt.setdefault(f"round{r['round']}", {}).setdefault(r["book"], {}).setdefault(r["stratum"], {}); d[r["label"]] = d.get(r["label"], 0) + 1
json.dump(cnt, open(DS / "counts.json", "w"), ensure_ascii=False, indent=1)
print(len(old), len(new), Counter((r["round"], r["split"], str(r["major"])) for r in old + new))
