"""page-split 分片（12-22 CV0）：文渊阁整开影印图拆半叶的金标。
输入（CV0 扫描产物，ai-team 全书整理/二十四史/拆页中缝偏-汉书新唐书-CV0-1222/ 有存档）：
  --changes  已发布的新拆框 changes.json（{书/册: {页序: {kind, old, new}}}）
  --res      全书扫描 res.json（每半叶：拆线 split、版心 bx、上下框 gap）
  --tables   页表目录（<书id>_<册>.json，换前那一版）
用法：python scripts/build_page_split_1222.py --changes … --res … --tables … > page-split/items.jsonl"""
import argparse, json, random, glob
HUMAN = {  # 用户在版面金标补标页上点过、并在会话里说「中缝切错」的三页
    ("988g89tszv", "23", "0007c"): ("2026-12-22T19:53:31.992Z", "988g89tszv-23-6"),
    ("988g89tszv", "13", "0474c"): ("2026-12-22T19:53:03.007Z", "988g89tszv-13-2"),
    ("988g2xjmdl", "12", "0442a"): ("2026-12-22T19:54:30.103Z", "988g2xjmdl-12-164"),
}
ART = "https://claude.ai/artifact/MMeh6msDf6uhxczYEYmB9H"
DJVU = {"0249": "47ce425ef9359bf69eac5b85eb7c0cae4e2b08a78cd91ae294cdfcaea9d91d5a",
        "0250": "b494d67d7e1397642e41e7900c58c0a1dd2380b658d2bb74cad7beb3ee06a1e5",
        "0251": "f877d6b6c21bab7f680ae37d44647701ca5fd38af8afd7bf5daa7eac4d7528e5",
        "0272": "8c45a20605e7703739640edf070fb8065574591335e3cdd95de6d768d1938d0a",
        "0273": "332db331e31caaa210c183101045b6129cb85286d5f82500f70ef33889b762ce",
        "0274": "67cf372ea8fb5036beb32857b3c460117c5e75f6481c7076a08518395f83c857"}
def xyxy(c): return [c[0], c[1], c[0] + c[2], c[1] + c[3]]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--changes"); ap.add_argument("--res"); ap.add_argument("--tables")
    a = ap.parse_args()
    C = json.load(open(a.changes)); R = json.load(open(a.res))
    T = {}
    for f in glob.glob(f"{a.tables}/988g*_??.json"):
        t = json.load(open(f)); T[(t["book_id"], t["vol"])] = {p["seq"]: p for p in t["pages"]}
    rinfo = {(r["book"], r["vol"], r["seq"]): r for r in R}
    TS = "2026-12-22T21:30:00Z"
    out, used = [], set()
    def anchor(b, v, seq):
        p = T[(b, v)][seq]; sid = p["src"].split(":")[1]
        return {"book": b, "vol": v, "djvu": sid[:4] + ".djvu", "djvu_sha256": DJVU[sid[:4]], "djvu_page": int(sid[5:9]),
                "kai": "top" if seq[-1] in "ab" else "bottom", "space": "raw_page_px@top-left"}
    for bv, d in C.items():
        b, v = bv.split("/")
        done = set()
        for seq, c in d.items():
            if c["kind"] == "中缝":
                key = seq[:4] + ("ab" if seq[-1] in "ab" else "cd")
                if key in done: continue
                done.add(key)
                r_seq, l_seq = key[:4] + key[4], key[:4] + key[5]
                r = rinfo[(b, v, r_seq)]; cr, cl = d[r_seq], d[l_seq]
                hum = HUMAN.get((b, v, r_seq))
                used.update({(b, v, r_seq), (b, v, l_seq)})
                out.append({"id": f"split:{b}:{v}:{anchor(b, v, r_seq)['djvu_page']}:{anchor(b, v, r_seq)['kai']}",
                    "kind": "gutter_off", "anchor": anchor(b, v, r_seq),
                    "pages": {"right": {"seq": r_seq, "page": T[(b, v)][r_seq]["page"]}, "left": {"seq": l_seq, "page": T[(b, v)][l_seq]["page"]}},
                    "expected": {"gutter_lines_x": r["bx"], "split_x": cr["new"][0],
                                 "old_crop": {"right": xyxy(cr["old"]), "left": xyxy(cl["old"])},
                                 "new_crop": {"right": xyxy(cr["new"]), "left": xyxy(cl["new"])}},
                    "label_origin": "human" if hum else "ai",
                    **({"source": {"artifact": ART, "collection": "verdicts", "doc_id": hum[1], "clicked_at": hum[0],
                                   "user_message": "cmsg_01LJQkRjHrVrqgzpNDYhZDwoArn5bxHL18vU3YzCKmBeSP"}} if hum else
                       {"review": "待用户抽看", "source": {"by": "CV0 版心检测＋看图", "ts": TS}}),
                    "status": "active", "history": [{"change": "created", "ts": TS, "why": "12-22 汉书/新唐书拆页中缝偏（GUJI-806）"}],
                    "note": "拆线应在版心两线中线；旧拆线取版框左右边中点"})
            else:
                used.add((b, v, seq))
                p = T[(b, v)][seq]
                out.append({"id": f"split:{b}:{v}:{anchor(b, v, seq)['djvu_page']}:{seq}", "kind": "frame_bottom_missing",
                    "anchor": anchor(b, v, seq), "pages": {"seq": seq, "page": p["page"]},
                    "expected": {"frame_bottom_y_max": c["new"][1] + c["new"][3] - 48, "old_crop": xyxy(c["old"]), "new_crop": xyxy(c["new"])},
                    "label_origin": "ai", "review": "待用户抽看", "source": {"by": "CV0 下框检测＋看图", "ts": TS},
                    "status": "active", "history": [{"change": "created", "ts": TS, "why": "12-22 新唐书等下框没裁进图（GUJI-806）"}],
                    "note": "crop 下边要包住下框线（外留约 48px）"})
    # 对照：拆线在版心内、上下框都在图里的开，按书各抽 15 开
    rnd = random.Random(1222); ctrl = []
    opens = {}
    for r in R:
        if r["bx"] is None or r["page"] == 1 or r["seq"][-1] not in "ac": continue
        if (r["book"], r["vol"], r["seq"]) in used: continue
        if not (r["bx"][0] + 8 <= r["split"] <= r["bx"][1] - 8): continue
        if r["top_gap"] is None or r["bot_gap"] is None or r["bot_gap"] < 20: continue
        opens.setdefault(r["book"], []).append(r)
    for b, rs in sorted(opens.items()):
        for r in rnd.sample(rs, 15):
            ctrl.append({"id": f"split:{b}:{r['vol']}:{r['djp']}:{'top' if r['seq'][-1]=='a' else 'bottom'}", "kind": "control",
                "anchor": anchor(b, r["vol"], r["seq"]), "pages": {"right": {"seq": r["seq"]}},
                "expected": {"verdict": "ok", "gutter_lines_x": r["bx"], "split_x": r["split"]},
                "label_origin": "ai", "review": "待用户抽看", "source": {"by": "CV0 版心检测（拆线落在版心内）", "ts": TS},
                "status": "active", "history": [{"change": "created", "ts": TS, "why": "对照页"}], "note": None})
    for o in out + ctrl: print(json.dumps(o, ensure_ascii=False, sort_keys=True))
if __name__ == "__main__": main()
