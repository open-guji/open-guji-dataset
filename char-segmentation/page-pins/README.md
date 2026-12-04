# char-segmentation / page-pins —— 页 ↔ 整理本半叶 钉位金标

## 测什么
每张原图页钉到整理本（Kanripo）哪个半叶（`pin_head`，如 `KR4h0168_NKFB_0215-06b`）。人看左图与右侧该半叶文字，判「对／错／看不清」。
用来核对整理本折口（跨半叶断行、行并字、整页列错位）扫描脚本，以及页钉本身。

## 键
挂不随切分变的键：`anchor.page_sha256`（原图 sha256）＋ `pin_head`。页号只作参考。

## 字段
`id`、`anchor{book_id, vol, page, page_sha256}`、`pin_head`、`verdict`（ok／bad／unclear）、`note`（人写的偏差说明，如「开头少约8字」）、`labeler`、`labeled_at`、`ref_text`（出题时给人看的整理本半叶文字）、`sample_seed`。

## 版本
| 目录 | 书 | 条数 | 来源 |
|---|---|---|---|
| `995ejelvk0-057/v1` | 全唐文 册 057 | 30（ok 26、bad 4：p13、p14、p26、p104） | GM1 抽样（seed `gm1-pagepins-qtw057-20261204`，164 张有钉页抽 30），Sheldon 2026-12-04 标注 |

bad 4 页成因（GM1 判读，见 ai-team `domain/GM/GM1/page-pins/995ejelvk0-057-30-证据与成因.md`）：p13/p14 同一折口反向行并字（「路。」2 字）；p104 行并字 1 字（据上下文推定）；p26 整页列错位（每列差约 9 字，页尾对齐）。
