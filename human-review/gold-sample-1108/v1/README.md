# human-review/gold-sample-1108 v1（逐格定字·金标抽样，试点 7 格）

- **来源**：GM4（原 A32）出的审阅页「逐格定字」（Artifact `6f8e1036-98e0-40f9-a572-80b35add1fbe`，模板 gold_sample 1.2.0）。页内标注 11-30 从 Artifact db `labels` 读回，快照在 `source/page-data.json`（页内图没入库，只留文字信息）。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon，`label_origin: human`。
- **日期**：2026-11-08 03:24–03:25 UTC（11-07 PST 晚）；每条 `ts` 是点按时间。
- **规模**：7 格（页数 7，每页 1 格），全部殿本（`siku-zongmu`）rebind7 后的现格。**试点**：7 格共点了约 20 秒，6 条是直接接受预选字，只有 vol04 一条改判，**不能当总体错误率估计**。
- **量的是**：4 定字之后的人裁复核；不挂具体小步，主要给人裁字与现产物是否一致做对账参照。

## 口径

- 前 5 条（vol79 31:8:21a、vol82 251:6:14b、vol87 157:4:12a、vol88 23:3:8b、vol96 186:8:13b）：旧键在 rebind7 里页号后移（如 vol79 32→31，同列同格），页上问「现格的人裁字对不对」，`expected.char` 是点定的字。
- 后 2 条（vol04 217:3:6、vol05 186:2:9）：旧事件是「切分缺陷：字被截断」，没有人裁字。vol04 点「错」并给「占」（预选 阽，阝被截只见占，见 ai-team 第8轮修复清单）；vol05 点 有（＝预选）。页上「对／错／看不清」的含义在这两条上是反的，vol05 的点法无法确定标的是「字」还是「仍截断」，所以 `status: uncertain`（评测应跳过）。
- 条目的 `input.cur_ref` 里 vol87 是 `□`：参校本此处无字，不是漏数据。

## 锚（缺口，要说明）

`anchor.key`＝rebind7 现格号，`anchor.old_key`＝旧键；**`u`、`bbox`、页图 sha 本次没换算**（要查中心库，本线程未取得中心库查询），三项留 `null`。键是 rebind7 之后的格号，重切会挂到邻格，使用前先按 S12 换成 u 或页坐标。**待 ZM 补**：由 ZM 补 #181 时一并补上 u、bbox、页图 sha，并把册号换成新写法（vol79→79），出 v2，不改 v1。5 条人裁字在中心库的原事件见 ai-team `domain/文本/字格永久编号u/GM2-有账册人裁无u-2026-11-25.tsv`（批次 H-newchar-1027-2，事件文件 A32-rebind7-subcells-2026-11-08），事件 payload 里有 anchor，可据此回填。

## 与殿本孤儿人裁批次的关系

**不是**。ZM 11-28 的孤儿人裁批次（H-orphan-vol01-001-r5 4 条、vol02-002-r3 2 条、vol05-005-r8 1 条，共 7 条）是 vol01 1:9:*、vol02 1:1:*、vol05 139:5:21 的 `seed_admit` 事件；本集 7 格是 vol79/82/87/88/96/04/05 的 rebind7 格，格号一格不重合。数量同为 7 只是巧合。

## 重建

`python scripts/build_gm4_gold_sample.py human-review/gold-sample-1108/v1`（只读 `source/page-data.json`）。以后再标，出 v2，不改 v1。
