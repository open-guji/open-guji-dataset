# table：表格页金标

量的是表格页在这几步做得对不对：**1b 定横竖线和单元格、2d 格内切字（含格内空行、大小字）、3–4 识字定字**。
现在只有史記一种表（第 8 冊 109–112 頁，三代世表·周世系，四頁）；别的书、别的表式都缺。

表格行指竖栏，从右往左数；表格列指横栏，从上往下数。数据格式依 guji-format char v0.9、cord v0.5（草案）。

## 来源和可信度

- 字和框是**看着书影录的**（2026-12-27）。用户当天看过叠框预览，说「标注很准」，但**没有逐字校对**，所以 `label_origin` 写 `vision`，不计入 COVERAGE 的人标数。
- 由 guji-format 样例 `examples/spec-samples/tables/shiji-08-109/` 的 char.json、cord.json 转出，不手改 `items.jsonl`：

```bash
python3 scripts/build_table_gold.py --samples <guji-format>/examples/spec-samples/tables \
    --source shiji-08-109 --images table/988g3f0wsu/images.json --out table/988g3f0wsu/items.jsonl   # 加 --check 只比对
```

- 画布尺寸与 cv 当时用的原图一致。`images.json` 的尺寸和指纹取自这一冊已导出的 cord.json（v0.1）。112 頁正文 109 个字的框是 cv 在原图上切的，与量表格时用的网图放大后逐字对过，没有整体偏移。
- 表格部分的框是在 **1600 px 宽的网图放大后**量的，精度约几个像素。不要用它量 5 px 以内的线位。
- 这四页也是设计算法时看过的页，分数会偏高。拿它当回归尺子可以，不能用来估别的表。

## 条目

`988g3f0wsu/items.jsonl`，一页一条，用统一信封。坐标为原图像素，左上原点 `[x, y, 宽, 高]`；cv 内部是右上原点，读的时候要换（`open_guji_cv/eval/table_metrics.py` 已处理）。

| `expected` 字段 | 内容 |
|---|---|
| `tables[]` | `tab` 块号；`box` 外框；`size` `[竖栏数, 横栏数]`；`merge` 合并格；`head` 本页里表头占几条竖栏、几条横栏；`join` 首栏是不是接上一页被切开的那一栏 |
| `cells[]` | 所有单元格，空格也列。`at` `[表格行, 表格列]`；`box` 格框；`lines` 从右到左的短行，空格为 `[]` |
| `lines[]` | `kind`：`main` 正文、`note` 注、`mixed` 一行里正文转注、`blank` 格内空行；`chars` 逐字 `[字, 框]`，注文多一项 `"note"`；空行 `[]` |
| `body_cols[]` | 同页的正文列：`col` 列号、`chars`。109 頁这一列没量框，框写 `null` |

短行号＝在 `lines` 里的次序，空行占号。列号＝块 ×1000000＋表格行 ×10000＋表格列 ×100＋短行号。
`tags`：`half` 半文半表，`gap` 有格内空行，`join` 有被页边切开的竖栏。

| 頁 | 格（空格） | 短行（空行） | 注行（含一行混排） | 表内字 | 正文列（字） |
|---|---|---|---|---|---|
| 109 | 36（2） | 120（30） | 4 | 157 | 1（14） |
| 110 | 36（12） | 49（0） | 22 | 137 | 0 |
| 111 | 48（11） | 59（0） | 7 | 123 | 0 |
| 112 | 24（16） | 14（0） | 0 | 37 | 4（109） |

## 怎么评

cv `guji bench run table-grid --book 988g3f0wsu`（线、单元格）、`table-cut`（格内切字）；识字的 `table-read` 还没登记。口径与基线见 cv `doc/design/表格处理-CV1到4步.md`。

## 还缺

- 虚线年表（史記 9 冊）、合并格和双行注（史記 11、12 冊）、一页换横栏数的（史記 11 冊 75 頁）、古今人表、族譜。
- 人逐字校过的条目。校过后把 `label_origin` 改 `human`，转换脚本不会再覆盖它。
