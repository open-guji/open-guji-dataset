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
- 候 只有 6 格，不足 10，待补；俟等其他字作干扰（char 为实际字）。徒徙 tx 64 格全部标完（v2）；之矣 Sheldon 认为不是形近字，不入 gold。

## 存档口径与版本（CV3，2026-11-29，Sheldon 定金标存档要求）
- 标注页（Artifact）只是收集工具，**本目录才是存档**；bench 读这里冻结的版本，不读本机临时文件。
- 每行除旧字段外加：`anchor`（不随切分变的键：`book vol page page_img content_sha`＝原图页 sha256、`space: raw_page_px@top-right`＋`bbox`＝原图像素框，x 从页右边量；`cut_pack`／`cell_at_cut` 只记当时是哪次切分的哪一格，重切后不作身份）、`label_origin`、`status`、`labeled_at`（逐格点选时刻，UTC）、`version`。史記另有 `u`。
- 版本：wu、ci、hou **v1.1**（v1＝CV4 #145／#147 入的原样，v1.1 只补上述字段，`char` 一个没改）；tx **v2**（v1＝14 格，v2＝64 格全标，原 14 格裁决未变）。

| 组 | 书／册 | 格数 | 谁标、何时 | 状态 |
|---|---|---|---|---|
| wu 嗚鳴 | 全唐文 001–030 | 48 | Sheldon，2026-11-29 | 组内银标 100% 对 |
| ci 刺剌 | 全唐文 001–030 | 50 | Sheldon，2026-11-29 | 组内银标 100% 对 |
| hou 候侯𠋫 | 全唐文 031（dev）／046（test） | 50 | Sheldon，2026-11-29 | 组内 38/39；候 6 格待补 |
| tx 徒徙 | 史記 04（dev）／05（test） | 64（dev 36／test 28） | Sheldon，2026-11-29 | 组内 52/52 与银标一致；test 徙 12、徒 6 |

## 全唐文以外：史記 tx 徒徙（CV3 标注页，Sheldon 人裁，2026-11-29 入，v2）
- `tx/items.jsonl` 64 格：组内 徙 35（dev 23／test 12）、徒 17（dev 11／test 6），与银标全一致；「其他」12 格（银标 従 10、役 1、從 1）。`u` 有值。
- 成员格数：徒 17 ≥10、徙 35，够准入下限；test 18 格组内（不到 30），作临时 test，正式准入还要补格。
- 裁图修过一次（原先左右各放宽 12% 带进界栏竖线，改为左右不放宽），14 格裁决在修前修后都保留。

## 不在 gold 的同批标注
- 之矣 23 格：`char-groups/labels/zhiyi-shape-2026-11-29/`，之矣已移出形近字组（cv #2199），只备查。
- 殿本 unified 按页重绑抽样 50 张：`char-groups/labels/unified-rebind-check-2026-11-29/`。
## 全唐文 ci 刺剌 全量网格 480 格（字形线，Sheldon 人裁，2026-11-24 标、11-29 入）
- 并入 `ci/items.jsonl`（与 CV3 抽样 50 格重叠的 38 格字一致，不重复）：全唐文 003–030 册里 剌（19）、刺（461）**全部 480 格**，Sheldon 在聚类网格页逐格确认，464 格＝格下标的字，16 格不对（剌刺二选一，改成对方字：13 刺→剌、3 剌→刺）。`stratum=全量网格`、`stratum_weight=1.0`（全量，不是抽样），`silver` 是格上原标的字。
- `u` 来自 `guji uid table <册>`（旧格号→u，全唐文已有 u 账）；cell 仍保留作人读。
- 原始标注 JSON：QTW 项目共享盘 `qtw-tools/异体组刻形-5a-1124/剌刺-Sheldon网格标注-480格.json`（ok／bad／bad_to）。

## 第二批：rr 人入八、guan 官宫、dt 大太（CV3 标注页，Sheldon 人裁，2026-11-29 入，v1）
| 组 | 书／册 | 格数 | 组内与银标 | 备注 |
|---|---|---|---|---|
| rr 人入八 | 史記 04（dev）／05（test） | 43（人 16、入 15、八 10、看不清 2） | 41/41 | `u` 暂空，身份看 `anchor` |
| guan 官宫 | 殿本 04（test） | 40（官 20、宫 9、其他 8、看不清 3） | 29/29 | 殿本宫宮归一，宮 点宫；册号已按 #163 写 `04` |
| dt 大太 | 全唐文 031（dev）／046（test） | 50（大 22、太 20、其他 8） | 42/42 | 图用 bench3b 冻结 char_patch |
- 「看不清」记 `char: null`、`status: uncertain`，不进准确率。「其他」类 `char` 记「其他」（页上没让写实际字）。
- 卡与原始点选：ai-team `domain/CV/CV3/标注页-2026-11-29/`；成员格数：rr 八 10、guan 宫 9（差 1 到 10）。

## 补准入：dt 大太、guan 官宫（CV3 补准入标注页，Sheldon 人裁，2026-11-30 入，v1.1）
- 为凑够正式校准表准入（每组 test ≥30、成员各 ≥10）补标，行 `version: v1.1`，原 v1 行一个没改。
- dt：全唐文 046 补 12 格（大 6、太 6），全部 `split: test`；dt 共 62 格，test 组内 40（大 20、太 20）。
- guan：殿本 06 补 7 格（官 4、宫 3），`split: test`。06 是 bench3b 的 fit 册，这 7 格拟合时排除、只进 test；guan 共 47 格，test 组内 36（宫 12、官 24）。
- 19 格人裁与银标（seed_admit）全一致；图用 bench3b 冻结图（dt 046 char_patch、guan vol06 原图块 r.png），已排除已在 gold 里的格。
- 卡、出页脚本与原始点选：ai-team `domain/CV/CV3/标注页-2026-11-30/`。

## 2026-11-30 补字格永久编号 u（CV3）
- 按 CV0 11-30 自查要求，给原先只挂锚点（页图 sha＋原图框）的行补 `u`（行顶层 `u`，`anchor.u` 同值，`u_src` 写来源）。来源：中心库字格身份账 `feedback/uid/<册>.jsonl`（史記、全唐文、殿本 siku-zongmu，2026-11-30 拉取），按当时格号 `cell` 查；同一格在账上多份切分里 u 一致才填。
- 核对：已有 u 的 tx 64、ci 493 用同法查回，557/557 一致。
- 标签一个没改，版本号不变（只加键）。
- 补 u：wu 48、hou 50、rr 43、guan 47、dt 62（全部）。
## 史記 mn 蒙𫎇、sui 嵗歲、日曰 ai（CV4，2026-11-30 入，v1）
| 组 | 格数 | 谁标 | 备注 |
|---|---|---|---|
| mn 蒙𫎇 | 60（蒙 34、𫎇 26） | Sheldon 2026-11-30，快审页（字形聚类、全对点错、看刻形） | 点「不对」1 格 |
| sui 嵗歲 | 54（嵗 39、歲 15） | 同上 | 点「不对」15 格；机器歳 6 格没上页 |
| riyue `ai.jsonl` | 45（曰 20、日 14、待人确认 11） | **大模型 claude-opus-5-5 按文意判（label_origin=ai，不是人裁）** | 带图＋前后 12 字；conf≥0.8 记 `status=active`，其余 `pending_human`（char 空）已另出小页请 Sheldon 确认；在已人判 15 格上 13 一致、2 个不一致的 conf 为 0.6、0.3 |
- 全部带 `u`、`anchor`（页图 sha、bbox）；分层取样，`split` 留空，不能当总体估计。ai 行只当 dev 参考，Sheldon 确认后再并入 `items.jsonl`。
- 大模型花费：60 格一次调用，输入约 1.4 万 token、输出约 2 万 token（含思考），按 Opus 档位每百万 15／75 美元粗估约 1.8 美元（非账单实数）。
