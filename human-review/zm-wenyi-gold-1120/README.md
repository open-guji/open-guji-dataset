# human-review/zm-wenyi-gold-1120

殿本（96mid1ogzk）12 个形近字组的人裁金标，ZM 线 2026-11-20 用来回测「AI 文意判字」。v1.1.0，917 格。

- 来源：前 20 册人裁 889 格，加 Sheldon 快速确认页 28 格（后者含 21 册以后的格）。标的人是前 20 册的人裁和 Sheldon，不是 AI（label_origin=human）。
- 字组（格数）：日曰 179、己已巳 140、予子于 81、千干于 74、聞間問閒 66、宫官 57、木本 52、戌戊戍 52、入人 51、二一 50、而面 45、末未 42（含快速页，见 metadata.json group_counts）。
- 口径：己已巳按文意录；其他组刻形与文意一致，刻形分不出时走文意；异体字不归这里管（用户 11-20）。
- 挂锚：u（稳定格号）＋页图 bbox＋页图 sha256，旧格号只作 cell_key_at_labeling 留底。
- 状态：active 916，stale 1。v1.0.0 有 15 格 stale（职名页等改过号，账上没有 u 或 u 挂偏），v1.1.0 按前后各 6–10 字上下文在现文里找唯一一格重键，其中 14 格重键成功（anchor.rebind=context_match，且该格字在本组内）。剩下 1 格（vol06 第 51 页 5 列 3 字，金标「官」，现文是「朝」，上下文就在这格）金标疑记在错格上，保持 stale，不进评测，待 ZM 核。
- 另有 6 格金标字与现文字不同（多为宮/宫、戌/戍 一类刻形与整理本不同），已在 metadata.json 记数。
- 用途：4b 上下文裁决、AI 文意判字的回测；放行规则回测时按 group 分层报。

## 目录（v1）
- items.jsonl：917 行，每行一格（id、expected.char、input 上下文各 20 字、anchor）。
- metadata.json：版本、数量、book-text commit、重建命令。
- u_table.tsv：旧格号→u 对照表。
- source/items-20261120.json：11-20 当时的源快照（含另 494 格未标待审项，kind=pend，本集不用）。

## 重建
`python scripts/build_zm_wenyi_gold_1120.py --book-text <book-text 检出> --out human-review/zm-wenyi-gold-1120/v1`
u_table.tsv 重建：对 source 里每个 key 跑 `guji uid show <册> --cell <旧格号> --json`，取 `u`。

AI 当时的判字结果（res_c20/res_c40）不放这里，在 ZM 项目文件 zm/ai-wenyi-20261120/ 和 ai-team domain/文本/第三步text/各书经验/殿本-ZM.md。
