# frame-recall：殿本列端字块带框（提查全判据人判）

归属 CV2（前身 A22）。2026-11-05 A22 给 guji-manager `same_char_frame` 加三条带框判据（端区碎线、贴字细端条、端条隔开），殿本 10 册带框 151→719；从 719 块里随机抽 150 块（seed 7，`sampling.json`）出看图单给 Sheldon 判「带框／干净」。

- 结果：带框 69、干净 81（查准 46%）。Sheldon：多数带框很小不影响识别；严重 4 格 vol95:19:1:21、vol95:202:8:21、vol95:136:2:-1、vol40:64:6:-1（同字宽比≥1.2）。据此 manager #215 删「贴字细端条」、旗表加程度重／轻。
- 谁标、何时：Sheldon，2026-11-05（看图单 https://claude.ai/artifact/DXAkUQwYU5iyM5awUsByZn ）；2026-11-30 CV2 读回补存。

## 文件
- `items.jsonl` 一块一行：`id`（当时格号 vol:页:列:格，-1＝抬头格）、`char`、`label`（frame／clean）、`label_how`、`labeled_at_ms`、`input`（命中判据与特征）、`crop`（字块图与 sha16）、`anchor`。
- `crops/` 当时的字块图（150 张）；`source/review_glyph.jsonl` 页面原始点选；`sampling.json` 抽样。

## 锚
当时格号属 qiefen-v2 图源，殿本 11-07 已换 Commons 图（rev5）。`anchor` 用当时格号对 book-text 现行 `<册>.char.json`，**当时的字与现行字相同**才挂 `u`（`match: key+char`，149 块）；1 块字不同（`char_diff`）只给 `u_candidate`。`page_image_sha256`、`bbox_xywh`（page_image_px@top-left）取 book-text 现行 cord，是现行图上同一个字的位置，不是当时字块的框。

## 局限
判的是**当时**字块（11-05 dev 产物），算法改了以后字块会变；拿来评新算法要按 u 在新产物里找同一字再看图，不能直接比 sha。
