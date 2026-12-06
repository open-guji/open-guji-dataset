# qiangan 千干（全唐文，Sheldon 盲标，2026-12-06，v1）

- `items.jsonl`：29 格，`src=human`、`label_origin=human`。千 19、干 9、看不清 1（`status=uncertain`，`char` 为空，不进准确率）。
- 来源：Book 盲标页，Sheldon 本人逐格点「千／干／看不清」，**页上不显示 AI 字**；格选自全唐文千干 A 档（AI 推翻字形库首位）：20 格 AI 字千、10 格 AI 字干，打乱顺序，其中 q07（081:91:7:14）未点，故 29 格。
- q13（097:169:2:6）原点千，Sheldon 本人 12-06 07:01Z 更正为干，items 里记干，`by` 注明；原始点选 json 在 ai-team `domain/GM/GM3/千干与ref_gap分析-1206/盲标结果/picks/`（q13.json 为原点，q13-更正-人裁干.json 为更正）。
- q30（028:150:8:3，「安叔【?】折獄」，人名）：人点干，库首位也是干，AI 判千；Book 认为文意定不了，记人点的干，使用时可当「有争议」处理。
- 字段同 `riyue`：`book vol u cell char group src label_origin status by at version split`，加 `pick_id`（盲标页题号）、`anchor`（`content_sha`＝页图 sha256，`bbox`＝原图像素框 raw_page_px@top-right，`cut_pack`＝取框用的产物包）。`u` 来自 uid 账（册内号）。
- 用途：量「千干按文意放行」的 AI 字对人裁。结果：人裁＝AI 字 26/28（q02 看不清不计；q13 更正后 27/28，仅 q30 一格不一致）；人裁＝字形库首位：q13 更正前 2/28、更正后仅 q30 一格（1/28），说明库首位在千干上没有信息。
- `split` 留空：29 格不足 30，不当 test，只作种子金标；累计 ≥30 格再定。
