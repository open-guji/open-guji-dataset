# human-review/glyph-wang8-1110 v1（殿本 妄/𡚶 分歧格 人裁（字形库线））

- **来源**：artifact:VGf6rS2G4YKm6ARD9Kvnwe（db 集合 wang8，页内存的点选 2026-11-30 读回）。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon（`label_origin: human`）。
- **日期**：2026-11-10（每条 `ts` 为事件／点按时间）。
- **规模**：8 格，`expected.char` 分布 {'妄': 8}。

## 口径

字形库首位（`lib_top`）是 𡚶，整理本放行字是 妄（`released`）。看图页上选「按放行字」（`artifact_choice: released`）＝该格是 **妄**，库里原先把 𡚶 录成 妄 的问题另见字形库修复（𡚶 样本待补）。8 格全部选放行字。

## 锚

挂 `(book, vol, u)`：u 是册内永久字格号，切分怎么改都不变；`cell_label`（页:列:格）只供人读，是当时页表 rev 4/5 的格号，不作键。u 取自中心库身份账 `feedback/uid/<册>.jsonl`（取该页最后一份入账），快照在 `source/u-map.json`；已核对现行 main 包该格字＝裁定字。

## 页图 sha 与 bbox

`anchor.page_png`／`page_sha256` 取自产物包 `_raw_index.json`（页图原件 sha256）；`anchor.bbox_page` 是该格在整页图上的框 [x0,y0,x1,y1]（像素），取自 cell_shrink 的 char_index，`anchor.pack` 记取的是哪个包（label、digest）。bbox 随切分包变，读时以 (u, page_sha256) 为准、bbox 只作该包下的参考。

## 重建

`python scripts/build_zm_glyph_review.py human-review/glyph-wang8-1110/v1`（只读 `source/`）。以后再裁，出 v2，不改 v1。
