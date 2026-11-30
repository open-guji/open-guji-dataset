# shrink-ink：2e 字框压缩不切字身墨（列中干净字）

归属：CV2（2026-11-28，四大步验收 L4：2e 补一个含史記、全唐文的小分片）。量 `cell_shrink` 的紧框在**列中**的字上有没有把字身墨切掉、有没有圈进框渣；列首、列尾字与上下版框归 [cut-frame](../cut-frame)。

## 金标怎么来（不是人画框）
从 [cut-bench](../cut-bench) 史記 42、全唐文 053 人核过的列（human／checked）取列中字格，在原图上做二值连通域（灰度 <128，面积 <30 像素的墨点不算）：
**干净格**＝没有一个连通域横跨格界（笔画粘连、贴界行的格都不收），字身墨框＝格内全部连通域的外包。
干净格的格界落在字缝里任何地方墨框都一样，所以只核到字数的 checked 列也能用。`label_origin` 记 `derived:human`／`derived:checked`。
脚本：cv `python -m open_guji_cv.eval.cut_ink build --bench <bench 根> --books shiji,qtw --out <本仓>/char-segmentation`（seed 1128，每列至多 3 格，每书约 150 格）。

## 覆盖
史記 42：150 格（tune 95／blind 55），全唐文 053：151 格（tune 110／blind 41），朱楓林集册 1：152 格，汉书 02、26：150 格（tune 104／blind 46）。殿本、脉经不收（11-25 Sheldon 定殿本尽量不动；脉经待补）。
干净格只占列中格的 15%（史記，写本笔画多粘连）～47%（全唐文），**难例（粘连、贴界行）不在本集**，那部分看 cut-lattice 的折线与 cut-frame。

## 字段（items.jsonl 一行一格）
`key`（书:册:页:列:slot[:sub]）、`book`、`vol`、`page`、`col`、`slot`、`sub`、`kind`、`split`（格键 sha1 整数除 3 余 0＝blind）、`status`、
`tight`（字身墨框 [x0,y0,x1,y1]）、`quad`（金标格四边形，用来判第二步格号对不对得上）、`label_origin`、`coord`（raw_page_px@top-right）。

## 打分
`python -m open_guji_cv.eval.cut_frame --items shrink-ink/items.jsonl --pred <产物根> --junk-tol 6 [--against <旧产物根>]`
- 切笔（护栏，必须为 0／不增）：紧框有一边比字身墨框往里收 >2px；
- 带渣：往外扩 >6px（紧框本来留 2–4px 边，所以容差放宽）；
- 错格：第二步切出的格与金标格 IoU <0.75，归 2d，不判切笔带渣。

## 基线（cv dev d040498，cut_bench run 不带人裁，2026-11-28）
| 书 | 格 | IoU@0.9 | 切笔 | 带渣 | 缺格 | 错格 |
|---|---|---|---|---|---|---|
| 史記 42 | 150 | 0.907 | 0 | 1 | 0 | 8 |
| 全唐文 053 | 151 | 0.921 | 1 | 8 | 2 | 8 |

看图（11-28）：全唐文带渣 8 格多是紧框圈进格边的纸面墨点或多留几像素，切笔 1 格（113:3「師」左边）是金标连通域与紧框各取一点的差；IoU@0.9 达不到 1 是因为紧框留边，不是错。

## 局限
金标没经人看，墨框的像素精度取决于二值门槛；用作护栏（切笔、带渣的**翻转**），不用作绝对分。以后出 col_check 抽查页让人点一轮再升 1.0。

## 11-29 人看（v0.2.0）
按难例挑 69 格给 Sheldon 看（现切框与金标不一致 40、框外丢墨点 28、只贴切线抽 20、对照 10；脚本 ai-team domain/CV/A22/切字标注页-2026-11-29/scripts/mine_ink.py）：坏 1（史記 102:2:19「歷」，cut-bench 格界偏高、上字尾笔落进本格，已改框 status fixed），其余 tags reviewed_1129。另加朱楓林集册 1 152 格（未经人看）。

## 汉书、第二轮人看（v0.3.0，11-29）
加汉书 02、26 共 150 格（cut-bench/hanshu 人核列推出，2d 判坏的 9 列不取）。按难例挑 60 卡（汉书 49、朱楓林集 11：现切框与金标不一致、框外丢墨点等可疑 52＋对照 8）给 Sheldon 看，全对，tags reviewed_1129b。band-ink 同时加汉书 30 列（未经人看）。

## x 坐标口径（v0.3.1，11-30）
右上坐标 x 统一按产物口径：原图左上像素列 lx 对应 W−1−lx（与 cell_shrink `bbox_page` 同）。0.3.0 以前派生用 W−x，金标比产物整体偏 1px（预测框左边 −3、右边 −1，y 两边都 −2），0.3.1 全部 tight 的 x0、x1 减 1（CV0 11-30 定）。`quad` 沿 cut-bench 口径不动。

## 稳定锚（2026-11-30）
按 Sheldon 11-29 规矩（金标挂 u＋页图 bbox＋页图 sha），`scripts/anchor_cv2_cut.py` 给每格补了锚：页图 sha256／宽高取冻结原图；`bbox_xywh` 是 page_image_px@top-left；`u` 取 book-text 现行字格表同页（页图 sha 相同才比）IoU≥0.5 的格（`u_match: iou`），或其格中心落在本格内、≥70% 面积在本格内的唯一格（`u_match: contain`）。空白位、汉书（无 book-text）`u` 为 null。cut-bench 的页图 sha 记在各书 `bench.json` 每册 `page_image_sha256`。原有字段与框值都不变。
