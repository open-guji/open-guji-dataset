# glyph-match 更新记录
## 2026-12-22（CV3）advset-*／damaged-*／pairs-* 1.1.0
只补来源，题、标签、行数不变：题的查询实例（pairs 是 a、b 两个）按实例号查字形库入库记录，人裁入库、未撤库、字与金标一致的，写 `batch`（pairs 为两侧批次列表，只一侧有时加 `batch_partial: true`）与 `source_events`；其余不写＝来源不明（auto 入库的题本来就不是人裁）。cv `eval/gold_origin.classify` 直接读。名单见 human-review/model-batches/v1，待查批次（来源档＝待查）报告里单列。nearform-qtw 未补（四万题多数库里已无该实例）。脚本 tools/backfill_batch.py。
