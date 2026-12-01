# decide-bench/human-gold-1130 v4（4.0.0）：殿本待审 F 类 8 格生僻字

2026-11-30（洛杉矶）Sheldon 在 char_card 定字页（1.6.5，一格一卡，带整列图、邻列图、上下文）上点的 8 格。来由：殿本 21–99 册待审里成因码 F 的格，整理本字在殿本字形库里只有 0–2 例（评估见 ai-team `domain/CV/CV3/殿本F类评估-2026-12-01/`）。v1–v3 是别的批，评测各版都读。

| 结果 | 格数 | 字 | status | glyph_lib |
|---|---|---|---|---|
| 定字，入字形库 | 2 | 么、煞 | active | admit |
| 定字，不入库（Sheldon 勾「不入库」） | 4 | 礪、媟、塔、賚 | active | no_glyph_lib |
| 看不清 | 2 | 整理本作 瑮、湼 | uncertain | none |

- 谁标：Sheldon。册：殿本＝四庫全書總目武英殿刻本（book 96mid1ogzk）44、45、67、69、94、98 册。
- 锚：`anchor.u`（字格永久编号，已对字格身份账）、`content_sha`＝页图 sha256（页表 r004）、`bbox`＝cell_shrink 字框，页原始像素、原点页右上（`raw_page_px@top-right`）；`cell_at_cut` 是出页时的格号（产物包 cv0.7.116-c38-g24-m3-rename），只备查。
- 看不清的 2 格 `expected.char` 为 null，整理本字留在 `input.ref_char`，不作金标字用。
- `glyph_lib` 记这格图是否进殿本字形库：`admit` 由定字事件消费后进库，`no_glyph_lib` 只定字，`none` 没定字。
- 原始件：`source/复核页读回/`（页面后台逐格文档）、`source/dianben-f8.cards.json`（出页时的卡片，含字块图）。
- 重建：`python scripts/build_dianben_f8_1201.py --packs <册包根> --pages <原图根> --out decide-bench/human-gold-1130/v4`。
