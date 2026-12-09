# gold-random：3d 字框好坏随机分层金标（v1，2026-12-09，Book）

CV3 申请的整册口径金标（设计与抽样见 ai-team `domain/CV/CV3/3d-random-gold-design-1209/`）。592 格：史記 42、脉经 1、全唐文 053，按 cellq_v2 四头最大分分 s0 <0.05、s1 0.05–0.3、s2 0.3–0.7、s3_ft ≥0.7（foreign/trunc 为主）、s3_ms ≥0.7（merge/split 为主）。估总体按 `weight`（＝stratum_pop／n_stratum）加权。

## 标法
- 框用抽样清单里的 `bbox_page`（与分数同包：史記 cv0.10.27-…-pin81、全唐文 053 cv0.9.4-…-qtw053-v96、脉经 1 cv0.9.11-…-cover8），原图从中心库取，x 镜像（W−1−x），≥1 倍逐格看，盲判（不看算法分）。
- `label`：good＝框内是一个完整字；bad＝带入邻字 foreign／被切 trunc／并字 merge／劈字 split／框线或空白 line。`bad_type` 只在 bad 时有。
- `label_origin=human`：60 格（拿不准 13＋AI 判坏但把握中等 47），Sheldon 在 Book 标注页逐格点选，2026-12-09 读回 60/60。其余 532 格 `label_origin=ai`（Book 1 倍图盲判，`ai_conf` 记把握度）。
- human 与 AI 比：60 格里 AI 判坏 47 中 4 格 human 判好；13 格拿不准里 human 判好 2、判坏 11。坏类型 33 格与 AI 的类型不同，以 human 为准。
- 全唐文 053 册 85 页第 1 列的 6 个 `line` 坏格是空白框线，Sheldon 注：部分是印章。
- `u`：来自中心库 `feedback/uid/<册>.jsonl`；6 格查不到、8 格在账上多份切分里 u 不一致，留 null，只靠 `key`＋`bbox_page`。

## 层内结果（好／坏）
| 层 | pop 总体 | 样本 | 好 | 坏 |
|---|---|---|---|---|
| s0 | 见 items | 180 | 179 | 1 |
| s1 | | 120 | 116 | 4 |
| s2 | | 155 | 144 | 11 |
| s3_ms | | 85 | 54 | 31 |
| s3_ft | | 52 | 30 | 22 |

坏格类型（全部 592 格）：foreign 27、trunc 23、line 7、split 6、merge 6（其中 AI 判的 15 格坏未经人看）。
注意：s3_ft 层 AI 与算法分基本一致，但 s0 层仍有 1 格坏、s1 层 4 格，漏检率上界看 s0/s1。
`img/` 是单字块冻结图（字框外扩 6 px）。
