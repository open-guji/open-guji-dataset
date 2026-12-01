"""第三轮人审（rev4，276 格，训练册）并进 open-guji-dataset char-segmentation/cut-foreign（0.3.0，split=train）。"""
import json, hashlib, glob
from pathlib import Path
from PIL import Image
from collections import Counter
DS = Path("/home/user/open-guji-dataset/char-segmentation/cut-foreign")
BOOK = {"sj10": ("shiji", "988g3f0wsu", "10"), "sj11": ("shiji", "988g3f0wsu", "11"), "sj25": ("shiji", "988g3f0wsu", "25"),
        "qtw039": ("qtw", "995ejelvk0", "039"), "qtw050": ("qtw", "995ejelvk0", "050"), "qtw054": ("qtw", "995ejelvk0", "054"),
        "mbj2": ("mbj", "98y6h42f41", "2"), "mj2": ("maijing", "99k3i35yww", "2"), "hs01": ("hanshu", "988g89tszv", "01")}
R = Path("/home/user/work/suspect/rev4")
lab = {}
for f in glob.glob(str(R / "db/review_colcheck/i_*.json")):
    d = json.load(open(f)); lab[d["cell"]] = d["label"]
meta = [json.loads(x) for x in open(R / "meta.jsonl")]
old = [json.loads(l) for l in open(DS / "items.jsonl")]
assert all(r["round"] in (1, 2) for r in old), "已并过，别重跑"
have = {r["key"] for r in old}; new = []; sha_c = {}
for m in meta:
    book, bid, vol = BOOK[m["src"]]
    if m["img"] not in sha_c:
        sha_c[m["img"]] = (hashlib.sha256(Path(m["img"]).read_bytes()).hexdigest(), Image.open(m["img"]).size)
    sha, (W, H) = sha_c[m["img"]]
    x0, y0, x1, y1 = m["box"]
    key = f"{book}:{vol}:{m['page']}:{m['col']}:{m['slot']}{m['sub'] or ''}"
    assert key not in have, key
    v = lab[m["id"]]; assert v in ("ok", "bad"), (key, v)
    new.append({"key": key, "book": book, "book_id": bid, "vol": vol, "page": m["page"], "col": m["col"], "slot": m["slot"], "sub": m["sub"],
                "page_sha256": sha, "img_wh": [W, H], "bbox_page": [W - x1, y0, W - 1 - x0, y1 - 1],
                "label": v, "major": v == "bad", "stratum": m["why"], "stratum_pop": m["stratum_pop"], "split": "train", "round": 3,
                "score_at_build": {"nb": round(m["nb"], 4), "out": round(m["out"], 4), "hl_rows": m["hl"], "align_op": m["aop"],
                                   "cellq_m8s1": dict(zip(("foreign", "trunc", "merge", "split"), m["a"])),
                                   "cellq_v1": dict(zip(("foreign", "trunc", "merge", "split"), m["b"]))}})
with open(DS / "items.jsonl", "w") as fo:
    for r in old + new: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
cnt = {}
for r in old + new:
    d = cnt.setdefault(f"round{r['round']}", {}).setdefault(r["book"], {}).setdefault(r["stratum"], {}); d[r["label"]] = d.get(r["label"], 0) + 1
json.dump(cnt, open(DS / "counts.json", "w"), ensure_ascii=False, indent=1)
print(len(old), len(new), Counter((r["round"], r["split"], str(r["major"])) for r in old + new))
T = {}
for r in new: T.setdefault(r["stratum"], Counter())[r["label"]] += 1
print({k: dict(v) for k, v in T.items()}); print(Counter((r["book"], r["vol"]) for r in new))
