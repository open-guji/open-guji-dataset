# review-log：切字（CV2）人审页原始点选记录

版本 0.1.0（2026-11-29，CV2 整理）。来源：CV2 出给 Sheldon 的人审页（claude.ai Artifact，guji-manager `review-pages` 的 col_check／cut_check 页型），点选结果由页面自动存进页面数据库，CV2 用 ArtifactData 读回。标注人：Sheldon。

**这不是金标。** 金标在各评测集目录（cut-bench、cut-lattice、cut-frame、shrink-ink、band-ink），本目录只存人点了什么，用来追溯和补救：标注页只是收集工具，页可能失效，所以原始点选也落进 dataset（Sheldon 11-29 12:46 规矩）。

## 文件
- `index.jsonl`：CV2 线全部切字人审页一页一行：`book`（页的 book 名）、`artifact`、`page_type`、`first_click_utc`、`n`（点了几项）、`labels`（ok／bad／unsure 计数）、`use`（结果用到哪个集哪一版，或为什么没用）、`file`。已经收进金标且原样可从评测集复原的页只登记、不另存原始记录（`file` 为空）。
- `labels/<book>.jsonl`：一项一行：`id`、`label`、`bad`（整列页里被点坏的格）、`how`（click／page_ok＝整屏点「本页没问题」）、`t`（毫秒时间戳）、`page_type`、`tpl_version`；cut_check 可改折线页另有 `poly`／`fix`。

## 键
`id` 是出页时的格号：`书:册:页:列[:格号或 k 切线号]`，页号是该书 cut-bench 冻结页（原图 sha 见 `cut-bench/<书>/bench.json`）。格号随切分变，不能直接当金标挂；要再用须先按 cut-bench 冻结时的产物或原图坐标复原（S12）。

## 数量（0.1.0）
16 页存了原始记录共 1955 项；另 22 页（含 4 张作废未点页）只登记。没进金标、可能还有用的：
- `cutbench-cut-shiji`（史記逐格切线，旧页作废前点了 136 格，坏 31）：坏格对应的现金标切线是否已修待核。
- `cutbench-bnet-1126`（字间判官挪线 72 列，对 55 错 17）、`cutbench-lr-qtw`（全唐文左右切点 39 列全对）：是对算法输出的人判，可当该算法 A/B 的人审记录。

## 0.2.0（2026-11-30）补登
按 11-29 规矩自查 CV2 名下全部标注页：11-29 第二批 3 张与重画框确认页，以及 CV2 前身 A22 在 11-23 重组前出的 6 张（10-22 大印框选、10-27 幼學逐页反馈、11-04/05 列端带框两批、11-05 带框提查全、11-12 污渍尺子）都读回存了原始点选（`labels/`），去向见 `index.jsonl` 的 `use`。早期页的 `id` 是当时（旧图源）的格号；能挂稳定锚的已在对应评测集里挂了 u（frame-end-crop、frame-recall、stain-ruler）。

## 0.3.0（2026-12-24）补登 7 页
CV0 点选比对盘点画框切分类金标 89 页时，发现 CV2 名下 7 张页点了但没读回：`frameshape-pilot-1208`（康熙字典殿本框形态 frame_shape 试点，30 格点 19；字段 shape／sides／role／touch／after／src／note 原样存）、`cutbench-tcmig-blocking／-poly／-sample`（殿本 cut_check 折线迁移三页，159／444／93 项）、`maijing-bnjudge-1201`（脉经判官挪线 38 条页，76 项）、`q7-lr-recheck-1202`（史記左右边框带入复核，52 项）、`q7-lr-edges-1202`（全唐文 053 列首尾字框左右边偏差，58 项）。`label` 为空的项是页上没点出结论的卡（meta／翻过未点）。同样不是金标；格号随切分变，要用须按冻结产物或原图坐标复原。
