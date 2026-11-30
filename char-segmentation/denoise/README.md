# denoise：字格背景污点去噪评测集

归属：CV2（11-30 与 CV3 说定：在 char_patch 上擦污点归 CV2；识别污点、给分归 CV3，见 `cell-traits/`）。
被测：cv `cell_shrink.speck_clean`（开关，缺省关）。bench：cv `cut-2e-denoise`。

## 量什么
给定第二步裁好的字块，去噪只该擦掉与字身不连通的背景墨点（版面污点、印章底网点、邻字碎渣），不能碰笔画。

## 样本（v1，2026-11-30）
六书 bench 页（cut-bench 冻结原图）上按原图 `bbox_page` 裁字块，跑当时的缺省档（`reviewed.params`，thin=0.8），在**会擦东西的格**里挖难例：印章区、擦得多、贴近字身、细小字点等分层抽（`stratum`：hi 难例／seal 印章／rand 对照）。
- 211 格先由 CV2 在会话里看图筛：判擦得对的 147 格记 `label=clean`、`label_origin=claude_screen`（银标）；拿不准的 49 格上人审页；脉经 15 格（灰度 128 二值化断笔，预计不开）不收。
- 49 格由 Sheldon 11-30 在 glyph_quality 页（左原块、红＝擦掉的墨，右擦后字块）点：clean 22、stain 16、cut 5、unsure 5、frame 1。Sheldon 备注：有些背景是印章，难除干净（stain 多是印章底）。

| 书 | human clean | stain | cut | unsure/frame | 银标 clean |
|---|---|---|---|---|---|
| 史記 42 | 0 | 9 | 0 | 0 | 29 |
| 殿本 01 | 0 | 0 | 1 | 0 | 39 |
| 汉书 02/26 | 15 | 6 | 3 | 1 | 13 |
| 全唐文 053 | 2 | 1 | 0 | 1 | 36 |
| 朱楓林集 1 | 5 | 0 | 1 | 4 | 30 |

cut 5 格：汉书 3 格是雙行小注小字「灬」的点被当污点擦（26:67:4:20b、26:75:6:21a、26:77:3:21a），殿本 01:70:8:4、朱楓林集 1:89:2:11 是字内断开的笔画碎块被擦。

## 字段（items.jsonl 一行一格）
- `id`（书:册:页:列:格，抽样时的格号，只作名字，不当锚）、`book`、`vol`、`page`、`status`（active）
- `anchor`：`page_img`、`content_sha`（原图页 sha256）、`space`＝`raw_page_px@top-right`、`bbox`
- `input.file`：冻结字块（`img/<stem>.png`，原图裁、灰度原样）
- `reviewed`：`params`（当时参数）、`erased_file`（白底黑点＝当时擦掉的像素）、`erased_px`、`label`、`label_origin`（human／claude_screen）、`by`、`at`、`page`
- `stratum`、`stratum_pool`、`flags`、`version`

## 评测口径（cut-2e-denoise）
被测参数擦掉 M、金标擦掉 E：`cut` 格 M 碰到 E 记切笔（护栏 0）；clean／stain 格 E⊆M 记擦全；M 有 E 外像素记「新擦未审」（进翻转清单看图）。主指标擦净率＝clean 格擦全且无新擦的比例。

## 局限
- 只收**现行档会擦的格**：现行档不擦的污点（漏擦）不在集里，擦净率只量「该擦的没少擦、没多擦」。
- 银标是 CV2 看图判的，不是人标；要升金标再上人审页。
- 原图裁块是 char_patch 代理（真 char_patch 经单列拉直、patch_clean 钩子，史記实测动的格 3.9%，代理 27%，代理偏高）。
