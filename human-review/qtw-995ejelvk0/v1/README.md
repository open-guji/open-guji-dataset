# human-review/qtw-995ejelvk0 v1（全唐文 Sheldon 人审页金标）

- **来源**：「全唐文·字形·人审页」线出的审页（冷启动快审、层2 快审与低把握逐格卡），Artifact 页面上的点选，经 `guji` 落成人裁事件后收进来。
- **谁标的**：Sheldon（全部 `label_origin: human`）。
- **日期**：2026-11-09 至 2026-11-26（各批 `batch`、`ts` 见 items）。
- **规模**：见 `metadata.json`——字格数、页数、册数、`active`／`stale` 各多少，以及逐格卡和快审页各多少。
- **批次**：冷启动 001–004（H-cold-*、H-qa-*）、c42、a2、x1gold（001–030 层2）、候𠋫 e1、031–045／046–060 层2（H-l2*）、001–030 层2 补点（H-l2w-1123）、ms3 031–060 层2（11-26，`ms3-层2-1126`）。

## 锚（不挂旧格号）

`anchor` 里：`book`、`u`（字格永久编号，跟着字格走）、`page`／`col`／`slot`（标注时的位置）、`bbox_xywh`（原图像素，左上原点）、`page_image_sha256` 与 `page_image_size`（页图）、`cell_key_at_labeling`（标注时的格号，仅备查）。重切后用 `u` 或 bbox＋页图 sha 找回原格。

## 字段

`expected.char` 是 Sheldon 看图定的字；`labeled_via` 为 `char_card`（逐格卡，一格一点）或 `char_grid`（快审页，含「本页都对」放行，弱一些）；`status` 为 `active`，或 `stale`（格已不在 book-text 现行切分、或该册还没入 book-text，评测跳过）。

## 不在本集

点坏、认不出、切分有问题、没点的格不是金标，不收；网站精校票（web_inbox）和 CV3 形近字标注页（见 `char-groups/gold`）另有出处。

## 重建

`python scripts/build_qtw_human_review.py --events <中心库 feedback/events 目录> --book-text <book-text dev 检出> --ms3 <层2-Sheldon点选结果.tsv> --out human-review/qtw-995ejelvk0/v1`。以后每张页标完当天补进（新版本目录 v2，不改 v1）。
