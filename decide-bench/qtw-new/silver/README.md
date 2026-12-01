# qtw-new/silver：全唐文 031/046 放行格银标抽查（v0.3.0，2026-11-30，CV4）

**这是什么**：对 031/046 非 match_ref、非人裁、非文意格（文意格 CV3 另判）的放行格，先用 Claude Sonnet 5.5 只看单字裁图盲读（不给机器字），把读字与机器字（经 cv 语义异体表折算）不同的格交人看，另混排少量模型同意的格做 audit。页型 review-pages `char_grid`（全对点错），Sheldon 于 2026-11-30 标，2026-11-30 收回（Artifact 页 Lt5sm4aV9nAvH1zbQsRaPY，75 格）。

**键**：与 qtw-new 一致，按原图框＋页图 sha（`anchor`），全唐文无 u 账；不挂格号以外的东西。
**字段**：`machine_char`、`channel`、`stratum`（diff＝模型读字不同、去纯异体后；agree_hi＝模型把握≥0.85 同意；agree_lo＝把握<0.85 同意）、`stratum_weight`（该层总格数／本页抽到数，diff 层全取＝1；agree_hi 443/10，agree_lo 209/10）、`model`（盲读字、把握）、`human.verdict`。

**verdict 含义**（页上没点＝没裁决，不是「对」）：
- `machine_wrong`：Sheldon 点了「不对」（页上没填真字，`true_char` 空，模型读字仅供参考，不是金标）。
- `machine_ok`：Sheldon 点了对（含翻页确认）。
- `no_verdict`：页上没有存档（75 格里 25 格）。可能是没看到，也可能是认不准的罕用字（𠋫、𡨥、𦫵 等簇整簇没有记录），**不能当作对**。

## 数
| 层 | 格数 | machine_ok | machine_wrong | no_verdict |
|---|---|---|---|---|
| diff | 55 | 26 | 10 | 19 |
| agree_hi | 10 | 6 | 0 | 4 |
| agree_lo | 10 | 8 | 0 | 2 |

`machine_wrong` 10 格：rare_ref 勲×5（模型读「動」）、witness3 勇（模型「男」）、畝（模型「畋」）、vis_ruling 匕（模型「七」）、group_flow 土（模型「主」）、閒（模型「間」）。注意 勲 五格集中在 046 的 rare_ref，疑似一类问题。

## 怎么用 / 不能怎么用
- 这批**不是**放行错率的无偏估计：diff 层是模型挑出来的，且 19 格无裁决；统计各通道放行错率时必须用 stratum_weight 加权，并注明**排除**：模型读不出的 66 格（`unread-66`，未交人；rare_ref 22、ref_lib 16、match_replace 11、witness3 7、match_solo 4 …）、752 格未抽到的 match_replace、以及本页 no_verdict 的 25 格。
- 模型同意层 audit：高把握 6 格、低把握 8 格，人裁 0 错（n=14，95% 上限约 20%），只能说明没发现漏错，量不出漏错率。
- 模型盲读结果与读不出清单、全量 837 格判读见 ai-team／项目文件 `a24/qtw-silver-1130/`（费用约 2.4 美元）。
