# decide-bench/context-rank：4b 排序（`context_rank`）首选金标

量 4b `context_rank`（SIKU-BERT 填空重排，缺省关）的首选对不对：指标 `b4_rank_top1`、`b4_rank_harm`、`b4_rank_top1_fixable`。负责：CV4。
构建脚本：cv `open_guji_cv/eval/decide_bench/build_context_rank.py`；评分：`open_guji_cv/eval/decide_bench/rank_score.py`；bench id：`decide-rank`（`guji bench run decide-rank --book 988g3f0wsu`）。

## v0.1.0（2026-11-30）

**来源：金标字全部是已有人裁，不新增标注。** 取自本仓 `decide-bench/small`（史記 03）与 `decide-bench/large`（史記 01、02）里 `expected.char` 非空、status=active 的格，
标的人是 Sheldon 及各批人审（`source_events` 保留原事件号，`label_origin` 沿用原值）；抽样与整理日期 2026-11-30，抽样者 CV4。
抽样不改金标字，只决定哪些格进本集、分哪一层。

| 册 | 可救 fixable | 对照 kept（抽自 total） | 池外 outpool（抽自 total） | 合计 |
|---|---|---|---|---|
| 史記 01 | 299 | 200 | 50 | 549 |
| 史記 02 | 272 | 200 | 50 | 522 |
| 史記 03 | 318 | 200 | 50 | 568 |
| 合计 | 889 | 600（总 5,824） | 150（总 882） | **1,639**（49 格绑不上冻结格已弃） |

- **分层**（按冻结包 cv0.7.59 产物，只用于抽样，不是评分口径）：
  - `4b-fixable`：金标在候选池（3a 前 5 ∪ context_decide ranked）里，但 3a 首位不对——重排该把它救回来，全收；
  - `4b-kept`：3a 首位已对，每册随机抽 200（固定种子 1130）——量重排把对的挤掉的伤害；
  - `4b-outpool`：金标不在候选池，每册随机抽 50——重排救不了，只看覆盖。
- **`stratum_weight`＝该层该册总格数÷入选格数**，评分乘它还原成「史記有人裁格」的估计。**不是全册随机样本**：人裁多来自审查队列，易格偏多，只有正文页。
- **锚点**：`anchor` 挂 页号＋bbox（原图坐标、右上原点，取冻结包 `char_index.bbox_page`）＋页图 `source.page_png_sha256`（取自 `guji source pull` 的 `_pages.json`，rev 同写在 `source.rev`），
  不挂格号（`cell_id` 只作参考）。评测时按 IoU≥0.5 对现行格；夹注半格（a／b）框是整个槽位，退而按 `cell_id`（框 IoU≥0.3）。
  注意：金标原框是整个字槽，本集 bbox 换成冻结包里被绑格的框（`input.item_id` 可回查原 small／large 条目）。史記 01 页表现为 r002，冻结包更早，若 sha 与你手里的页图不符，以 bbox＋页号为准并告知 CV4。
- **判对**：己已巳、日曰组内任一字算对（Sheldon 定，同 small）。
- `input.freeze` 存冻结时 3a 候选和 context_decide 排序，只供对照和复现抽样，评分不读。
- 评测须关人裁；context_rank 要打开（`context_rank.enabled=true`），`bench.yaml` 已写；跑时要 SIKU-BERT 权重（HF 缓存或联网），每页约 15–30 秒。

## 基线（2026-11-30，cv dev 6f720af＋decide-rank，w=0.005，SIKU-BERT；`baseline.json`）

| 指标（按 stratum_weight 加权） | 值 |
|---|---|
| `b4_rank_top1`（重排首选对率，主指标） | **79.5%** |
| `b4_img_top1`（只看图首选，对照） | 76.6% |
| `b4_rank_gain` | +2.9 点 |
| `b4_rank_top1_fixable`（可救层救回率；只看图 0.2%） | 44.1%（01 46.8／02 37.1／03 47.6） |
| `b4_rank_harm`（对照层原本对的被挤掉） | 3.0%（18／600） |
| `b4_rank_top1_outpool`（池外，补字不在 context_rank 内） | 0% |
| `b4_rank_ran_rate`（真排了的格） | 92.8%（没排的多是 3a 首位已与参校本一致，首选取 3a 首位） |
| `b4_rank_missing` | 4（绑不上） |

三册同口径，差别不大（01 78.8／02 77.9／03 81.3）。

## 已知缺口
- 只有史記（文渊阁写本）；全唐文、殿本、脉经待补（殿本 vol01 有 context-correction 金标但口径是 n-gram，另见 `context-correction/`）。
- 冻结包 3a 候选有偏（写本字形库当时的状态），fixable 层的大小随 3a 变好会缩小；换冻结包要重建集（脚本带种子，可复现）。
