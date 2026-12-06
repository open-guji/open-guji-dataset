# decide-bench/ref-gap：全唐文 ref_gap 已有人裁格（GM3，2026-12-06，v1）

- `items.jsonl`：241 格。全唐文（ws 995ejelvk0）里待审原因为 `ref_gap`（整理本对不上字）、且中心库里有人裁 confirm 的格，按（册，u）联接，取该格最新一条人裁。字段：`vol u cell char`（人裁字）、`lib_top`（字形库前五候选及分）、`lib_top1`、`lib_cov`、`lib_margin`（首位与第二名分差）、`top1_correct`、`pending_state`、`human_source`（人裁来源：Sheldon 标注页或网站精校意见）、`anchor`（页图 sha、bbox、取框产物包）。
- **偏难**：这批是「进过人审的 ref_gap 格」，不是全体，不能当总体错率。分层与权重没做，别拿来估总体。
- **用途**：回测「字形库首位＋阈值放行 ref_gap」。结果（GM3 12-06）：库首位分 ≥0.97 且与第二名分差 ≥0.02 的 104 格错 6（全是字对形不对：護䕶、鮑䰿、垣𪻘、由甴、缺𡙇、爪𤓰）；分差 <0.02 的 68 格错 16；人裁字不在库前三的 39/241。阈值到不了 0 错，ref_gap 仍留人审。
- 人裁里有 3 条标 `char_grid`／`char_card`／`human_cluster`（字形库标注页）、其余为 Sheldon 标注页或网站精校意见；`level=human`。
- `split` 留空，不当 test；要当金标报准确率前先按册分层、补权重。
