# decide-bench/ref-gap/shiji-1215：史記 ref_gap「AI 推翻机器首选」人裁金标（SJ-batch，2026-12-15，v1）

- 母体：史記（ws 988g3f0wsu）现行 AI 裁定里整理本该格无对位、AI 字≠字形库首位、过 manager ba660a1 release_gate 会被 ref_gap 硬拦的 206 格（ai-team domain/SJ/refgap1215/hit.tsv）。
- `gold.jsonl` 31 格：23 格 Sheldon 标注页（gold_sample，候选 AI 字／机器首选顺序随机、上下文遮目标格；出页前逐格切分复核 31 格、切坏 8 格未上页、钉 0）＋ 8 格中心库已有人裁回放。
- 字段：`vol u cell`、`char`（人裁字；verdict≠char 时为空）、`verdict`（char／seg 切坏／unclear 看不清）、`ai_char`、`machine_top1`（glyph_match 首位）、`ai_batch`、`human_source`、`anchor{vol,page,content_sha(原图 sha256)}`。稳定键＝（vol, u）＋页图 sha。
- 结果：判了字 23 格（标注页 15＋回放 8）：AI 对 20、错 3（30 u16458 雎→人裁睢、33 u16965 收→人裁𭣣，均＝机器首选，刻形字对；01 u3697 大→人裁太，职名页）。机器首选对 2。另 切坏 4、看不清 4。
- 偏难、非随机总体（标注页从本机有产物的 17 册抽），`split` 留空。
