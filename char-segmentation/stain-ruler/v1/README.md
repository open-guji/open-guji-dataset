# stain-ruler：殿本字块污渍（人判尺子）

归属 CV2（前身 A22）。2026-11-12 glyph_quality 1.1.0 加污渍档，从殿本 vol01、vol28 按污渍分数分层（hi／mid／low／none，`stratum`、`weight`）抽 250 块出看图单。

- 结果：217 块有标：干净 199、污渍 13、看不清 4、切笔 1；33 块没点（不算）。污渍 13 里 10 块是各册第 1 页卷首大印背景的印泥碎点，真字头字脚带污渍只 2 块（01:103:5:15、01:88:3:8）；看不清 4 块都是一二三这类横画字。
- 谁标、何时：Sheldon，2026-11-12～13（看图单 https://claude.ai/artifact/5zaZ1FF4VHiJz9vTm2QT66 ）；2026-11-30 CV2 读回补存。

## 文件
- `items.jsonl` 一块一行：`id`（当时格号）、`label`（clean／stain／unsure／cut，没点为 null）、`label_how`、`labeled_at_ms`、`stratum`、`weight`、`score`、`why`（污渍特征）、`crop.sha16`、`anchor`。
- `source/`：页面原始点选、抽样 manifest、当时的打分脚本 score.py。

## 锚与局限
当时的字块图在临时缓存，**没留下**，只剩字块 sha16。`anchor` 按当时格号对 book-text 现行字格给 `u_candidate`（当时没记字，**未核**，`match: key_only`），评测前要按 u 在现行图上看一眼再用。
