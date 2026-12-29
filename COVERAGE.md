# 每书金标覆盖表

> 由 `scripts/coverage_by_book.py` 生成，CV0「标注调度」维护，勿手改。口径见脚本头：只数人标／人核过的有效条目。
> 「—」＝这一书在这一小步一条金标都没有（缺口）。小步与分片对应见 [STEP_MAP.md](STEP_MAP.md)。

| 小步 | 殿本 | 史記 | 汉书 | 三国志 | 后汉书 | 全唐文 | 脈經 | 朱楓林集 | 北行 |
|---|---|---|---|---|---|---|---|---|---|
| 1a 页面预检 | 212 | 46 | 195 | — | — | 227 | 81 | — | — |
| 1b 版框界行 | 513 | 56 | 20 | — | — | 10 | 11 | 21 | — |
| 1b 闸·页型 | 460 | 35 | 24 | — | — | 35 | 36 | — | — |
| 1b／2d 表格页 | — | — | — | — | — | — | — | — | — |
| 1c 印章 | 22 | 83 | 15 | — | — | 76 | 16 | 10 | — |
| 2a 拉直 | 145 | — | — | — | — | — | — | — | 31 |
| 2b 字带左右边 | 335 | 86 | 58 | — | — | 39 | 16 | 41 | — |
| 2c 列端字 | 1,172 | 137 | 248 | — | — | 121 | 136 | 163 | — |
| 2d 字间切分（cut-bench 列） | 333 | 316 | 298 | — | — | 523 | 1,130 | 353 | — |
| 整页字金标（cut-bench 字，human＋agree） | 4,924 | 6,341 | — | — | — | 10,347 | 10,394 | 4,441 | — |
| 2d 字间切分（其他） | 15,725 | 207 | 77 | — | — | 131 | 222 | 123 | — |
| 2d 切错正例 | 129 | 502 | 71 | — | — | 392 | 189 | 29 | — |
| 2 出口闸·格级（人点格＋人钉列挖出的格，与 cut-foreign 有 66 格重叠） | 667 | 5,418 | 537 | — | — | 1,349 | 1,978 | 100 | — |
| 2e 字框压缩 | 1,168 | 188 | 188 | — | — | 191 | — | 192 | 130 |
| 3a 字形库匹配 | 2,113 | 1,187 | — | — | — | 1,705 | — | — | — |
| 3b 形近字组 | 2,300 | 840 | 74 | — | — | 3,763 | 274 | — | — |
| 3c 按图候选 | 3,793 | 1,505 | — | — | — | 5,614 | — | 321 | — |
| 3d 其他特征 | 140 | 176 | — | — | — | 8 | — | — | — |
| 4b 上下文 | 916 | 1,639 | — | — | — | — | — | — | — |
| 4c 格况 | 1,244 | 3,007 | — | — | — | 5,404 | — | — | — |
| 定字 bench 冻结集（与上行有重叠） | 3,415 | 7,644 | — | — | — | 8,207 | 3,002 | — | — |
| 定字收尾 | 3,756 | 21,572 | 232 | 104 | 104 | 8,536 | 8,883 | 359 | — |

## 各小步计入的分片

- **1a 页面预检**：`page-survey`
- **1b 版框界行**：`layout`、`border-detection/bottom-offset`、`border-detection/column-split`、`border-detection/head-raise-presence`、`border-detection/outer-edge`
- **1b 闸·页型**：`page-type`
- **1b／2d 表格页**：无
- **1c 印章**：`seal-box`
- **2a 拉直**：`page-geometry`、`char-segmentation/column-warp`
- **2b 字带左右边**：`char-segmentation/band-ink`、`char-segmentation/side-rule`、`char-segmentation/cut-lr-frame`
- **2c 列端字**：`char-segmentation/cut-frame`、`char-segmentation/frame-end-crop`、`char-segmentation/frame-recall/v1`、`char-segmentation/column-end-class`、`char-segmentation/frame-strip`、`char-segmentation/stain-ruler/v1`、`char-segmentation/cut-frame-train`
- **2d 字间切分（cut-bench 列）**：`char-segmentation/cut-bench`
- **整页字金标（cut-bench 字，human＋agree）**：`char-segmentation/cut-bench/*/chars.jsonl`
- **2d 字间切分（其他）**：`cut-lattice`、`char-segmentation/book-columns/maijing`、`char-segmentation/column-counts`、`char-segmentation/touching-cuts-rev5`、`char-segmentation/column-level`、`char-segmentation/cut-foreign`
- **2d 切错正例**：`char-segmentation/cut-errors`
- **2 出口闸·格级（人点格＋人钉列挖出的格，与 cut-foreign 有 66 格重叠）**：`char-segmentation/cut-gate-cells/dianben`、`char-segmentation/cut-gate-cells/hanshu`、`char-segmentation/cut-gate-cells/maijing`、`char-segmentation/cut-gate-cells/mbj`、`char-segmentation/cut-gate-cells/qtw`、`char-segmentation/cut-gate-cells/shiji`
- **2e 字框压缩**：`char-segmentation/shrink-ink`、`char-segmentation/denoise`、`char-segmentation/instances`
- **3a 字形库匹配**：`glyph-match/advset-qtw`、`glyph-match/advset-shiji`、`glyph-match/advset-siku-v2`、`glyph-match/damaged-shiji`、`glyph-match/damaged-siku-v2`、`glyph-match/openset-regress`、`glyph-match/pairs`、`glyph-match/triplets`（另有 193 条认不出书）
- **3b 形近字组**：`char-groups/jys`、`char-groups/rr`、`char-groups/ry`、`char-groups/gold/ci`、`char-groups/gold/diaojun`、`char-groups/gold/dt`、`char-groups/gold/guan`、`char-groups/gold/hou`、`char-groups/gold/hui-hs-1222`、`char-groups/gold/hui-kx-1222`、`char-groups/gold/jionghui`、`char-groups/gold/jisi`、`char-groups/gold/kangxi-quick-1222`、`char-groups/gold/kou`、`char-groups/gold/mn`、`char-groups/gold/qiangan`、`char-groups/gold/rimu`、`char-groups/gold/riyue`、`char-groups/gold/rr`、`char-groups/gold/sui`、`char-groups/gold/tx`、`char-groups/gold/wu`、`char-groups/labels/q4-variant-pairs-2026-12-01`、`char-groups/labels/qtw-lib-hui-2026-12-01`、`char-groups/labels/unified-rebind-check-2026-11-29`、`char-groups/labels/zhiyi-shape-2026-11-29`、`char-normalization/codepoint-qtw-995ejelvk0/lishi-1105-v1`、`char-normalization/codepoint-qtw-995ejelvk0/sanpair-1115-v1`、`char-normalization/codepoint-qtw-995ejelvk0/shi-1127-v1`、`char-normalization/codepoint-qtw-995ejelvk0/yaoyao-1127-v1`、`human-review/qtw-995ejelvk0-pairs/v1`、`human-review/qtw-995ejelvk0-pairs/v2`、`human-review/pairkind-1121/v1`、`near-form-guard/v1`、`decide-bench/maijing/near-1202`（另有 516 条认不出书）
- **3c 按图候选**：`char-candidates`、`human-review/qtw-995ejelvk0/v1`、`human-review/qtw-995ejelvk0/v2`、`human-review/qtw-995ejelvk0/v3`、`rare-char`、`rare-char/mbj-98y6h42f41`、`rare-char/qtw-995ejelvk0`
- **3d 其他特征**：`cell-traits/gold/border`、`cell-traits/gold/cut`、`cell-traits/gold/merged`、`cell-traits/gold/residue`、`cell-traits/gold/stain`
- **4b 上下文**：`context-correction`、`human-review/zm-wenyi-gold-1120/v1`、`decide-bench/context-rank/988g3f0wsu`（另有 1 条认不出书）
- **4c 格况**：`decide-bench/cell-state/988g3f0wsu`、`decide-bench/cell-state/995ejelvk0`、`decide-bench/cell-state/siku-zongmu`
- **定字 bench 冻结集（与上行有重叠）**：`decide-bench/small`、`decide-bench/large`、`decide-bench/maijing`
- **定字收尾**：`decide-bench/small`、`decide-bench/large`、`decide-bench/human-rulings/988g3f0wsu`、`decide-bench/human-gold-1130/v1`、`decide-bench/human-gold-1130/v2`、`decide-bench/human-gold-1130/v3`、`decide-bench/human-gold-1130/v4`、`decide-bench/book-human/98y6h42f41`、`decide-bench/book-human/99k3i35yww/events-no-u`、`decide-bench/book-human/99k3i35yww/glyph-human`、`decide-bench/book-human/99k3i35yww/v2-clean-1130`、`decide-bench/book-human/99k3i35yww/v2-look6-1202`、`decide-bench/book-human/99k3i35yww/v2-quick-1129`、`decide-bench/book-human/99k3i35yww/v2-quick-1130`、`decide-bench/book-human/99k3i35yww/v2-rev350p1-1202`、`decide-bench/book-human/99k3i35yww/v2-scatter-1203`、`decide-bench/book-human/99k3i35yww/v2-trial2-1203`、`decide-bench/book-human/99k3i35yww/vol1-u`、`decide-bench/shiji-multi/v1`、`decide-bench/qtw-new`、`rough-bench`、`decide-bench/new-books-1201/v1`、`decide-bench/new-books-1201/v1.1`、`human-review/dz-pages-1202/v4`、`human-review/sj-pick26-1202/v1`、`decide-bench/sanshi-gold-1222`

## 已知缺口（bench 测试集层面）

- 2026-12-28｜史記／汉书：表格页分片 table 扩到两部书 23 张表：bench 用 165 页（调参 85、验收 80），另有 1494 页备选，共 15.7 万字。逐格与维基参校、机器独立认字、漏墨叠框核过，没核上的约 2.4% 格不计分；人没有逐字校，label_origin=vision，所以上表记 0。仍缺：别的书、族譜一类表式。
- 2026-12-27｜史記：表格页分片 table 起步：08 册 109–112 四页（454 字、144 格），看图录的、用户看过预览说很准，但没逐字校，label_origin=vision，所以上表记 0。仍缺：虚线年表、合并格、双行注、别的书。
- 2026-12-22｜汉书／三国志／后汉书：三史放行字抽样金标 decide-bench/sanshi-gold-1222 1.0.0（#423），每书 104 格共 312 格，计入「定字收尾」。注意：其中 292 格是用户看着机器字、没点红就算对的（快审页全对），有锚定偏差（倾向认同机器字），不宜单独拿来量机器准确率；其余 20 格是逐格选字（详细页 15、旧盲选 5）。后汉书 05:25:6:10 熹、05:51:1:1a 平 用户注「切分錯」，字对，已转 CV2 作切分样本。
- 2026-12-02｜脈經：定字测试集已冻结（decide-bench/maijing v1.0.0，#319，册 1 59 页 1,520 格，全取自人裁）。仍缺：①形近组：12-02 形近簇页＋选字页补 274 格（decide-bench/maijing/near-1202，maijing 1.1.1），15 组里 9 组到 30 格；仍缺 hou 20、yz 18、liang 13、wj 2、ci 1、mz 1，第 1 册未标格已用完，要第 2 册出页；文意组 jys、ry、wm 走大模型不上页；②册 2 约 320 格带 u 人标待冻结包选定后绑定；③册 03–06 1,529 条老人裁待出包与身份账。②③不需新标。

## 待重键（stale，不计入上表）

人标过、但锚点随切分或图源变动失效的条目；能重键的请原线补回。

- `char-segmentation/cut-errors`：1,006 条
- `char-segmentation/cut-foreign`：67 条
- `decide-bench/book-human/98y6h42f41`：69 条
- `decide-bench/book-human/99k3i35yww/artifact-only`：217 条
- `decide-bench/book-human/99k3i35yww/events-no-u`：47 条
- `decide-bench/human-rulings/988g3f0wsu`：22 条
- `human-review/dz-pages-1202/v4`：3 条
- `human-review/qtw-995ejelvk0/v1`：61 条
- `human-review/qtw-995ejelvk0/v3`：1 条
- `human-review/zm-wenyi-gold-1120/v1`：1 条
- `near-form-guard/v1`：58 条
- `page-geometry`：9 条
