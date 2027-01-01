# char-segmentation / siku-seg-fix-20270101 —— 殿本《四庫全書總目》几何异常目检切分修正集

## 来源与规模
- **书目**：《欽定四庫全書總目》（武英殿刻本，`book_id: 96mid1ogzk`）
- **规模**：**79 列 / 130 格**（全部完成逐图目检及前后对比图核验）
- **对应正文与坐标 PR**：
  - [open-guji/book-text#824](https://github.com/open-guji/book-text/pull/824)（88 框 / 36 册，含 `28:6:8` 整列 21 格半格偏移重切、`95:142:3` 4 格偏移、`50:208:3:5`「卜」补竖画、22 处严重重叠切开及噪点/划痕裁除）
  - [open-guji/book-text#825](https://github.com/open-guji/book-text/pull/825)（补录 `27:137:3:6` 漏字「二」并拆分「商/二」，另修 40 个噪点/重叠/极宽/过高框）

## 坐标口径与说明
- **坐标框架**：`raw_page_px@top-left`（原图左上原点 `[x, y, w, h]`），附 `anchor.page_image_sha256`、`image_width`、`image_height` 与各格当前 `u`。
- **与中心库 `manual-cells` 的关系**：`96mid1ogzk` 已于 `2026-12-31T00:20:00Z` 整本归档（`archived_book`，`595,861` 行冷存 `r2://openguji-private-backup/book-archive/96mid1ogzk/20261231/`，线上 D1 `verdicts`/`files`/`events` 为 0 行），故先将目检裁定集落入本金标仓供算法优化回归；若日后 `restore-book` 解冻，可按 `anchor.page_image_sha256` 换算为列图坐标后写入 `manual-cells`。

## 系统性算法改进线索
1. **上下结构字下半部被下一格上沿吞入**：`李`、`季`、`尖`、`參`、`書`、`廣` 等字的多处重叠均系下一格 `cell_shrink` 框向上吞入前字的 `子`/`大`/`彡` 等下部构件。
2. **整列半格偏移**：`28:6:8:1–21` 整列 21 格均向上偏移半格，可结合列内水平投影低谷做整列自检。
3. **竖向划痕/透印与孤点拉长字框**：列首/列尾格易被细长竖向透印线或孤立墨点拉成 `1.5×–3.0×` 超高框。
