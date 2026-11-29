# char-groups/gold：字组定向金标（史記，CV4，2026-11-29 起）

来源：SJ 形近字线 2026-11-29 整理（ai-team `domain/史記/史記-形近字看图判定-2026-11-29/`）。字段：`book vol u cell char group src split by at note`（`u` 是该册内格的稳定号，`cell` 是 册:页:列:格）。

| 文件 | 含义 | 能干什么 |
|---|---|---|
| `items.jsonl` | **金标**：`src=human`，Sheldon 看图页核对模式逐格确认（jisi 15、riyue 15，AI 判字 30/30 对） | 当 test 金标，量放错字 |
| `silver.jsonl` | **银标**：`src=vis`，Claude 放大看图判（sui 44、guanm 16、riyue 66 的「字」＝当时字＝参校字），非人确认 | 只作 dev 参考与翻转清单里的对照，**不进 test、不当金标报准确率**；guanm 把握中等，待 Sheldon 抽查 |
| `undecided.jsonl` | 肉眼分不出刻形（yinv 12、can 13），`char` 为空 | 只记格号，不当标签 |

- riyue 66 格没有逐格人判，`char` 是当时字（＝参校字），仅「按整理本走的候选」，别当金标。
- Sheldon 11-26 暂归一 歲／關／陰／參，11-27 日曰、己已巳只做文意不做字形区分：这些组的刻形标签暂不用于字形判法，用来量「退出 group_flow 后按整理本走」是否更对。
- 人确认的格再攒到每组 30–50 格才能出 test（整体方案第十一节）；标注暂停中（Sheldon 11-27），本目录只收已有的。

## 全唐文 wu 嗚鳴、ci 刺剌（CV3 标注页，Sheldon 人裁，2026-11-29 入）
- `wu/items.jsonl` 48 格、`ci/items.jsonl` 50 格：`src=human`，全唐文 001–030（v0.1 册），split 留空。机器银标（seed_admit）与人裁 100% 一致；「其他」类 char 是干扰字（鴻、鴨、利、羽、則）。
- 每行带 `stratum`、`stratum_weight`（层内总数／抽中数，可估总体）和 `silver`。`u` 暂空：全唐文没有 u 账，补 u 时按 `cell` 回填。
- 卡与原始裁决：ai-team `domain/CV/CV3/标注页-2026-11-29/`。

## 全唐文 hou 候侯𠋫（CV3 标注页，Sheldon 人裁，2026-11-29 入）
- `hou/items.jsonl` 50 格（全唐文 031/046，split 按 bench3b：046=test、031=dev），`src=human`，`u` 暂空。组内 39 格银标对 38，046:95:9:13 银标𠋫、人裁候。
- 候 只有 6 格，不足 10，待补；俟等其他字作干扰（char 为实际字）。徒徙 tx 只标 14/64 未入库；之矣 Sheldon 认为不是形近字，不入 gold。
