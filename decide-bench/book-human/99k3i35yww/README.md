# decide-bench/book-human/99k3i35yww：《脉经》人标金标收存（v0.1.0）

量的是 **3a 字形库匹配**和**定字收尾 `char_decide`**（字对不对），另带切分错标记（`seg`，给 2d／2e 参考）。只有《脉经》一部书（ws `99k3i35yww`，内阁文库藏明翻刻宋嘉定何大任本）。

**来源与口径**：Sheldon 本人在 MJ 项目各张 Artifact 标注页上点的人裁（2026-11-18 至 11-29），以及这些标注回流进中心库后的人裁事件、人裁字形刻例。2026-11-29 按用户新规（金标当天进 dataset、键挂不随切分变的键）由 MJ 一次补存。**都不是随机样本**：快审页按「待审」「补字形例」挑格，只能比较算法、不能估全册错率。

## 子目录

| 目录 | 条数 | 稳定键 | 内容 |
|---|---|---|---|
| `v2-quick-1129/` | 40 | `(book=2, u)` | 第 2 册快审页（[artifact](https://claude.ai/artifact/78FBPdYTmadgTKSojM3W83)，`labels` 集合）当前快照：字 23、切分错 14、看不清 3。`raw-labels.jsonl` 是 42 条原件 |
| `vol1-u/` | 1,558 | `(book=1, u)` | 中心库第 1 册人裁事件里带 u 的（`*~u` 迁移批＋网站校对票＋11-27 亲裁），同一 u 取最后一条；`source_events` 列出全部事件 |
| `events-no-u/` | 2,084 | `patch_sha`（2,037）／仅旧格号（47） | 中心库无 u 的老人裁：第 2–6 册 11-18 快审与码位组（`H-cold-0N-1118q`、`H-cp-*`、`H-cpq-*`），加第 1 册没迁上 u 的 57 条 |
| `glyph-human/` | 3,515 | `patch_sha` | 中心库本书字形库 `glyph_instances` 里 `label_status=human` 的刻例（字块图按 sha 存 R2） |
| `artifact-only/` | 217 | 仅旧格号 | 标注页里有、但中心库人裁事件按格号找不到的标注：多是「不对」（`wrong` 77）、「切分错」（`seg` 51），以及 11-20 字形快审表 77 格整页确认（[QJtDPdiT…](https://claude.ai/artifact/QJtDPdiTn3i1S5Fh8Z8uhR)）没落事件 |
| `v2-quick-1130/` | 142 | `(book=2, u)` | 第 2 册 cv 0.10.2 重跑后按簇快审页（[artifact](https://claude.ai/artifact/SmFGcdVaembogFpgc5hpzr)，`cards` 集合）：定字 133、看不清 9。用户审到一半停（切分问题多），其中 61 格所在列被 seg check 标出，`status=uncertain`；`raw-cards.jsonl` 是原件 |
| `v2-clean-1130/` | 138 | `(book=2, u)` | 第 2 册 cv 0.10.5 新 main 上只取 seg check 未标列的待审格（[artifact](https://claude.ai/artifact/JuW3VCChPK9uiwiLLwAdR9)，`cards` 集合）：两可＋认字 38 格（定字 35，其中改字 11；「错」3＝机器字错没给正字，`verdict=wrong`）；大模型先判的 100 格人看过：照大模型 82、看不清 8、切错 10 |
| `v2-look6-1202/` | 6 | `(book=2, u)` | 第 2 册 6 格异体抽检页（[artifact](https://claude.ai/artifact/8uDAudXuBuAmBhHpbkxPVf)，`review` 集合，char_grid 1.4.1）：MJ 看图写的 level=ai 裁定交用户复核，确认 5（爲×2、蓋、虵、陷）。第 6 格 u 6278（2:26:12:18）用户判「鼠」不对，12-02 05:29Z 确认是「䑕」（0.2.4 补入，与 0.2.3 同批）；`raw-review.jsonl` 是原件 |
| `v2-trial2-1203/` | 26 | `(book=2, u)` | 第 2 册试读页 26 格（[artifact](https://claude.ai/artifact/KNjFG8A23JqXLJTgEZLn7n)，`review` 集合，char_card 1.6.7，pins5 包）：用户全点 26/26——选字 19（其中与页面候选不同 8）、切分有问题 6、看不清 1。**不是随机样本**：避开 seg check 可疑列后挑的难字。`bbox_xywh` 取标注时（pins5 包）的格；其中 6 格点后经 CV2 复核确有切分错并重钉（22:2、30:5、7:8、6:2、18:10）。**2:18:10:1b 注意**：用户选「肺」，但点选时该格框被切坏，重钉后该格实为「肘」，用此条当字金标前须用户重核（已由 `v2-scatter-1203` 在新框上重判为「肺」） |
| `v2-scatter-1203/` | 2 | `(book=2, u)` | 脉经第 2 册 18:10 并排小注 1a/1b（零散重判页，CV0 调度）：用户选「肺」「肺」。1b 为 pins6 重钉后新框上的重判，取代 `v2-trial2-1203` 里 2:18:10:1b（点选时框被切坏）的那条。**不是随机样本** |
| `ai-ctx-1130/` | 211 | `(book=2, u)` | 大模型（claude-opus-5-5）按上下文判的文意类待审，`label_origin=ai`、`status=ai_unverified`，**不是人裁，不当金标计分**；sure 165、不确定 16、判为异体选形 30；`run_llm.py` 是调用脚本 |
| `artifacts-raw/` | 16 份 | — | 16 张标注页数据库原样导出（`index.json` 是每页文档数与回流对照）；`project-files/` 是项目文件夹里的码位页人审 143 格、聚类不对 69 格 |

`build_core.py`、`build_art.py` 是生成脚本（读本机从中心库、Artifact 拉下的快照，不能直接重跑，留作口径说明）。

## 字段与键

- 统一信封：`id`、`anchor`、`input`、`expected`、`label_origin=human`、`stratum`、`status`、`source_events`／`source`、`history`。
- `expected.verdict`：`char`／`confirm`（`char` 为人定的字）、`seg`／`seg_defect`（切分错，不给字）、`unclear`、`wrong`（人点「不对」，只知道机器字 `machine_char_rejected` 错）、`not_a_char`。
- **u**：字格永久编号，**册内唯一**，配对一律按 `(book, u)`。`anchor.bbox_xywh` 是字格身份账 `boxes`（cord 空间，左上原点，`[x,y,w,h]`），`ledger_row` 是取框那一行账，`key_now` 是取数时的现行格号，只作参考。
- **patch_sha**：入库字块图的 sha256，不随切分变；对现行格要重新比字块或 IoU。
- 第 1–6 册旧格号的册号是两位旧写法（`01`…`06`）；11-27 起册名改为 `1`、`2`…（第 2 册重切后格号也变了），所以旧格号不能直接对现行格。

## status

- `v2-quick-1129`：29 格 `uncertain`。其中 27 格是 19:4x UTC 换图（官方 crop）后标注页加了「图已更正，请复核」，Sheldon 可能还在复核；另 3 格「看不清」。**下一版按最新标注追加，不改本版已有行**。19:11:12b（u 18435）此后被钉子切分作废（`u_status=retired`），标的是「切分错」。
- `events-no-u` 47 条、`artifact-only` 全部：只有旧格号，`stale`，等第 2–6 册有身份账后按字块或 IoU 补 u。
- 第 2 册快审这 40 格**还没回流进中心库人裁事件**（库里册 2 没有 human 事件），回流由第 2 册线程做。

## 版本

- 0.2.8（2026-12-23）：金标更正 4 条（用户 12-22 17:58 PST 同意）：脉经 1:28:10:10（u4670）卜→下、1:48:8:13（u8113）疾→㗋，`vol1-u` 与 `glyph-human` 各 2 条，`history` 记原字与理由。其余不动。
- 0.2.7（2026-12-04）：追加 `v2-scatter-1203`（脉经 2:18:10:1a/1b 用户重判，2 格）。
- 0.2.6（2026-12-03）：追加 `v2-trial2-1203`（脉经第2册试读页 26 格，用户全点）。

- 0.2.5（2026-12-02）：追加 `v2-rev350p1-1202`（脉经第2册待审标注页第1页，用户已点 28 格：切分有问题 19、改字 9、看不清 1；没点的格不收）。『切分有问题』格的 expected.verdict=seg。

- 0.2.4（2026-12-02）：`v2-look6-1202` 补入 u 6278（2:26:12:18）「䑕」（用户 05:29Z 确认；与 0.2.3 的 5 格同批）。

- 0.2.3（2026-12-02）：追加 `v2-look6-1202`（人标确认 5 格）。

- 0.2.2（2026-11-30）：`v2-clean-1130` 补入大模型先判、人看过的 100 格（共 138）。

- 0.2.1（2026-11-30）：追加 `v2-clean-1130`（人标 38 格，干净列）。

- 0.2.0（2026-11-30）：追加 `v2-quick-1130`（人标 142 格）与 `ai-ctx-1130`（大模型 211 格，单列）。旧子目录不动；`v2-quick-1129` 那 27 格「请复核」用户定不再复核，状态照旧 `uncertain`。

- 0.1.0（2026-11-29）：首版，MJ 收存。
