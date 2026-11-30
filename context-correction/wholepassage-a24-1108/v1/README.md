# context-correction/wholepassage-a24-1108 v1（殿本 日曰、己已巳 整段判字试点金标）

- **来源**：GM2（原 A31）11-08「点校先于精校」试点：殿本 120 个日曰／己已巳 疑问格，三路大模型整段读法判字；其中风险最高的格交 A24 看图定字。原表在项目共享目录 `A31/点校先于精校/`，快照在 `source/`。
- **谁标的**：A24（CV4 前身）看放大裁图＋整段文意定的。**不是人裁**，`label_origin: ai`；殿本 己已巳 三形刻法相同、图上分不开的，按文意定。
- **日期**：2026-11-08。
- **规模**：31 格、25 册、31 页。27 格 `active`（新法放行且与整理本不同的 24 格＋两路分歧里 A24 定了的 3 格），4 格 `uncertain`（A24 定不了、当时留给 Sheldon，至今没定；`expected.char` 为空，给了候选与 A24 倾向，评测跳过）。

## 锚（不挂旧格号）

源表用的是当时 r7 产物的格号（页:列:格），会漂。建本集时按 book-text main（提交号见 `metadata.json` 的 `book_text_commit`）的 `char.json`／`cord.json` 换成：
`anchor.u`（字格永久编号）、`page`、`bbox_xywh`（原图像素，左上原点）、`page_image_sha256` 与 `page_image_size`。`cell_key_at_labeling` 只备查。
换算时用当时记下的 8 字上下文与现文逐字核对（前后各至少 6 字相同，当时没定的 □ 算对上），31 格全部对上。

## 用法提示

- `input` 里有当时的机器字、整理本字、新法放行字、A24 的依据、当时与现在的上下文；`book_text_char` 是建集时 book-text 的现字。
- 现字与本集金标不同的有 3 格（`metadata.json` 的 `gold_differs_from_book_text`）：vol27 u18250、vol50 u13396、vol46 u16341。金标是 AI 定的，不能直接据此改文本，要人看过。
- 样本是按「最容易错」挑的，比例不代表全书。

## 重建

`python scripts/build_gm2_wholepassage_a24.py --book-text <book-text 检出> --out context-correction/wholepassage-a24-1108/v1`。以后补裁那 4 格出 v2，不改 v1。
