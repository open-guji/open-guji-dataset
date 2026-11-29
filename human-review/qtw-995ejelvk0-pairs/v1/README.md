# human-review/qtw-995ejelvk0-pairs v1：全唐文字对人标金标

Sheldon（谢耳朵）在字对标注页上点选的定字，1204 行，60 册。**标注页只是收集工具，本目录是存档。**

| 来源（`source_page`） | 日期 | 行数 | 内容 |
|---|---|---|---|
| cluster-1127：形近对聚类一页定夺（Artifact 5bmbFQvjCP926PCWVsqAN7） | 2026-11-27 | 604 | 隷隸𨽾、侣侶、奥奧、胄冑 等，聚类整类点选＋个别格改字 |
| kou-1127：寇𡨥聚类页（Artifact QL5fyGnpdYdz4Bh1ggx9SA）＋弃权格看图 | 2026-11-27 | 460 | 寇/𡨥，按刻形，宼并入𡨥；含 368 条基准标签 |
| wang-1127：望朢 | 2026-11-27 | 54 | 看图定，朢不单立，全作望 |
| pairs-1129：口径未定字对定夺页（Artifact D3FBwGwM5XmieQaMDA6K6d） | 2026-11-29 | 86 | 祇祗、曡謺、藁藳、褎襃（记裦）、奥奧 等；58 组里 56 组有标，「都不是」的格 status=uncertain |

## 键（S12）
挂 **`(anchor.book, anchor.u)`**：u 只在册内唯一。`anchor.cell_key_at_labeling` 是标注当时的册:页:列:格，仅参照，切分变了就过期，不能当键。读法：按 u 到当前格。
本集没带页图坐标与页图 sha（标注页按格号出图）；要坐标时用 u 到 book-text 的 cord.json 取，同 [human-review/qtw-995ejelvk0](../../qtw-995ejelvk0)。

## 文件
`items.jsonl`（一行一条，`expected.char` 定字、`expected.pair` 所属字对）、`metadata.json`、`raw/`（各页原始点选结果与标签文件）。

遙遥 275 格（原 yao-1127）见码位线 `char-normalization/codepoint-qtw-995ejelvk0/yaoyao-1127-v1`，本集不重复收。
