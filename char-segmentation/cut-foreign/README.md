# cut-foreign：字框带邻字／带框线评测集

归属：CV2（Sheldon 2026-11-30 提「出口闸要能快速验出哪些字框带了边框或上下的字」，定进 cut_gate 做 guardrail、缺省开，cv #2283）。

## 量什么
cell_shrink 给的字紧框里，有没有带进**上下邻字的一截笔画**，或**版框线、界行、污渍**。切错导致半个邻字整块落进格里的不归本集（归 2d 字间切分，cut-lattice／cut-bench）。

## 样本（难例挖掘，不是随机）
四书 cut-bench 冻结页（史記 42、全唐文 053、朱楓林集册 1、脉经册 1），cv dev 现行切法。每书按 cut_gate 外来墨分挑：`nb`（邻字墨比例）最高 ≤25、`out`（框外墨比例）最高 ≤10、横线穿框行数 ≥1 ≤10，加分数低的对照 6。人审页 col_check 单格卡，Sheldon 11-30 点完。数量见 `counts.json`。

因为是难例挖掘，本集**只能量判据的精度（报出来的有几个真错）和阈值的取舍，量不了召回**。

## 字段（items.jsonl 一行一格）
`key`（书:册:页:列:slot[sub]）、`book`、`book_id`、`vol`、`page`、`col`、`slot`、`sub`、`page_sha256`、`img_wh`、`bbox_page`（审时卡上的框）、`label`（bad／ok）、`stratum`（nb／out／hline／ctl，挑进来的理由）、`split`、`score_at_build`（挑样时的 nb、out、hline、hl_rows、ink）。

## 初步结果（cv #2283 缺省阈值）
| 旗 | 史記 | 全唐文 | 朱楓林集 | 脉经 |
|---|---|---|---|---|
| nb≥0.1（带邻字） | 17/25 | 8/11 | 2/13 | 5/25 |
| out≥0.03（带框线／污渍） | 1/10 | 1/13 | 6/10 | 6/10 |
| hl_rows≥3（横线穿框） | 0 | 0 | 9/14 | 0 |

分子＝人标 bad，分母＝该旗报出的格。另：脉经第 2 册 MJ 人标切错 10 格（decide-bench/book-human/99k3i35yww/v2-clean-1130）旗抓到 6 格，漏的 4 格是整块切错。

## 局限
- 框随切分变：key 里的列、slot 只是审时位置，比对用 `page_sha256`＋`bbox_page`（与新框 IoU 配对）。
- 汉书没进（本轮 bench 拉不下来）、殿本没做。
