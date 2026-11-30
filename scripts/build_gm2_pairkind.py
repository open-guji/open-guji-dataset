"""GM2：形近字对「同义异体 V／纯形近 C」金标（11-21 Sheldon 审阅页）→ human-review/pairkind-1121/v1。

输入是审阅页（Artifact 7YzXeobC7WUkYDu4kWjChj）读回的页内数据快照 source/page-data.json；锚是字对本身（两字码位），不随切分变。
用法：python scripts/build_gm2_pairkind.py human-review/pairkind-1121/v1
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

out = Path(sys.argv[1])
d = json.loads((out / "source" / "page-data.json").read_text(encoding="utf-8"))
KIND = {"V": "variant", "C": "nearform"}


def cps(s):
    return [f"U+{ord(c):04X}" for c in s]


items = []
for r in d["rows"]:
    v = d["verdicts"].get(r["id"])
    if not v:
        continue
    ts = datetime.fromtimestamp(v["t"] / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items.append({"id": f"pair:{r['a']}{r['b']}", "anchor": {"pair": [r["a"], r["b"]], "codepoints": cps(r["a"] + r["b"])},
                  "expected": {"pair_kind": v["v"], "meaning": KIND.get(v["v"], v["v"])},
                  "input": {"dict_source": r["src"], "gloss": r["note"]},
                  "label_origin": "human", "labeler": "Sheldon", "labeled_via": "pairkind_page", "ts": ts,
                  "stratum": "人定·只有单一字典来源", "status": "active"})
for r in d["auto"]:
    a, b = list(r["id"])[0], "".join(list(r["id"])[1:])
    items.append({"id": f"pair:{r['id']}", "anchor": {"pair": [a, b], "codepoints": cps(r["id"])},
                  "expected": {"pair_kind": r["kind"], "meaning": KIND[r["kind"]]},
                  "label_origin": "ai", "labeler": "A31（GM2 前身）按字义初判", "labeled_via": "pairkind_page_auto",
                  "ts": "2026-11-21", "stratum": "自动·页上列出供翻看，用户未改判", "status": "active"})
with (out / "items.jsonl").open("w", encoding="utf-8") as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + "\n")
h = [i for i in items if i["label_origin"] == "human"]
meta = {"name": "human-review/pairkind-1121", "version": "1.0.0", "schema_version": 1, "created": "2026-11-30",
        "description": "形近字对是同义异体（V）还是纯形近（C）：Sheldon 11-21 在审阅页上裁的 25 对（全 C），外加同页列出、按字义自动定的 111 对（label_origin=ai）",
        "total_samples": len(items), "sample_unit": "字对",
        "label_origin_counts": {"human": len(h), "ai": len(items) - len(h)},
        "pair_kind_counts": {k: sum(i["expected"]["pair_kind"] == k for i in items) for k in ("V", "C")},
        "labeler": "Sheldon（human）；A31 初判（ai）", "date": "2026-11-21",
        "source": d["artifact"], "consumers": ["open-guji-cv config/dicts/variants.pairkind.tsv（来路「人定」那 25 对即本集 human 部分）"],
        "build_command": "python scripts/build_gm2_pairkind.py human-review/pairkind-1121/v1"}
(out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(meta["total_samples"], meta["label_origin_counts"], meta["pair_kind_counts"])
