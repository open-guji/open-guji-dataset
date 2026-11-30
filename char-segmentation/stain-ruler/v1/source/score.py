"""污渍候选打分：字块上下端带里与字身隔开、像墨团/霉点（不是横线）的连通块。"""
import sys, json, cv2, numpy as np, glob, os, hashlib, random
OUT = sys.argv[1]
recs = []
for vol in ("vol01", "vol28"):
    for f in glob.glob(f"/home/user/cache0/{vol}/char_patch/p*.png"):
        g = cv2.imread(f, 0)
        if g is None or g.shape[0] < 20: continue
        h, w = g.shape
        ink = (g < 128).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(ink, connectivity=8)
        if n < 2: continue
        area = st[1:, 4]; big = area.max()
        body = [i + 1 for i in range(n - 1) if area[i] >= 0.08 * big]
        by0 = min(st[i, 1] for i in body); by1 = max(st[i, 1] + st[i, 3] for i in body)
        score = 0.0; why = []
        band = max(4, int(0.22 * h))
        for i in range(1, n):
            x, y, bw, bh, a = st[i]
            if a < 6 or i in body and a >= 0.3 * big: continue
            top = y + bh <= band; bot = y >= h - band
            if not (top or bot): continue
            fill = a / max(bw * bh, 1); asp = bw / max(bh, 1)
            if asp > 4 and bh <= 0.08 * h: continue          # 横线（带框，另一类）
            if bw > 0.30 * w: continue                         # 宽的是笔画（正、三的末横）
            if bh > 0.35 * h: continue
            faint = float(g[lab == i].mean())
            s = a / max(big, 1) * (1.5 if fill > 0.55 else 1.0) * (1.5 if faint > 70 else 1.0)
            score += s; why.append(f"{'上' if top else '下'}{a}px")
        specks = sum(1 for i in range(1, n) if 3 <= st[i, 4] < 0.004 * h * w)
        score += 0.01 * max(0, specks - 5); why.append(f"碎点{specks}")
        if score <= 0: continue
        key = os.path.basename(f)[:-4]
        sha = hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
        p, rest = key[1:].split("c"); c, s = rest.split("s")
        recs.append({"vol": vol, "key": key, "file": f, "sha": sha, "score": round(score, 4), "why": " ".join(why[:4]),
                     "id": f"{vol}:{int(p)}:{int(c)}:{s}"})
recs.sort(key=lambda r: -r["score"])
print(len(recs), [r["score"] for r in recs[:5]], [r["score"] for r in recs[len(recs)//2:len(recs)//2+3]])
json.dump(recs, open(OUT, "w"), ensure_ascii=False)
