# human-review/qtw-995ejelvk0 v3（全唐文 11-04/05 审页点选金标）

- **来源**：11-04/05 Sheldon 在「全唐文散单确认」「两字待定」「字形补样本」「字形审页（r9b 统一字形审页）」四张 Artifact 审页上的点选，经 claude-newchar-review 落成人裁事件（`submitted_by=claude-newchar-review`、`confirmed_by=auto` 是落库工具的标签，不是点选人）。
- **谁标的**：Sheldon（页面仅所有者可开；当晚在「字形·人审页」线程里的「完成／标完了／可以先入库」原话逐批见 `click-reconciliation.tsv` 与 QTW 查证报告 ai-team `domain/全唐文/查漏补缺复核-1225/claude-newchar-review-点选记录查证.md`）。
- **日期**：2026-11-04 至 2026-11-05。
- **规模**：1,494 格（按 册＋u 去重），`active` 1,493、`stale` 1（013:u137 乂，该字格已于 12-03 被 Sheldon 重裁为 文 取代，旧格号已不存在）。
- **逐格对账**：`click-reconciliation.tsv`——事件字与审页后台点选值逐格比对，1,499/1,501 条事件对上（13 条是码位表归一：点选宮→宫、青→靑，Sheldon 当晚原话如此），2 条是 010 u20653 的重绑副本（原格 H-r9b-1105a 有点选「十」），重绑副本不重复计数。
- **强度**：逐格点选，除 r9b 页上「本页其余都对」式确认外无其他预填；r9b 页的「建议字」来自 OCR/字体库，按页点选值＝点选字。
- **书文现字不同**：23 格 book-text dev 现字与点选字不同（见 `note`），多为后来的码位归一或另行裁定，金标仍按点选字。
- **锚**：同 v1（u＋页图坐标＋页图 sha256，取自 book-text dev）；生成脚本 `scripts/build_qtw_human_review_v3.py`。
- 判定：协调者 12-25 定「维持 human，可当金标」。
