# decide-bench/jys-cross49：己已巳 跨书 49 格人裁金标（GM3，2026-12-06，v1.0.0）

- `items.jsonl`：49 格，`src=human`、`label_origin=human`。史記 20、殿本 24、脉经 5；己 21、已 22、巳 6。取自 GM4 12-05 做「文意多数票对人裁」盲测用的 49 格（ai-team `domain/GM/GM4/己已巳多数票-对金标-跨书49格结果-1205.md`）。
- 人裁来源（`human_source_kind`）：用户本人 23（网站精校，署名 sheldon）、member 13（`member:KPMPK8HK`，即 Sheldon 本人，12-06 定）、来源不明 13（本地 dev 人裁，署名 local-dev 或空）。每格带 `human_event`（人裁事件 id）。来源不明的 13 格没有署名，当强真值用前建议抽看。
- 字段：`id`（ws:册:u）`book vol u cell char group src label_origin status by human_event ai_majority ai_correct ai_note version split anchor`。`anchor`：`page_image_sha256`（页图）、`bbox`（原图像素框，`raw_page_px@top-right`，取自当时 cell_shrink 产物包的字框 `bbox_page`）、`cut_pack`、`crop`（`crops/` 下裁图：红框画字框，外扩 4px，再外扩 48px，1 倍）。`u` 是册内号（人裁事件里的 u）。
- `ai_majority`（level=ai，不是人金标）：GM4 三票盲读（旧提示词，manager #1922 之前）的票数；43 格多数字＝人裁字（只记 `majority`），6 格不一致记完整票数。`ai_correct=false` 的 6 格：殿本 vol02:171:3:4（AI错，邻近己丑）、vol14:68:8:14（两可）、90:94:8:1（无可判，人名号）、63:1:8:5（AI错，癸巳）；史記 06:90:7:5a（AI错，己巳牵引）、22:132:1:2a（三票全「已」，member 人裁「巳」，AI 大概率错，待复看原图）。逐格原因见 ai-team `己已巳多数票错6格-原因分析-1205.md`。
- 用途：量「己已巳按文意多数票放行」的放错率（结果 43/49，不满足 ≥30 格 0 错），错 6 格作 bench 种子。新提示词重跑须另用**未见答案的新格**，本集已公开答案，不能再当盲测。
- 注：殿本的字框取自 `siku-zongmu` 产物包（工作区 id），`book` 记 `96mid1ogzk`（与 gm3-gc-gold-1204 一致）；`split` 留空，不当 test。
- 己已巳天然分不开字形，按文意；这里的人裁是网站上人看图加文意定的字，别用于训练字形分类器。
