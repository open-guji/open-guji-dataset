# decide-bench/gm3-gc-gold-1204 v1（1.0.0）：3a 放行规则 G/C 档人标金标

2026-12-04（洛杉矶）人标 12 格：史記 4、全唐文 4、殿本 3（含 uncertain 的 2 格）。来由：3a 放行规则 bench（guji-manager `doc/3-文意与知识/bench登记表.md`）里，G/C 档放宽要先有 ≥30 格零错金标；这批是第一批「AI 与人裁不同」候选，经 Book 排队的人标页（≤15 分钟一批）看图定字。

| 结果 | 格数 | 说明 |
|---|---|---|
| 定字（status=active） | 10 | 大、不、行、巴、宫、搉、嗚、天、宋、二；其中殿 01:56:8:-1 人标天，与 AI 同 |
| 看不清（uncertain，expected.char=null） | 2 | 史記 35:24:4:6b；全唐文 030:153:1:9（人标备注「切分错」，已转 CV0），都不作金标字用 |
| 剔出 | 2 | 史記 07:54:3:10 人标页未标；08:11:3:17 戍/戌 是文渊阁混用字组，只能靠文意，不当 3a 的 G/C 金标（用户 12-03），人标得「戌」仅记在 metadata.excluded，混用组怎么处理等用户另定 |

- **数量远不够放宽用**：active 只有 10 格，离 ≥30 格零错还差 20 格；放宽 G/C 档的门槛仍走 Book → Sheldon。
- 来源与人：人标页由 Book 排队，标注人以 Book 记录为准（`labeler` 字段如实写了这一点）；日期 2026-12-04；人标真值由 Book 经协调者转给 GM3，原始标注结果目录在 Book 项目文件 gm-flow/gc-result/（本仓读不到）。
- 锚：`anchor.u`（册内字格永久编号，必须与 `anchor.vol` 一起用）、`page_image_sha256`＋`page_table_rev`（取该册页表该 rev 里这页的原图，URL 为 `https://blob.open-guji.com/sha256/<sha[:2]>/<sha>.png`）、`bbox`（事件 anchor.bbox，格框，`raw_page_px@top-right`：原点页右上，x 向左增大，裁图时 x→W−1−x）。`cell_key_at_labeling` 只备查。
- 注意：人标图画的是**格框**（不是字框）；CV0 规矩是单字图画字框（外扩 4px），下批改用字框。格框偏的格（如戌长钩超出格高）看 crops 时留意。
- `input.ai_char`：AI 当时判的字；`input.previous_human_char`：此前已落库的人裁字（均与本次人标不同或需复核）。machine/ref 首选字这批没取到（产品包云端取不到），不在本集里。
- crops/：当时给人标的裁图（外扩 48px、含上下各一格、红框）。
- 重建：`python scripts/build_gm3_gc_gold_1204.py <meta5.json> <crops 目录> decide-bench/gm3-gc-gold-1204/v1`（meta5.json 与裁图在 ai-team `domain/GM/GM3/P3-A-人标候选-2026-12-04/`）。
