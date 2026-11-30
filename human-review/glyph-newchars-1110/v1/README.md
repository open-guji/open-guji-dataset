# human-review/glyph-newchars-1110 v1（殿本 新字／少见字 人裁（字形库线））

- **来源**：events:ZM-newchars-20261110,ZM-qi-20261110,ZM-chui2zhui-20261109（中心库 feedback/events）；看图页 artifact:Q3MHJe1gHX5kucNhAU9EBJ（db 集合 newchars）。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon（`label_origin: human`）。
- **日期**：2026-11-09 ~ 2026-11-10（每条 `ts` 为事件／点按时间）。
- **规模**：30 格，`expected.char` 分布 {'埀': 3, '有': 12, '壎': 2, '棲': 4, '栖': 9}。

## 口径

- `expected.char` 是人裁定的字形：有（原「冇」形，看不清的按文意）、壎、棲、栖（刻形是「栖」，与「棲」分开录）、埀（垂→埀，暂归一前的确认）。
- 来源是 confirm 事件（批 ZM-newchars-20261110、ZM-qi-20261110、ZM-chui2zhui-20261109，`reviewer: sheldon`），事件原本按当时格号 `volNN:页:列:格` 挂；本集合按「身份账＋现行 main 包」转成 u，并核对**现行 main 包该格字＝裁定字**才收（核对不过的不挂 u，列在 `source/rejected.json`）。
- `input.artifact_choice` 是看图页上点的选项（released＝按放行字／other＝新字形／unclear＝看不清），有的格没经看图页。

## 排除 1 格

`vol31:105:1:1`（事件 ZM-qi-20261110_000003~r，裁定 栖）：该事件是从页表 rev 3 迁到 rev 4 的重挂，现行 main 包该格是「相」，不是栖，格网已变，没法可信地挂 u，不收；该裁定对应的刻形图在库里是否还挂在原格号待查（已报协调者）。

## 锚

挂 `(book, vol, u)`：u 是册内永久字格号，切分怎么改都不变；`cell_label`（页:列:格）只供人读，是当时页表 rev 4/5 的格号，不作键。u 取自中心库身份账 `feedback/uid/<册>.jsonl`（取该页最后一份入账），快照在 `source/u-map.json`；已核对现行 main 包该格字＝裁定字。

## 页图 sha 与 bbox

`anchor.page_png`／`page_sha256` 取自产物包 `_raw_index.json`（页图原件 sha256）；`anchor.bbox_page` 是该格在整页图上的框 [x0,y0,x1,y1]（像素），取自 cell_shrink 的 char_index，`anchor.pack` 记取的是哪个包（label、digest）。bbox 随切分包变，读时以 (u, page_sha256) 为准、bbox 只作该包下的参考。

## 重建

`python scripts/build_zm_glyph_review.py human-review/glyph-newchars-1110/v1`（只读 `source/`）。以后再裁，出 v2，不改 v1。
