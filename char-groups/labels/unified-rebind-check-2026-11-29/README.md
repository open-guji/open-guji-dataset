# unified.jsonl 按页重绑抽样核验 v1

- 问题：`char-groups/labels/unified.jsonl` 约 2.5 万行（多来自 `variant/`）只有旧格号、没有事件和框，殿本重切后页号偏移，格号对不上现行格。
- 做法：CV3 按「旧页号＋页偏移」把每行挂到现行页，在同列同位置前后共 5 格的窗里预测一格（`pred_idx`，0 起），抽 50 行做成标注页，请人看图在窗里挑出这一行指的格。
- 谁标、何时：Sheldon，2026-11-29（逐格时刻 `labeled_at`，UTC）。
- 结果：50 行里 48 行人挑的格＝预测格（命中 48/48），2 行「看不清」（`status: uncertain`、`expected.cell: null`），0 行「都不是」。结论：按页偏移重绑可信，可以给无锚点的行自动挂现行格。
- 字段：`uid_row`（unified 原行键）、`form`、`groups`、`page_old`／`page_now`／`page_off`、`window`（5 个现行格号）、`pred_idx`、`expected.verdict`（窗内序号或 idk）、`expected.cell`、`anchor`（人挑那格的原图页 sha＋原图像素框，`raw_page_px@top-right`）、`stratum`、`stratum_weight`。
- 原始卡片与裁决：ai-team `domain/CV/CV3/标注页-2026-11-29/`。
