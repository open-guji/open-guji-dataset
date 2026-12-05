# human-review/ai-human-diff-gm3-1204 v1（AI 判字与人裁不同的 72 格，看图定真值）

- **来源**：GM3 12-04 从中心库 events 挖的候选（`level=ai` 的 confirm 对同（册、u）最新 `level=human` confirm，331 格配上对、不同 94，剔除 22 格「歸一」批次后剩 72）。原表与 GM3 说明在 `source/`（`AI与人裁不同-72格.tsv`、`GM3-README.md`），ai-team 仓 `domain/GM/GM3/P3-A-候选案例-2026-12-04/` 同。
- **谁标的**：GM2 会话（2026-12-05）。按 u 补锚，下载页图裁格放大，逐格看图；**真值是 AI 看图所得，`label_origin: ai`，不是人金标**，Book 12-05 定分工：GM3 出表、GM2 收进本仓。
- **规模**：72 格：史記 12、全唐文 44、殿本 16；`active` 68、`uncertain` 3（看图定不了，`expected.char` 为空，给 `candidates`，评测跳过）、`stale` 1（全唐文 030 册 u23252：book-text 现行该位置 u 已换成 38376，格被重切，无锚，不进评测）。
- **混用字组格不进字形金标**（Book 定）：这批是「该格真值是哪个字」的判字案例，不是字形库样本，别拿去当字形金标。

## 真值口径（`expected.kind`）

| kind | 格数 | 含义 |
|---|---|---|
| `exact` | 28 | 图上就是这个字，AI 或人裁有一方错。殿本 16 格里 exact 13：AI 看错 10（夹注小格 6、一二、于子、太大×2）、人裁错 3（天/大、馤/覩、朱/宋）；另 variant_form 2、uncertain 1 |
| `variant_form` | 33 | 同一个字的不同刻形（栁/柳、䜿/豎、𢞛/惸、𤓰/瓜、龯/鉞、眞/真…）。`char` 记人裁刻形，`equivalents` 是 AI 记的正字，**两边都不算错**，评测按「char 或 equivalents 都可」 |
| `context` | 7 | 全唐文已／巳 七格：同一刻法图上分不开，按文意定「已」，AI 记巳按文意错 |
| `uncertain` | 3 | 全唐文 17 u24386（頥/頤）、20 u23438（𥫃/蟻）、殿本 1 u11510（图上是谷形，非咨非容） |

`expected.confidence` 分 high／medium／low，看图读字的把握；low 的几格（寶/寳、明/眀、𬋖、飮/飲）图上缺口小，别当硬金标。

## 与 book-text 现字不一致（可能要改文本，要人看过，不能据此直接改）

`metadata.json` 的 `gold_differs_from_book_text`：史記 35 u3569（现文士，真值垂）、u3597（现文朕，真值不）、殿本 02 u24711（现文一，真值二）、殿本 48 u14039（现文餘，真值飮/飲）、殿本 60 u17764（现文子，真值于）、殿本 82 u10641（现文㠯，真值吕）。

## 锚（不挂旧格号）

`anchor.u`＋册号（u 册内唯一）、`page`、`bbox_xywh`（原图像素，**左上原点**；取自 book-text `cord.json`，与页图 `page_image_sha256` 配用）、`page_image_size`。`cell_key_at_labeling` 备查，`cell_key_now` 是建集时 book-text 的格号。页图可从 `https://blob.open-guji.com/sha256/<前两位>/<sha>.png` 取。

## 重建

`python scripts/build_gm2_ai_human_diff_gm3_1204.py --book-text <book-text 检出> --out human-review/ai-human-diff-gm3-1204/v1`（真值表在脚本里，`T`）。补裁 3 格 uncertain 出 v2，不改 v1。
