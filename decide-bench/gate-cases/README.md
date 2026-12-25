# decide-gate 史記事故回归例（CV4，2026-11-29）

`shiji-incidents.jsonl`：SJ 整理的史記近期事故（ai-team `domain/史記/史記-近期事故清单-供decide-gate回归例-2026-11-29.md`），
每行一格：book、cell（格号，备查，会随重切分变）、u（真源）、category（ai_over_human／misanchored_human／ids_group／damaged_page）、
channel（事故通道／批次）、human、written、expect（block_or_review＝decide-gate 应拦或送审；info_ai_correct＝SJ 复核认定 AI 字才对，只作对照）。
34 册 ids／残页三条的页列格待补（只有 u）。第 6 项 5 格（ai_high_conf_release）已补入。
状态：数据已冻结；decide-gate 读它出「史記回归检出率」的 bench 尚未接（需要史記产物）。

## mj-incidents.jsonl（脉经 1，CV4，2026-11-30，v1：11 格）
脉经 1 的 decide 放错字回归例与对照。每行除上面的字段外带 `vol`、`group`（形近组）、`anchor`（`page`、`bbox`＝`raw_page_px@top-right`、`page_image_sha256`＝册包 `_raw_index.json` 里该页原图 sha256、`page_image_bytes`、`cut_pack`＝取框的冻结包 `…-v01-ren1`）；脉经没有 u 账（`u: null`），格号只备查，重切分后按 `anchor.bbox`＋页图 sha 找格。
- `wrong_admit_ref_lane`（2）、`wrong_admit_context`（1）：金标 `human`，机器曾放成 `written`。要求**不放行，或放行字＝金标**（`block_or_review`）。1:24:11:13 千→干 是 11-29 decide-groups 脉经 wrong_admit=1 的那格（zy，match_ref，整理本「干」文意也通）；另两格是组外放错。
- 12-24 追加 5:33:4:3b（u 13184，`wrong_admit_ref_lane`，第 5 册新切法下框）：金标按看图＋文意定「卿」（`label_origin=ai_vision_context`，不是人裁），机器按整理本放「脚」。脉经 2–6 册有 u 账，这条带 u。
- `keep_admit`（8）：`review_img_need=["*"]` 回放（11-29）里由放对变送审的 8 格。开了对位通道看图把关的书，报这几格放行是否保住；被拦**不算错**（宁可送审），只在 `cases.keep_admit.lost` 里列出。
- 用法：`decide-groups` 抽样时，这些例所在页固定入选（cv `decide_bench/run.py`），避免缺省抽 25 页漏掉；`decide-guards` 在 `--book 99k3i35yww` 下读本文件。注意读**含人裁的现行包**时这些格是人裁字、必然通过，真正量放错要读关人裁重跑的产物（decide／decide-groups）。

## known_exception（CV4，2026-11-30，A20／SJ 定）
- 回归例行里可写 `known_exception`＝没过的原因＋「下次重跑后复测移除」。`decide-guards`（cv 0.10.4 起读）把这类没过例单列进 `cases.known`（指标 `cases_known`），**不算 `cases_bad`**、不拦护栏；没写的没过例照旧算坏。
- shiji-incidents 登记 4 例（史記 10 册现役包是旧产物，人裁／撤放行已落库，要下次重跑后才能复测）：03:126:7:15a、03:138:1:20（人裁已落库，GM4 11-29）、24:197:7:16（圗，SJ-guard-1130）、34:99:8:20a（已撤放行，待审单 034-r2 pi_98ff1eae8c45 等人审）。另（12-01，SJ 复跑 cv 0.10.11）：史記 34 残页类两例 u17914（34:99:8:20a）、u9008（34:49:4:2b）也登 known_exception，待史記 34 用新包重跑后复测移除。换包复测过了就删对应行的 `known_exception`。（12-01 更正：03:138:1:20 的 `known_exception` 加回——bench 读的史記 03 main 包仍是旧 cv0.7.112-…-a2，v0.10.11 重跑包（#20145／#20146）尚未升 main；03 已出过 v0.1、重跑包不升 main；史記 03 下次正式重跑出新 main 后再删。）

## 全唐文新册（CV4，2026-11-30）
`qtw-newvol-human.jsonl`：全唐文 031、046 的 100 格人裁（来自 `decide-bench/qtw-new` v0.1.0 active 格），category=wrong_admit_human＝该格不得放行成别的字（不放行，或放行字＝人裁字）。格号取冻结包 key，随重切分会漂（no_cell 计数照报）；`vol` 写全（031、046）。

## 全唐文新册放行抽查（CV4，2026-11-30）
`qtw-newvol-audit.jsonl`（`tools/split_qtw_audit.py` 生成，211 行）：qtw-new v0.2.0 的放行抽查。`category=wrong_admit_audit`（199 格，金标＝`human`，不放行或放行字＝金标；含抽查点错经复核机器字对的 4 格）；`category=audit_bad_char`（12 格＝送审点错 9＋终判放行错 3，`written`＝机器错字，要求不放行或放行字≠错字）。`channel`＝抽样时的通道（送审格写「送审(未放行)」，它们不是放行通道）。终判放行错 3 格（031:40:3:16 七→匕、046:83:4:20a 干→千、046:139:3:11 氏→氐）带 `known_exception`，修后移除。decide-guards 读本文件时另出 `channel_audit`（按通道的 抽到／放行对／放行错／送审／Wilson 95% 上限）。
## 2026-12-01 殿本 `dianben-gold.jsonl`（CV4）
`wrong_admit_gold` 类：人确认的金标字（`human`），不放行不算错，放行就必须＝金标字（宮宫同字）。现有殿本 06 册官宫 43 格（官 38、宫 5），来源见 `char-groups/gold/README.md` 「殿本 06 官宫 guan v2」。读取方式：cv `eval/decide_bench/guards_check.py`（PR 见 cv 仓 `cv4/guard-guan-gold`）。回归例按 u 或格号找格；册名用 11-29 改名后的 `06`。

## incidents-1217.jsonl（CV4，2026-12-17，修复准入门的回归格）
12-17 复盘（ai-team `domain/CV/CV4/定字事故台账/`）起，每个定字事故修复要带一个回归格，用 `anchor`（页号、框、页图 sha256；格号只备查）锁定。本文件按事故累加；取锚用 `tools/anchor_cells.py`。
- v1（2 格）：`hs_reannotate_regress`——汉书整重标后放行字退步（CV3 复盘 #11：跼→躅、筐篋互换），汉书 28:104:3:15（躅）、29:96:8:15（篋）。`expect=block_or_review`：不得自动放行成 `written` 字。`human` 空、`label_origin=silver_prev_release`：金标字未经人点，需人核后补；本版只锁「不得放行」这一条。cut_pack 是取框的包（cv0.11.18，job27629／job27630-a5）；两格在该包里都是 `ref_hint_dissent` 待审，即修复已生效。
- 其余事故（脉经 2:17:1 嵌套键、三国志 02:20:8、史記 08 u21030／20 u22263、全唐文戶、脉经 2:26:12:18 等）锚待补，见台账。

## 2026-12-22 shiji-incidents 两格同步 human-rulings（CV4）
02:184:6:13b human 已→己（按文意，SJ 12-22 定，来源非用户裁定，用户 11-27 点已、已挂网站待审）；03:138:1:20 human 湯→蕩（用户 12-05 网站裁定，human-rulings 0.1.3）。与 human-rulings 0.1.4、shiji-multi 1.0.2 字一致。03:138:1:20 的 known_exception 仍在（bench 读的史記 03 main 包仍是旧产物）。

## 2026-12-25 noref-bar-1225.jsonl（CV4，无整理本字的一二三闸）
158 格各书线看图标注集（不是人裁，`label_origin=book_line_vision`）：全上古 110（SGW）、全唐文 15（QTW）、史記 16（SJ）、康熙 8（KX）、殿本 6（ZM）、脉经 3（MJ）。放行字都是「一」，通道 match_solo／group_flow／context／seal／coord_fallback／iron，整理本这一位没有字（部分有页钉坐标同字）。
- `noref_bar_drop`（113）：书线看图判该退（空白或线、残笔、吞两字、不确定）。`expect=block_or_review`＝不得自动放行成「一」。
- `noref_bar_keep`（45）：整字「一」（夹注半格、卷题数字等）。`expect=keep_known_cost`＝cv 闸 `noref_bar`（dev 593cef4a9，CV0 定规则 A）会把其中没有同字整理本的格退待审，这是已知误退，只多一次人审；这类格被拦不算错，只报拦住率。
- `anchor` 只有页号与 `cell_shrink.bbox_page`（含 x 镜像口径，裁图用页宽−x），页图 sha256 待补（册包 `_raw_index.json`）。`feats`＝闸碰到时 cell_shrink 的框高/列中位、宽高比、墨比与旗。
- 比较各版闸的结果与脚本：ai-team `domain/CV/CV4/无参照放行一-清单-1225/`（A：拦住 111/113、误退 25/45；夹注半格形状窄版：101～108／8～13；只退 edge_blob/boundary_ink：13／0）。
