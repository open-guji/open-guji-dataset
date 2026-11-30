"""CV4 名下 Sheldon 标注页金标补存 → decide-bench/human-gold-1130/v1（2026-11-30，CV0 要求标注结果都进 dataset）。

三批（源件都在 <out>/source/）：
  A 殿本终审试点 44 格（Sheldon 11-03 定字，tsv 用旧格号）
  B 殿本终审只读文意试点 v2 的 25 格看图页（labels2，Sheldon 11-03 标完 25/25）
  C 全唐文嗚 pilot（11-28）15 格里没进 char-groups/gold/wu 的 13 格（无 u 账，按包取框）

殿本：旧格号（页:列:格）按 book-text 现行 char.json 换成 u，框取 cord.json 的格框，页图 sha256 取 cord 页图；
      用整理本字／看图版字／文意版字／金标字核对现文那格的字，对不上记 status=stale。
全唐文：从册包（guji products pack fetch，--packs 目录）cell_shrink 取 bbox_page（raw_page_px@top-right），
        页图 sha256 取包里 _raw_index.json（与 char-groups/gold 的 content_sha 同源）。

用法：python scripts/build_cv4_human_gold_1130.py --book-text <book-text> --packs <册包根> --out decide-bench/human-gold-1130/v1
"""
import argparse
import datetime
import glob
import json
import subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--book-text", required=True)
ap.add_argument("--packs", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--wu-gold", default=str(Path(__file__).resolve().parent.parent / "char-groups/gold/wu/items.jsonl"))
a = ap.parse_args()
out = Path(a.out)
src = out / "source"
BT = Path(a.book_text) / "Book/g/z/k/96mid1ogzk/default"


def iso_ms(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


cache = {}


def siku_vol(v):
    if v not in cache:
        n = int(v[3:])
        ch = json.loads((BT / f"{n:03d}.char.json").read_text(encoding="utf-8"))
        co = json.loads((BT / f"{n:03d}.cord.json").read_text(encoding="utf-8"))
        flat = [x for p in ch["pages"] for c in p["columns"] for x in c["cells"]]
        boxes, imgs = {}, {}
        for p in co["pages"]:
            imgs[p["page"]] = p["image"]
            for x in p.get("cells", []):
                boxes[x["a"]] = x["box"]
        cache[v] = ({x["a"]: i for i, x in enumerate(flat)}, flat, boxes, imgs)
    return cache[v]


CTX = {}
try:
    for c in json.loads((src / "v2-cells.json").read_text(encoding="utf-8")):
        CTX[c["id"]] = (c["left"], c["right"])
    for c in json.loads((src / "pilot60-input.json").read_text(encoding="utf-8")):
        CTX.setdefault(c["cell"], (c["left"], c["right"]))
except FileNotFoundError:
    pass


def ctx_score(flat, i, left, right):
    """当时记下的前后文与现文第 i 格前后的相符字数（取最后／最前 8 字，当时没定的字记成 □ 或 〇 算对上）。"""
    b0, a0 = left[-8:], right[:8]
    before = "".join(y.get("c", "") for y in flat[max(0, i - 8):i])
    after = "".join(y.get("c", "") for y in flat[i + 1:i + 9])
    sb = sum(p in (q, "□", "〇") for p, q in zip(b0[::-1], before[::-1]))
    sa = sum(p in (q, "□", "〇") for p, q in zip(a0, after))
    # 页首／页尾当时的窗口不足 8 字：要求可比的字全部（至多 6 个）对上；返回「差几字」的反面，满足时 ≥6
    need_b, need_a = min(6, len(b0)), min(6, len(a0))
    return 6 if (sb >= need_b and sa >= need_a and (need_b + need_a) >= 3) else min(sb, sa)


def siku_item(key, gold, known, base):
    """key 形如 vol12:137:2:4；gold 是金标字（None＝没定字）；known 是当时各方给过的字（核对现文是不是同一格）。
    有当时上下文的按上下文核（相符 ≥6/8，并在本页前后 ±3 格内找偏移）；没有的只能按字核。"""
    v, k = key.split(":", 1)
    idx, flat, boxes, imgs = siku_vol(v)
    page = int(k.split(":")[0])
    it = dict(base)
    it["expected"] = {"char": gold}
    it["input"] = dict(base.get("input", {}))
    kn = {c for c in known if c}
    i = idx.get(k)
    status, note = "ok", None
    if key in CTX:
        left, right = CTX[key]
        cand = [j for j in ([i] if i is not None else []) + [i + d if i is not None else None for d in (1, -1, 2, -2, 3, -3)]
                if j is not None and 0 <= j < len(flat)]
        cand += [j for j, y in enumerate(flat) if y["a"].split(":")[0] == str(page) and j not in cand]   # 页内再扫一遍
        # 本页内按上下文找（页内格号可能整体漂移）
        hit = None
        for j in cand:
            if ctx_score(flat, j, left, right) >= 6:
                hit = j
                break
        if hit is None and i is not None and flat[i].get("c") in kn:
            hit = i   # 上下文对不全（文本后来改过或夹注读序不同），但同格号现文字＝当时给的字，按格号认
            note = "当时上下文与现文不全相符（文本后来改过或夹注读序不同），但同格号现文字就是当时给的字，按格号认"
        elif hit is None:
            status, note = "stale", "当时上下文在现文该格附近对不上，待重键"
        else:
            if hit != i:
                status, note = "rekeyed", f"格号漂移：{key} → {flat[hit]['a']}（按当时上下文重键）"
            i = hit
        if status == "ok" and note:
            status = "ok_ctx_loose"
    else:
        if i is None:
            status, note = "stale", "book-text 现行 char.json 里找不到这个格号，待重键"
        elif kn and flat[i].get("c") not in kn:
            near = [j for j in (i + 1, i - 1, i + 2, i - 2) if 0 <= j < len(flat) and flat[j].get("c") in kn
                    and flat[j]["a"].split(":")[0] == str(page)]
            if len(near) == 1 and flat[i].get("c") not in kn:
                note = (f"现文该格是「{flat[i].get('c')}」，不在当时各方给的字 {''.join(sorted(kn))} 里；"
                        f"相邻格 {flat[near[0]]['a']}「{flat[near[0]]['c']}」是；没有当时上下文可核，只能猜是格号漂移，待人看图")
                status = "needs_check"
                i = near[0]
            else:
                status, note = "stale", f"现文该格是「{flat[i].get('c')}」，不在当时各方给的字里，待重键"
    if i is None:
        it["id"] = f"siku:{key}"
        it["status"] = "stale"
        it["note"] = note
        it["anchor"] = {"book": "96mid1ogzk", "vol": v, "cell_key_at_labeling": key}
        return it
    x = flat[i]
    ck = x["a"]
    W = (imgs.get(page) or {}).get("width")
    bx = boxes.get(ck)
    it["id"] = f"siku:{v}:u{x.get('u')}"
    anc = {"book": "96mid1ogzk", "vol": v, "u": x.get("u"), "page": page, "cell_key_at_labeling": key, "cell_key_now": ck,
           "page_image_sha256": (imgs.get(page) or {}).get("sha256"), "page_image_size": [W, (imgs.get(page) or {}).get("height")]}
    if bx and W:
        anc["space"] = "raw_page_px@top-right"
        anc["bbox"] = [W - (bx[0] + bx[2]), bx[1], W - bx[0], bx[1] + bx[3]]
        anc["bbox_note"] = "cord.json 格框（含四周余量，比 cell_shrink 框略大），x 从页右边量；top-left xywh 原值见 bbox_xywh_top_left"
        anc["bbox_xywh_top_left"] = bx
    it["anchor"] = anc
    it["input"]["book_text_char"] = x.get("c")
    it["input"]["context_book_text"] = ("".join(y.get("c", "") for y in flat[max(0, i - 8):i]) + "□"
                                        + "".join(y.get("c", "") for y in flat[i + 1:i + 9]))
    if status == "ok_ctx_loose":
        it["note"] = note
    elif status != "ok":
        it["status"] = status
        it["note"] = note
    return it


PACKS = json.loads((src / "qtw-packs.json").read_text(encoding="utf-8"))
items = []
# ---- A 终审试点殿本 44 格 ----
for ln in (src / "终审试点殿本44格-金标-sheldon-2026-11-03.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    f = ln.split("\t")
    key, pilot, grp, gold, ref, vis, visc, ctxc, ctxcc = f[:9]
    sent = gold == "送审"
    base = {"label_origin": "human", "labeler": "Sheldon（终审标注页，看图定字）", "labeled_at": "2026-11-03",
            "batch": "final-review-pilot-1103", "stratum": f"终审试点·{pilot}" + (f"·{grp}" if grp else ""),
            "status": "active",
            "input": {"ref_char": ref, "vis_char": vis, "vis_conf": visc.strip(), "ctx_char": ctxc, "ctx_conf": ctxcc.strip(), "group": grp or None}}
    it = siku_item(key, None if sent else gold, [ref, vis, ctxc] + ([] if sent else [gold]), base)
    if sent:
        it["status"] = it["status"] if it["status"] in ("stale", "needs_check") else "sent_to_review"
        it["note"] = "Sheldon 点「送审」＝不定字，留给后续人审；评测跳过"
    if len(f) > 9 and f[9].strip():
        it["note"] = (it.get("note", "") + " " + f[9].strip()).strip()
    items.append(it)
# ---- B 终审只读文意试点 v2 25 格 ----
sel = json.loads((src / "v2-sel.json").read_text(encoding="utf-8"))
for fp in sorted(glob.glob(str(src / "v2-labels2-25格/*.json"))):
    d = json.loads(Path(fp).read_text(encoding="utf-8"))
    sent = d["review"] or not d["pick"]
    base = {"label_origin": "human", "labeler": "Sheldon（终审只读文意试点 v2 看图页）", "labeled_at": iso_ms(d["at"]),
            "batch": "final-review-ctxonly-v2-1103", "stratum": f"文意v2·{d['pilot']}", "status": "active",
            "input": {"ref_char": d["ref"], "pilot_flags": sel.get(d["cell"]), "other": d["other"] or None}}
    it = siku_item(d["cell"], None if sent else d["pick"], [d["ref"], d["pick"]], base)
    if sent:
        it["status"] = it["status"] if it["status"] in ("stale", "needs_check") else "sent_to_review"
        it["note"] = "Sheldon 标「送审」（review=true、没选字）；评测跳过"
    if d["note"]:
        it["note"] = (it.get("note", "") + " " + d["note"]).strip()
    items.append(it)
# ---- C 全唐文嗚 pilot 13 格 ----
have = {json.loads(l)["cell"] for l in open(a.wu_gold, encoding="utf-8")}
raw = {}
bb = {}
for fp in sorted(glob.glob(str(src / "wu-pilot-1128-13格/*.json"))) + []:
    d = json.loads(Path(fp).read_text(encoding="utf-8"))
    cell = d["cell"]
    if cell in have:
        continue
    vol, page = cell.split(":")[:2]
    page = int(page)
    pk = Path(a.packs) / vol
    if vol not in bb:
        bb[vol] = {}
        for pf in (pk / "cell_shrink").glob("p*.json"):
            for c in json.loads(pf.read_text(encoding="utf-8"))["char_index"]["columns"]:
                for x in c["chars"]:
                    bb[vol][x["id"]] = x["bbox_page"]
        raw[vol] = json.loads((pk / "_raw_index.json").read_text(encoding="utf-8"))
        raw[vol]["_pack"] = json.loads((pk / "_source.json").read_text(encoding="utf-8"))
    box = bb[vol].get(cell)
    img = raw[vol].get(f"{page}.png") or {}
    it = {"id": f"qtw:{cell}", "label_origin": "human", "labeler": "Sheldon（逐格定字·全唐文嗚 pilot，gold_sample 页，看图只按刻形）",
          "labeled_at": iso_ms(d["at"]), "batch": "wu-pilot-1128", "stratum": "嗚 pilot（机器银标＝嗚）",
          "status": "active" if box and img.get("sha256") else "stale",
          "input": {"ref_char": d.get("ref_char"), "silver_char": "嗚", "group": "wu"},
          "expected": {"char": d["pick"]},
          "anchor": {"book": "995ejelvk0", "vol": vol, "u": None, "page": page, "page_img": f"{page}.png",
                     "content_sha": img.get("sha256"), "space": "raw_page_px@top-right", "bbox": box,
                     "cell_at_cut": cell, "cut_pack": PACKS[vol]},
          "note": "全唐文没有 u 账，补 u 时按 cell_at_cut 回填；人裁与机器银标一致，增量信息小，存档为防 Artifact 丢失与补足锚"}
    items.append(it)
out.mkdir(parents=True, exist_ok=True)
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
st = {}
for it in items:
    k = (it["batch"], it["status"])
    st[f"{k[0]}:{k[1]}"] = st.get(f"{k[0]}:{k[1]}", 0) + 1
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=a.book_text, capture_output=True, text=True).stdout.strip()
packs = {v: PACKS[v] for v in sorted(bb)}
meta = {"name": "decide-bench/human-gold-1130", "version": "1.0.0", "schema_version": 1, "created": "2026-11-30",
        "description": "CV4 名下 Sheldon 标注页金标补存：殿本终审试点 44 格、终审只读文意 v2 25 格、全唐文嗚 pilot 13 格（未进 char-groups/gold/wu 的）",
        "total_samples": len(items), "sample_unit": "字格", "status_counts": st, "label_origin": "human", "labeler": "Sheldon",
        "date_range": "2026-11-03 ~ 2026-11-28", "book_text_commit": head, "qtw_packs": packs,
        "build_command": "python scripts/build_cv4_human_gold_1130.py --book-text <book-text> --packs <册包根> --out decide-bench/human-gold-1130/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"total": len(items), "status": st}, ensure_ascii=False))
