# glyph-match/library-misattach/988g3f0wsu：史記字形库 11-26 回库「贴错图」核查（v0.1.0）

量的是 3a 字形库（`glyph_match`）的库例质量：11-26 回库的 2,833 个库例，逐例核对「库例图是否贴在了别的字格上」。来源 `rounds/v02/降待审-1129/字形库1126回库-贴错图核查.tsv`（SJ，2026-11-29）。

- 判法：库例字＝5a 首选且 u 现在就在这一格→`ok`；否则两路盲读（A、B）看图，认出同字或其异体→`ok`，两路都认出别的字→`misattached`，盲读不一致或置信不高→`uncertain`。
- 结果：`ok` 2,822、`misattached` 4、`uncertain` 7（`status=uncertain`，评测跳过）。`label_origin=ai_audit`，**非人工金标**。
- 用途：4 个确认贴错的库例是库修复的反例，也可测库回库前的自动核查。
- 锚：`u`＋页号＋cord 框＋页图 sha256；`input.library_example` 是库例号 `v2:册:页:列:格`（旧格号，仅参考）。
