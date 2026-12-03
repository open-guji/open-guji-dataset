# cut-frame：字与框切分评测集（只看列首、列尾字）

归属：CV2（Sheldon 11-26 定切字分两方向：①字间 cut-lattice，②字与框 本集）。只做史記 42、全唐文 053；殿本不动，脉经不做。**只看每列首字、尾字**（上下版框处），左右界行不看（Sheldon 11-26 12:17 PT 定）。

## 量什么
给定第二步切好的格，算法（cell_shrink）给的字紧框：不带框线、不切掉笔画、不带邻字的墨。

## 口径（Sheldon 11-26 确认）
- 紧框＝字的**全部笔画**（含越过内下框的勾），**不含**框线残段（虚线、粗框条）。
- 越过框的字记 `crosses_frame`：评测时不当「带框」，要看补丁里越框的笔画有没有被抹掉。
- 框圈进框线残段记 `frame_residue`（算法框偏大，金标已改成只包字）。
- `truncated_char`（字被截断）不是框的问题，已排除，归字间方向；`invalid_card` 卡本身无字。

## 样本
每书 60 列、列首尾各一张卡（夹注 a/b 各一格）：风险高的 40 列（cell_shrink 在首尾格有 boundary_ink／tail_junk／lost_patch 等标记，或紧框贴着格边），对照 20 列（风险最低的一批里随机）；全唐文另加 053:128:9（QTW 报告，CV1 复核后页边右挪一说撤回）。盲测按列键 sha1 整除 3 余 0。数量见 `counts.json`。

## 字段（items.jsonl 一行一格）
`key`（书:册:页:列:end:slot[:sub]）、`end`（head 列首／tail 列尾）、`kind`、`stratum`（tb 风险／ctl 对照／known）、`split`、`status`（ok／fixed／excluded）、`tight`（金标紧框，excluded 为 null）、`algo_tight`（冻结时算法框）、`tags`。

## 局限
- ok＝人看了没标错，**不是人画框**；几个像素的精度人眼看不出，只保证无明显带框切笔。
- 金标按原图几何存。字格永久编号 u 到位后可再挂 u。
- 样本少（每书 60 列），样本 <20 的错型只报数，不据此调参。

## 评测
2026-11-28 起打分脚本住 cv：`python -m open_guji_cv.eval.cut_frame --items cut-frame/items.jsonl --pred <产物根> [--against <旧产物根>]`（加切笔／带渣护栏与翻转格）；本目录 `score.py` 留作旧口径对照。
`score.py <items.jsonl> <cell_shrink 产物根>`：按格比预测 bbox_page 与金标 tight，报每边偏差、IoU@0.9、越框格数，按书、按 split、按 tags 分报。算法提升另开会话，用 tune 调、blind 只做上线前验证。

## 基线（v0.1，cv dev 现役 cell_shrink，不带人钉；`score.py`）
- 史記 136 格 IoU@0.9 0.985，全唐文 119 格 1.000。
- **这组数是同义反复**：ok 格的金标就是算法框（人只确认没标错），所以只有 fixed 格（史記 4、全唐文 1）有区分力。以后改算法，看的是 fixed 格和翻转格（ok 格改了之后是否仍不带框、不切笔），翻转格要出图人看，不看 IoU 总数。

## 版本
- 0.2.0（11-27）：全唐文 7 个 ok 格（053:28:1、28:8、49:5、77:3、94:1、95:5、116:4 尾字）金标原是旧算法框、带内框线抹后的毛边，换成 cv `cell_shrink.end_dash_row` 的新紧框（Sheldon 人审 28 格全对），tags 加 `rechecked_1127`。

## 朱楓林集（0.3.0，11-29）
册 1 列端字碰框难例 56＋对照 7（四周單邊、墨重，碰框 595 处远多于汉书）。人审坏 6 都是字粘框线：首字框压进上框线或切顶笔、尾字切底笔；重画框经人确认后 fixed。
0.4.2（11-30）：另有 4 个列首格 42:3、43:4、48:7、59:7 原 ok 金标就是老算法框（三格带进左右界行或空白，43:4 切掉「異」顶），cv #2213 新算法框经 Sheldon 确认页 4/4 对，改 fixed（tags fix_confirmed_1130）。现朱楓林集 ok 53、fixed 10。

## 汉书（0.3.0，11-29）
Sheldon 11-28～29 三版人审（v2 列首尾 60 列 120 卡、v3 按列端横线挑的难例 49 卡、v4 真碰框 21 卡）。框的来源写在 tags `box_from:`。坏 10 格（框吞内细框线 6、空列切出格 1、卷首底纹页 2d 问题 2、御印 1）先 excluded；框吞线那 6 列 8 格 0.3.1 已收：开 cv #2174（inner_frame_cross_stop）重跑，改了框的 5 格 status fixed（tags fix_confirmed_1129），开关不改框的 3 格（82:7 尾 21a、146:7 尾第 8 字 a/b）复看不吞线、status ok（tags recheck_ok_1129）；Sheldon 11-29 确认页 6/6 全对。现汉书 ok 241、fixed 5、excluded 2。挑样脚本与原始标签：ai-team domain/CV/A22/写本切字适配-2026-11-29/。

## 脉经、殿本（0.4.0，11-29）
Sheldon 11-29 要补脉经、殿本列端（推翻 11-26「殿本不动、脉经不做」）。cut-bench 冻结页（脉经册 1 35 页、殿本 01 40 页）上 cv dev 现跑 cell_shrink，`touch_ends.py` 挑列端字碰框难例（脉经 45 处、每页至多 2 取 29；殿本 18 处全取）＋对照各 7。人审：脉经坏 1、殿本坏 7（多是尾字框切掉底笔；87:4 框压下框线，129:2 带框渣），CV2 重画框，Sheldon 11-30 确认 8/8 对，0.4.1 改 fixed（原因写在 tags；0.4.0 里脉经 26:1、殿本 85:8、129:2 三条原因有误，已更正）。挑样与原始标签：ai-team domain/CV/A22/切字标注页-2026-11-29/（pick-ends-*.json）。

## 0.5.0：框贴着墨（11-30）
Sheldon 11-29 定字框不留 TIGHT_MARGIN 的 2px 边。金标 `tight` 按原图墨重收边，口径与 shrink-ink 金标同：在原框内取灰度 <128、8 连通面积 ≥30 的墨的外接框（面积 <30 的墨点不算；只收不放，不动人定的内容）；原框留在 `tight_margin2`。脚本 `retight2.py`。坐标右上原点、x＝W−1−左上 x（同 cell_shrink `bbox_page`）。cell_shrink 不开 `ink_trim` 的书，预测框比金标四边各大约 2px（不超过切笔／带渣容差 2，但小扁字 IoU@0.9 会掉）。

## 稳定锚（2026-11-30）
按 Sheldon 11-29 规矩（金标挂 u＋页图 bbox＋页图 sha），`scripts/anchor_cv2_cut.py` 给每格补了锚：页图 sha256／宽高取冻结原图；`bbox_xywh` 是 page_image_px@top-left；`u` 取 book-text 现行字格表同页（页图 sha 相同才比）IoU≥0.5 的格（`u_match: iou`），或其格中心落在本格内、≥70% 面积在本格内的唯一格（`u_match: contain`）。空白位、汉书（无 book-text）`u` 为 null。cut-bench 的页图 sha 记在各书 `bench.json` 每册 `page_image_sha256`。原有字段与框值都不变。

## 0.6.0：去上下版框线后复核（12-03）
Sheldon 12-02 定「带框」1px 也算。cv #2544（`cell_shrink.end_rule_trim`）把列端字框里的版框横线行剥掉后，43 格原金标被认出带进 1–3 行框线或线毛边（全唐文 6、朱楓林集 26、脉经 9、殿本 2）。新框经 Sheldon 12-03 复核 43/43 对，金标换成新框按 0.5.0 口径贴墨，status 改 fixed、tags `fix_confirmed_1203`，旧框留 `tight_prev_1203`。新框按 cv `eval/cut_tb_frame` 的尺子量残留框线 0 格。
