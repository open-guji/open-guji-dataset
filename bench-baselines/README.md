# bench 基线快照

`guji bench run … --publish --baseline` 发到中心库 `bench_runs` 表的基线，这里留一份只读快照（`<bench>/<书>.json`，即 result.json 去掉大块钉子明细），方便不连中心库时对照。**真源是 `bench_runs` 表**：要最新基线用 `guji bench show <bench> --book <书>`；作废的行 status=void，不在这里删改。

更新：基线换了就覆盖对应 json、改下表一行。

## 2026-11-28（CV0；manager #1288 修好 use_human_verdicts 之后在 cv dev 上重跑）

| bench | 书 | 册 | 主指标 | n | cv | run_id |
|---|---|---|---|---|---|---|
| `layout` | 史記 `988g3f0wsu` | 05、20、40 | line_ok_rate = 1.0 | 11 | 0.9.17.dev132+g4496cefa28ab | `layout/988g3f0wsu/20261128-111629-b093f30a` |
| `decide` | 史記 `988g3f0wsu` | 03 | wrong_admit = 0 | 2951 | 0.9.17.dev142+g437b14ba3d6c | `decide/988g3f0wsu/20261128-132116-1c60d2b0` |
| `decide` | 殿本（四庫全書總目） `96mid1ogzk` | vol01 | wrong_admit = 1（护栏要求 0，status=regressed） | 1114 | dev+gdcdac92abf69 | `decide/96mid1ogzk/20261128-133305-4651cb1d` |
| `decide-gate` | 史記 `988g3f0wsu` | 03 | detect_rate = None | 2937 | 0.9.17.dev142+g437b14ba3d6c | `decide-gate/988g3f0wsu/20261128-145229-ab1da97c` |
| `decide-gate` | 殿本（四庫全書總目） `96mid1ogzk` | vol01 | detect_rate = 0.0 | 1026 | 0.9.17.dev144+gb7a637c72400 | `decide-gate/96mid1ogzk/20261128-162236-12b5da89` |
| `llm-context` | 殿本（四庫全書總目） `96mid1ogzk` |  | llm_accuracy = 0.27 | 100 | 0.9.17.dev142+g437b14ba3d6c | `llm-context/96mid1ogzk/20261128-162113-66190f59` |
| `confusable-lm` | 殿本（四庫全書總目） `96mid1ogzk` | vol01 | acc_hard = 0.875 | 154 | 0.9.17.dev144+gb7a637c72400 | `confusable-lm/96mid1ogzk/20261128-164832-448ec942` |
| `context-correction` | 殿本（四庫全書總目） `96mid1ogzk` | vol01 | top1_gain = 0.0131 | 1681 | 0.9.17.dev144+gb7a637c72400 | `context-correction/96mid1ogzk/20261128-165031-8fb52175` |

备注：
- 史記 decide-gate 本册没有错收，detect_rate 为空，守 false_alarm_rate（0）。
- 殿本 confusable-lm、context-correction 要带 `--vol vol01` 才跑（plan 缺默认册，已交对应线补）。
- 殿本 decide（CV4 11-28 在 manager v0.7.12 上重跑，人裁已关）：唯一放错是 vol01:88:6:9b 管→總，根因是书钉 g24 的字形库残留实例（CV3 确认，非成批）；b4 文意精度本机不可信（SIKU-BERT 加载失败），补跑单 #18365 在执行机。
- rough（`decide --arg set=rough`）11-28 重冻结后的第一份基线在 `rough-bench/report.json`（本机跑，文意通道弃权）；发布到 bench_runs 的 run_id 待补。
- 史記的 llm-context、confusable-lm、context-correction 在登记表里没有这本书的金标，不适用。
