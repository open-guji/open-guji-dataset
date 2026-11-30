# decide-bench/cell-state：4c 格况评测集（起步）

4c `cell_state`（负责 CV4）判一格有没有字、被印章／墨点／切坏占了没有。本分片量它的护栏：**有字判无字（漏字）必须为 0**。
构建脚本：cv `open_guji_cv/eval/decide_bench/build_cell_state.py`（只用已有人裁，不新增标注）。

| 子目录（工作区 id） | 书 | char | non_char |
|---|---|---|---|
| `988g3f0wsu/` | 史記 03 | 2,951 | 0 |
| `995ejelvk0/` | 全唐文 004 | 5,357 | 0 |
| `siku-zongmu/` | 殿本 vol01（char）；vol01、vol02（non_char） | 1,114 | 38 |

- `items.jsonl` 用统一信封：`id`、`anchor`、`input`、`expected.state`、`label_origin`（human／human_audit）、`stratum`、`status`、`source_events`、`history`。
- **char**：来自 `decide-bench/small`，人裁定了字的格，锚点是原图框（IoU≥0.5 对现行格）。
- **non_char**：来自 `char-segmentation/instances` 的人标 `not_text`，锚点只有产物键（页、列、槽），无 bbox，切分改过可能失效。
- 都不是随机样本（char 层易格偏多，non_char 层是难例），不能估全册率。

## 已知缺口（S12）

- 没有 seal／occluded／seg_bad／blank 的金标；史記、全唐文没有 non_char；non_char 无 bbox。
- 11-28 起 Sheldon 定标注暂停，补标等恢复后用 guji-manager review-pages 做，由 CV4 负责。
- 打分接入：`score.py` 现从 seed_admit evidence 反推 4c 漏字，待 4c 独立产物（cell_state）接上后读本分片的 `expected.state`。

## 2026-11-29 人标补充（殿本 vol01，92 格）

**版本 0.2.0。来源：Sheldon 本人在 review-artifact 标注页上逐格标注，2026-11-29，共 92 格；标注页由 CV4 出，卡片原件 cards.jsonl 与逐格结果 verdicts.jsonl 存 ai-team 项目文件 a24/4c-label-1129/。** 键：页号＋bbox（原图坐标、右上原点）＋页图 sha256（`anchor.source`），不随切分变；`cell_id` 仅供参考。`siku-zongmu/items.jsonl` 追加 92 条 `cs:h1129:*`（`expected.human_verdict`：ok→state=char，pressed→state=occluded_char（被印压但字可辨，算字），seal→seal）。分层抽样（印章 16 全收、遮挡 52 自 93、随机有字 24 自约 1,100，带 `stratum_weight`），不是随机样本。结果：机器 seal 16/16 对；机器 occluded 52/52 人认是被压但可辨的字（与 11-29 CV0 定的 covered 口径一致）；机器 char 24 格里 3 格人认为被压（漏检、不致漏字）；人标无切坏、无空白。史記、全唐文及 seg_bad／non_char 仍缺。

## 2026-11-30 人标补充（史記 03、全唐文 004，103 格）

**版本 0.3.0。来源：Sheldon 本人在 review-artifact 标注页上逐格标注，2026-11-30，共 103 格（史記 03 52 格、全唐文 004 51 格）；卡片原件 `human-1130-cards.jsonl`、逐格结果 `human-1130-verdicts.jsonl` 在本目录。** 键：页号＋bbox（原图坐标、右上原点）＋页图 sha256（`anchor.source.page_png_sha256`），不随切分变。`988g3f0wsu/items.jsonl`、`995ejelvk0/items.jsonl` 追加 `cs:h1130:*`，`expected.human_verdict`：ok→state=char，pressed→occluded_char，seal→seal，cut／merged→seg_bad，blank→blank（本次没有 merged／blank／拿不准的标注）。
产物基线：史記 03 取 main 包 cv0.7.112-c11-g30-m2-k27-g30-a2，全唐文 004 取 cv0.7.104-c82-g-640c04-k11-qtw004-vj2-a2（都是旧版 cv 产物，无 3d cell_traits）；候选信号写在每条 `input.signal`（cell_shrink 旗、格高/本列中位、ink_ratio、seed_admit 通道）。
分层抽样（空白候选 28、并字候选 19、切坏候选 32、随机对照 24，各层 `stratum_weight`），不是随机样本。结果：
- 并字候选（格高≥1.3 倍中位）：史記 14 格里 5 格是切坏（人标 cut，非并字）、9 格正常；全唐文 5 格全正常。**人标没有任何两字并一格。**
- 空白候选（空格／空白通道／墨量最低）：全唐文 14 格里 7 格切坏、7 格正常；史記 14 格里 1 切坏、2 被压可辨、1 章／污无字、10 正常。**人标没有空白无字格**（4c 的「空白」信号在这两册实际是切坏或正常字）。
- 切坏候选（格高≤0.6 倍或 bad_seg／edge_blob 等旗）：32 格里只有史記 1 格是切坏，其余 31 格正常。
- 随机对照 24 格全部正常。
- 合计 seg_bad 14（史記 7、全唐文 7）、seal 1、occluded_char 2、char 86。
结论：仅凭格高比、旗、墨量的信号挑切坏／空白精确率很低（切坏 14/103，其中近半落在「空白」候选里），不能据此改判；空白与并字在这两册没有样本。
