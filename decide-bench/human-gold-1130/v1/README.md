# decide-bench/human-gold-1130 v1（1.0.0）：CV4 名下 Sheldon 标注页金标补存

2026-11-30，CV0 要求 CV4 所有标注页结果存进 dataset（标注页只是收集工具，这里才是存档）。本分片只补此前**还没入库**的三批，已入库的见 `decide-bench/cell-state`（4c 格况 92 格，#144）、`decide-bench/large`（放错字复核）、`char-groups/gold/wu`（嗚 48 格）。

| 批（`batch`） | 内容 | 谁标、何时 | 格数 | 原始件（`source/`） |
|---|---|---|---|---|
| `final-review-pilot-1103` | 殿本终审试点：库样本少 ＋ 文意冲突（ry/ts/guan），Sheldon 看图定字 | Sheldon，2026-11-03 | 44（定字 43、送审 1） | `终审试点殿本44格-金标-sheldon-2026-11-03.tsv` |
| `final-review-ctxonly-v2-1103` | 殿本终审只读文意试点 v2 的看图页（Artifact XjL1ZdStQaPD4b8984Pdfq，labels2）：Z 不同义 14、N 形近护栏 11。**25/25 标完** | Sheldon，2026-11-03（逐格时刻在 `labeled_at`） | 25（定字 24、送审 1） | `v2-labels2-25格/`、`v2-sel.json`、`v2-cells.json`、`pilot60-input.json`（当时上下文，用来换锚） |
| `wu-pilot-1128` | 全唐文嗚 pilot（11-28）15 格里没进 `char-groups/gold/wu` 的 13 格；全部判「嗚」，与机器银标一致，增量信息小，存档为防 Artifact 丢失、顺手补锚 | Sheldon，2026-11-28 | 13 | `wu-pilot-1128-13格/`（原始 verdict JSON）、`qtw-packs.json` |

合计 82 格，`label_origin=human`。构建脚本 `scripts/build_cv4_human_gold_1130.py`（命令见 `metadata.json`）。

## 锚（不随切分变）
- 殿本：`anchor.u`（book-text 册内稳定号）＋`page`＋`page_image_sha256`＋`bbox`（`raw_page_px@top-right`，x 从页右边量；取 cord.json 格框，含四周余量，比 cell_shrink 框略大，top-left xywh 原值在 `bbox_xywh_top_left`）。旧格号（页:列:格，`cell_key_at_labeling`）只备查，不当身份；`id` 按 `siku:<册>:u<u>`。
- 全唐文：没有 u 账（`u: null`），挂 `content_sha`（页图 sha256，取册包 `_raw_index.json`）＋`bbox`（cell_shrink `bbox_page`，`raw_page_px@top-right`）＋`cell_at_cut`／`cut_pack`（只记当时哪次切分的哪格）。`cut_pack` 是 11-30 取的 main 包；001–030 册（006、007、012、017、024、025）与 CV3 `char-groups/gold/wu` 同代（cv0.7.104），035–040 是 cv0.9.4 包；框来自 main 包，不保证与 11-28 当时试点所用包逐字相同，用 `content_sha` 核页图是否同一页。
- 换锚核对：殿本按 book-text main（5ae404c）换锚。有当时上下文的（v2 25 格全部、44 格里的 4 格）用当时 8 字上下文核，其余按字核（现文该格字在当时各方给的字里）。

## `status`
| status | 含义 | 评测怎么用 |
|---|---|---|
| `active` | 锚核对上，有金标字 | 用 |
| `rekeyed` | 格号漂移，已按上下文重键（`vol44:65:1:8→65:1:7`、`vol98:193:4:3→193:4:4`），`note` 里记了 | 用 |
| `sent_to_review` | Sheldon 点「送审」，没定字（`expected.char=null`；`vol29:35:9:7`、`vol30:114:7:13`） | 跳过 |
| `stale` | 换不上锚（本批当前 0 格） | 跳过 |

`note` 里有 `当时上下文与现文不全相符` 的 2 格（`vol56:77:1:9` 多、`vol89:58:7:10a` 直）：文本后来改过或夹注读序不同，但同格号现文字就是金标字，按格号认，建议抽看一眼图。

## 用法提示（Sheldon 备注摘要）
- `vol26:53:7:19a` 戊／戌：金标取戌，Sheldon 备注「容易残缺，看起来确实是戊，需要上下文调整」；`vol84:24:8:21` 七／匕残缺，按上下文与字形是七。
- `vol28:170:5:7` 于子：新笔画分拆法本应分开却没分开（回字形侧）。
- `vol79:65:1:10`：金标「宼」，Sheldon 备注识别到寇的异体族即可、可归一到寇；现文已是寇，评测按异体族判。
- 终审试点结论里的「只读文意错放 1/41」：`vol80:50:7:1` 白石山房逸稿，文意把百当白，金标「百」（`siku:vol80:u8130`，在本分片里）。
- 「库样本少」（44 格里 29 格）的整理本字＝看图版字＝文意版字几乎都与金标一致，金标价值主要是挡「放错字」，不是量准确率。

## 本分片没有的
- 11-03 终审试点里没标的、「两次 high 同字且与整理本一致」的 35 格，按同意算，没有人裁，不在这里。
- 终审正式判读（殿本 r4，11-04）是 AI 判读，不是人裁，不进本分片。
