# cut-judge-review 0.1.0：脉经判官挪线的人审结果

**来源**：脉经第 1 册（cut-2d 冻结页）上，借史記 boundary_net 判官（`boundary_net_shiji_v1`）前后各跑一遍 row_segment（cv dev 5fa154c 之后、`cut_blob_settle` 默认开），把整条切线偏移 ≥15px 的 33 条（金标 checked 列翻转的 12 列、新增字块带入的 5 格放宽到 ≥3px）做成人审页（guji-manager cut_check 1.5.0，book `maijing-bnjudge-1201`）。**谁标**：Sheldon，2026-12-02，一次点完 38 条。**怎么点**：新线对（ok）／旧线对（old）／都不对并拖折线（fix）。

| label | 条数 | 含义 |
|---|---|---|
| ok | 30 | 判官挪后的新线对 |
| old | 6 | 旧线对，判官挪错（4 条偏移 52–80px） |
| fix | 2 | 两条都不对，折线取 Sheldon 拖的（52:3 slot14、55:3 slot9） |

按类：金标 checked 列翻转 12 条＝12 ok（外加 1 fix），即 cut-2d 里这 12 列变坏是旧金标偏粗；新增带入 6 条＝3 ok／2 old／1 fix；其余 19 条＝15 ok／4 old。

**键**：`book, vol, page, col`＋`slot`（该列第几个字格的下边线）；不挂旧格号而是给折线：`poly_page`（原图坐标，从右到左，相邻两格角点就地仿射）和 `poly_col`（列图坐标，x 从 content_x[0] 起算）。old 行的折线是旧线。
**用途**：评判官只看 ok／old 的对错；ok／fix 的 `poly_page` 可并入 cut-bench 金标线。
**复现**：`build_labels.py`（读 bench-cache 的 A/B 冻结产物与 ArtifactData 里 review_cutcheck 的收回）。
