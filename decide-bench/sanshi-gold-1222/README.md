# decide-bench/sanshi-gold-1222（1.0.0）：三史放行字抽样金标

2026-12-22（洛杉矶）Sheldon 在 artifact 页上点的三史放行字抽样：三国志、汉书、后汉书各 104 格，共 312 格。抽样方案与计分口径见 ai-team `domain/CV/CV4/三史金标-抽样方案-1222/`（§8–§12）。放行字对错只问「这一格原图上的字是什么」，不依赖哪版 cv。

## 怎么标的（三步，全是人点）
| 步 | 页 | 格 | 说明 |
|---|---|---|---|
| 1 | 旧盲版二选一金标页（gold_sample，集合 `labels`） | 三国志 5 | 用户点之前最早点的 5 格，picks 全等于机器放行字；带入，没有重点（`label_how=old_blind_pick`） |
| 2 | 快审页（manager char_grid 1.5.0，集合 `review`，三段合一页） | 307 | 每格只有字图＋机器放行字，**默认都对，只点有疑问的**；三段都按了「本段看完」。点红 15 格，其余 292 格按对计（`quick_ok_after_section_done` 291、一格点了又点回 `quick_click_ok` 1） |
| 3 | 详细页（gold_sample check 版，集合 `labels`） | 15 | 点红的 15 格，带整列图和上下文，用户选对字（`detail_pick`），逐格覆盖快审页的红 |

**锚定偏差**：快审页显示机器字，用户看着判，292 个「按对计」的格带 `anchor_bias: true`。它们是「用户没点出错」，不是逐格独立识读，所以放行错率会偏低；要无偏数字请用没有机器字的盲版（旧页型）或只取 `detail_pick`／`old_blind_pick`。机器放行字与金标「异体选形」的差，单列为 `machine_vs_human=variant`，不算错字。

## 结果
| 书 | 格 | 与机器字相同 | 放成异体（金标是另一个异体形） | 错字 |
|---|---|---|---|---|
| 三国志 | 104 | 98 | 5 | 1 |
| 汉书 | 104 | 104 | 0 | 0 |
| 后汉书 | 104 | 103 | 1 | 0 |
| 合计 | 312 | 305 | 6 | 1 |

- **错字 1 格**：三国志 09:28:4:11b（u4515）机器放「遇」，原图是「過」（ref_lib 通道，分层 A:ref_lib:near）。
- **放成异体 6 格**（两字在 cv `config/hanzi/core/edges.tsv` 里是 variant 关系，查证见 `source/variant_pairs.json`）：寇→㓂、䝉→蒙、傳→𫝊、䘮→喪、勢→𫝑（都在三国志），死→𭮀（后汉书）。其中三国志 09:71:6:7a 傳→𫝊 是抽样包新放行、`main` 没放的 2 格之一（§11 第 3 条），另一格汉书 51:37:6:8b ○ 用户按对计。
- **分层**：错字与异体都落在 A 层（context／group_flow／iron／match_replace／ref_lib）；C、B、D 层 221 格里只有后汉书 D 层 1 格是异体，没有错字。按 §11 口径，**这是「WYG P1 重放的较新包」的放行情况，不得当现行 main 的错率引用**；对 main 的参考值（只取 main 也放行且放行字一致的格）等 CV0 对账时再算。
- **字对但切分不好**：后汉书 05:25:6:10（u3952 熹）、05:51:1:1a（u8709 平）用户选了机器字，备注「切分錯」，标 `flags: [cut_defect_noted]`，交 CV2 看；金标字仍是机器字。
- **未量格**：§12 撤下的 16 格（9 格 AI 看图判对、1 格未判、6 格单候选）不在本集，不进分母，仍按 §12.1 口径另列。
- 三个缺字体的稀有字（𠉀、𦕈、𫝊）在快审页上显示码位，用户都点了红，在详细页看真图后选的字就是机器字（𠉀、𦕈、𫝊 三格都是「机器对」）；它们不算机器错。

## 字段
`id`＝`<书id>:u<永久格号>`（汉书无 u 的格 `<书id>:c<册_页_列_序>`）；`expected.char`＝人裁字；`input` 是机器放行字、通道、参校字、字形库首选、页上两个候选；`anchor`：`u`（有则）、`cell_at_cut`（抽样包的格号，只备查）、`page`、`content_sha16`（页图 sha 前 16 位）、`bbox`（页原始像素，原点页右上，`raw_page_px@top-right`；`frame=cell` 是格框，`char` 是字框，三书都有两种）。按框＋页图 sha 找格，不按格号。
- 原始件：`source/quick_readback.json`（快审页读回，含三段的 `s_…` 文档）、`source/detail_readback.json`（详细页读回）、`source/carry_old_clicks.json`、`source/sample_meta.json`、`source/truth/*.tsv`（机器放行字与分层，真源是 ai-team 抽样方案目录）。
- 重建：`python3 decide-bench/sanshi-gold-1222/source/build_sanshi_gold_1222.py decide-bench/sanshi-gold-1222/source decide-bench/sanshi-gold-1222`；页面脚本 `source/build_quick.py`、`source/build_detail.py`（依赖 guji-manager review-pages，dev ≥ 592349c）。
