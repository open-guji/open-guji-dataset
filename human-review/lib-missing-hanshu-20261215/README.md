# 汉书 lib_missing 新字快审人裁（2026-12-15）

- 来源：汉书（文渊阁）03–33 册待审里 `lib_missing`（整理本有字、字形库零样本）的 82 个字、219 格，用户在 char_card 快审页逐格点选。
- 标注人：Sheldon；日期：2026-12-14 PST 晚；工具：guji-manager char_card 1.6.9（db 集合 `review`）。
- 键：`u`（字格永久编号）＋册:页:列:序格号＋页图 sha256；裁图按 cell_shrink 字框，右上原点换算后裁。不要只用格号。
- 字段：`label` 是用户定字（81 字照整理本字，冇→有、字符「字」各为单独定字）；`status=label` 有定字，`follow:X` 是同卡跟随格（未逐格看，按卡内样例随 X），`unclear` 看不清（无标签，评测跳过）。
- 用途：字形库入新字的金标；也可核整理本疑错（冇/有）。
- 对应落库：text_decision 批次 `H-libmissing-0215q`、`H-libmissing-0215q-r2`。
