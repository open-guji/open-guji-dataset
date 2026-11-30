# cut-foreign：字框带邻字／带框线评测集

归属：CV2（Sheldon 2026-11-30 提「出口闸要能快速验出哪些字框带了边框或上下的字」，定进 cut_gate 做 guardrail、缺省开，cv #2283）。

## 量什么
cell_shrink 给的字紧框里，有没有带进**上下邻字的一截笔画**，或**版框线、界行、污渍**。切错导致半个邻字整块落进格里的不归本集（归 2d 字间切分，cut-lattice／cut-bench）。

## 样本（难例挖掘，不是随机）
四书 cut-bench 冻结页（史記 42、全唐文 053、朱楓林集册 1、脉经册 1），cv dev 现行切法。每书按 cut_gate 外来墨分挑：`nb`（邻字墨比例）最高 ≤25、`out`（框外墨比例）最高 ≤10、横线穿框行数 ≥1 ≤10，加分数低的对照 6。人审页 col_check 单格卡，Sheldon 11-30 点完。数量见 `counts.json`。

因为是难例挖掘，本集**只能量判据的精度（报出来的有几个真错）和阈值的取舍，量不了召回**。

## 第二轮（0.2.0，2026-11-30）
字框质量模型 cellq（四个头：带进邻字 foreign、字被切掉 trunc、并字 merge、劈字 split）在脉经册 1／册 2、朱楓林集册 1 现行产物包上打分，按分数分层挑 84 格（`stratum`：f_hi／f_mid＝foreign 头 ≥0.7／0.4–0.7，t_hi＝trunc 头高，ms_only＝只有 merge／split 头高，heur_only＝只有规则旗报，lowmid、ctl＝对照）。Sheldon 当天点完，并说明口径：**只点大错；上下邻字的微小带入不算，那要靠折线切解决，现在的直线切位已经比较准。**

| 档 | 判错／总数 |
|---|---|
| t_hi | 10／14 |
| f_hi | 9／21 |
| f_mid | 3／21 |
| ms_only | 3／8 |
| heur_only | 1／12 |
| lowmid＋ctl | 0／8 |

84 格里有 10 格第一轮审过（同一个框）：5 格标签不变，5 格由 bad 改成 ok，全是朱楓林集贴边带一条框线的格。所以两轮口径不同，统一用 `major` 字段：

- 第二轮审过的：`major` ＝ 第二轮标签。
- 第一轮 ok：`major=false`。
- 第一轮带邻字档（`stratum=nb`）的 bad：`major=true`（有金标的格里判错的带进墨占比从 10% 起、判好的最多 17%，与第二轮口径一致）。
- 第一轮带框线／横线档（`out`／`hline`）的 bad：`major=null`，待重审，量精度时不计。

## 字段（items.jsonl 一行一格）
`key`（书:册:页:列:slot[sub]）、`book`、`book_id`、`vol`、`page`、`col`、`slot`、`sub`、`page_sha256`、`img_wh`、`bbox_page`（审时卡上的框）、`label`（bad／ok）、`stratum`（nb／out／hline／ctl，挑进来的理由）、`split`、`score_at_build`（挑样时的 nb、out、hline、hl_rows、ink；第二轮另带 `cellq_m5` 四头分数）、`round`（1／2，最近一次审的轮次）、`major`（true／false／null，见上）、`label_round1`／`stratum_round2`（两轮都审过的格才有）。

## 初步结果（第一轮，cv #2283 缺省阈值）
| 旗 | 史記 | 全唐文 | 朱楓林集 | 脉经 |
|---|---|---|---|---|
| nb≥0.1（带邻字） | 17/25 | 8/11 | 2/13 | 5/25 |
| out≥0.03（带框线／污渍） | 1/10 | 1/13 | 6/10 | 6/10 |
| hl_rows≥3（横线穿框） | 0 | 0 | 9/14 | 0 |

分子＝人标 bad，分母＝该旗报出的格。另：脉经第 2 册 MJ 人标切错 10 格（decide-bench/book-human/99k3i35yww/v2-clean-1130）旗抓到 6 格，漏的 4 格是整块切错。

## 局限
- 框随切分变：key 里的列、slot 只是审时位置，比对用 `page_sha256`＋`bbox_page`（与新框 IoU 配对）。
- 汉书没进（本轮 bench 拉不下来）、殿本没做。
- 第二轮的框来自各册现行产物包（不是 cut-bench 冻结页），`page_sha256` 是当时拉下的原图页 png 的 sha256。
- `split=blind` 的格（78 格，major true 17／false 61）不进任何训练；cellq 模型训练只用 tune 份，且脉经册 2 的格整册留作测试。
