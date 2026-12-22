# layout/verdict —— 版面「判定金标」（只有对/错，没有正确线位）

> CV1，2026-12-22。来源：版面金标补标 批 1（artifact a4d8e071…，collection verdicts）。用户（Sheldon）本人点的对/错，记 `label_origin: human`。

## 和 `layout/items.jsonl`（线位金标）的区别
- 线位金标记每条线的位置，能算 line_ok_rate、界行偏差。
- **本分片只记「该版本在这页上对不对」**。错的页没有正确线位，**不能当线位金标**，不要拿它算 line_ok_rate；用途是：新版本在这些页上「是否仍判错」的回放、无金标指标（M1、R1–R5、CROSS、页旗）的召回与误报估计。
- 钉在一张具体的图上（`image_sha256`），换图作废。

## 字段
`id`、`anchor{book(工作区id),vol,page}`、`input{image_sha256}`、`verdict{value: ok|bad, label_origin: human}`、`error_class{value, label_origin: ai, basis}`（**仅错页**；「错在哪类」是 CV1 看图/指标归的，不是用户点的，两者分开存）、`tested{cv,config}`（判定时的版本与配置）。

## error_class
| 值 | 含义 | 页数 |
|---|---|---|
| line_off_column_gap | 界行偏出列缝（M1 列窗偏移 ≥0.09，夹注/小字密排页） | 5（全上古文 023:5/12/17/62、001:76） |
| edge_col_outside_lines | 最外线外整列字没进列窗 | 1（三国志 13:181） |
| table_page_lines | 历表（列式表）页，用户判错，未区分页型/线位 | 2（新唐书 12:16、12:146） |
| blank_page_ruled | 空白页仍画界行 | 1（后汉书 09:53） |

## 本批 14 页：对 5、错 9
对：后汉书 09:9、16:59，新唐书 12:56（封面页），三国志 03:126、13:58。

## 已排除（不进本分片）
汉书 23 册 p6、汉书 13 册 p2、新唐书 12 册 p164：用户说**原图本身从中间切错**，不是切分线问题，不当版面判定金标；换原图的事另有线程。数据里它们的裁决都是「错」，已在 `ai-team domain/CV/A21/原图切错页-1222.md` 单列。
