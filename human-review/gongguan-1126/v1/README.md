# human-review/gongguan-1126 v1（殿本 宫/官 CNN 分歧格人裁）

- **来源**：审阅页 Artifact `VEKQeHD5vrugzy1u1gU1mJ`（db 集合 decisions）。页内存的点选 2026-11-30 读回，原样快照在 `source/page-data.json`。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon（`label_origin: human`）。
- **日期**：2026-11-26（每条 `ts` 为页上点按时间）。
- **规模**：47 格，`expected.char` 分布 {'官': 9, '宫': 34, '?': 3, 'seg': 1}。

## 口径

`choice` 为 Sheldon 点的字；`cnn` 是小模型判的字，`cur` 是当时 book-text 里的字。CNN 低置信只当证据（用户 11-26）。

## 锚

挂 `(book, vol, u)`：u 是册内永久字格号，切分怎么改都不变；`cell_label`（页:列:格）只供人读，不作键。u 对照取自 book-text main 11-26 的 char.json，快照在 `source/u-map.json`。

## 缺口（待补）

页图 sha 与 bbox 这版没有存：它们随切分包变，按 (册, u) 到对应产物包的 cell_shrink／char_index 里取。要冻结的话，下一版（v2）由用到的 bench 在取包时补进 `anchor`；不改 v1。

## 重建

`python scripts/build_zm_human_review.py human-review/gongguan-1126/v1`（只读 `source/`）。以后再裁，出 v2，不改 v1。

## 特殊取值

`expected.char` 为 `?` 是页上点「看不清」，`seg` 是点「切分有问题」：这两类不是字，bench 取字金标时要跳过。
