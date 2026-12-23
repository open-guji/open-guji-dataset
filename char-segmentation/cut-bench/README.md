# cut-bench：第二步「切字」整步固定样本集（金标）

归属：CV2。2026-11-23 起在 ai-team `domain/CV/A22/cut-bench/gold/` 维护，2026-11-28 搬进本仓（四大步验收 S12）。
打分脚本住 cv：`python -m open_guji_cv.eval.cut_bench`（freeze／run／score／gate，见 cv `doc/2-切字/README.md`「benchmark」）。

## 覆盖
| 书 | 册 | 页 | 测试集 random／hard（页） | 人核列（human＋checked） |
|---|---|---|---|---|
| 史記（988g3f0wsu） | 42 | 40 | 15／25 | 310 |
| 全唐文（995ejelvk0） | 053 | 40 | 18／22 | 321 |
| 殿本 四库总目（96mid1ogzk） | 01（11-29 前 vol01） | 40 | 27／13 | 333 |
| 脉经（99k3i35yww） | 01 | 35 | 12／23 | 420 |
| 汉书（988g89tszv，文渊阁写本） | 26、02、01 | 45 | 25／20 | 289（01 册 59 列为 level=ai；9 列 needs_fix 12-17 已转 ai 级 checked） |
| 朱楓林集（98y6h42f41，明萬曆刻本） | 1 | 16 | 6／10 | 133（另 113:1 needs_fix） |

朱楓林集、汉书只核到字数与大致位置（checked_level count），9 列待修（26:10:2、6、7、8 与 02:2:2、3、5、8 两个卷首页，02:159:5）。

## 文件
- 页单以 `testsets/<书>/pages.yaml` 为准：`bench.json` 的 `vols.pages`、`splits`、`pages_ref`、`pages_sha` 由 `python testsets/gen.py bench` 生成，不手改（见 testsets/README.md）。`status: fixed_pending`＝看图改过框、等确认页的列，`origin_before` 记它原来的 label_origin。
- `<书>/bench.json`：册、页、冻结时的产物包、测试集划分 `splits`（random＝随机整页，量真实准确率；hard＝有人钉的页与点名难例，偏低）。
- `<书>/<册>-<页4位>.jsonl`：一列一行。`label_origin`：human＝人钉或人修过、Sheldon 确认；checked＝算法格经人抽查全对（`checked_level`：count 只核到字数与大致位置，cut 切点也核过）；silver＝没抽查的草稿（`status: draft`，不计分）。`status: needs_fix` 金标待修，不计分。
- 每列：`n`、`kinds`（L1 字数与类型序列），`cells[]`：`slot`、`sub`、`kind`、`quad`（L2 格四边形）、`tight`（冻结时的紧框，**不是金标**：人钉只定上下，左右沿用列宽）。坐标一律原图 raw_page_px@top-right。
- 格的键（册:页:列:slot）挂在原图坐标上，拉直、缩放怎么改都不失效；殿本 11-04 换过图源，本集按新图源。

## 用法
冻结输入（原图、第一步产物、册配置）要从中心库与产物包取，见 cv `open_guji_cv/eval/cut_bench.py` 模块头；
`freeze --gold-from <本目录>/<书>` 直接拷本集金标，不再从产物包起草稿。

## 字金标 chars.jsonl（CV3，2026-11-30 起）
实页端到端识字 bench（`read-3a-page`，CV3 Q9）与本集共用页单：每书 `chars.jsonl` 给 `splits` 页里计分列的每个非空白格挂一个字，一格一行。
- 第一行是文件头 `{"_meta": …}`：对应的 cut-bench 版本、book-text 提交、产物包标签、各来源档格数、`agree_audit`（抽检结果）。
- 主键＝`page_image_sha256`＋`bbox_xywh`（page_image_px@top-left，金标 quad 的外接框），有 `u` 带上；`col`／`slot`／`sub` 只备查。
- `char` 取 book-text 现行字格表里这个 u 的字；`src`：`human` 人裁放行、`agree` 放行字＝参校字＝现行文本、`text` 其余有字的格、`unknown` 没有文本。识字主指标只在 human＋agree 上算。
- 生成：`python scripts/build_cut_bench_chars.py --book <短名> --pack <产物包根> --book-text <检出> --raw <原图根> --write`。本集改了格（升版本）后要重跑；CV2 改金标格数时在版本节列出受影响的列，CV3 跟着重出。
- 现有：史記 42（6,412 格：agree 6,324、human 27、text 43、unknown 18）、全唐文 12 册（10,654 格：agree 10,308、human 39、text 277、unknown 30）、脉经册 1（59 页 11,337 格：agree 8,910、human 1,484、text 926、unknown 17；册 2 等 book-text 有文本再出，文件头 `skipped_vols`）。汉书（cut-bench 1.8.1，01／02／26 册计分格 7,625，**全部 `src=unknown`**：汉书还没有 book-text，没有字；`read-3a-page` 能 plan 但没有可计分格，等文本到了重出）。

## 版本
- 1.16.7（2026-12-22，CV2）：後汉书 10 册 58 页原图被重裁（底边补 61px），bench.json 该页 sha 改指现行图，坐标不动；全部 8 书页 sha 已对现行页表核过。
- 1.16.8（2026-12-22，CV3）：最终版，金标不变。houhanshu/chars.jsonl 里 10 册第 58 页（3、4 列共 84 行）的 page_image_sha256 改指 1.16.7 的现行原图，其余行不变；builder 在四册 349 页上不再报 sha 不符。说明：25:63:5 有字的 12 行标 src=hold 暂不计分——现行 main 包切分与对位都对（21 格对 21 字，奏＝第 1 格），缺「奏」的是 12-12 旧版整理本导出，25 册落册、整理本重导出后重建并恢复计分。
- 1.16.9（2026-12-22，CV2）：朱楓林集册1 7 列（36:9、76:4/6/7、113:4/8/9）金标改空列 n=0：1 倍看原图只有污点、没有字，原先把污点当 1 字，cut-2d 护栏 lost_cols 误报 7。原值留 cells_was。
- 1.16.10（2026-12-22，CV2）：史記 42:93:6 末格「露」金标下边由 2544 改 2589：原框切掉字脚，同格紧框本来就到 2586（1 倍看图核过）。原值留 quad_was。
- 1.16.5（2026-12-22，CV2）：更正 1.16.3 理由——後汉书 25 册 25、63、64 页原图后来被换过，25:63:5 金标画在旧图上；bench.json 这三页 sha 改指现行原图，坐标不变。
- 1.16.6（2026-12-22，CV3）：金标不变。houhanshu/chars.jsonl 补进 450 行（金标在 1.14.0 之后新增、chars 没重建的格，分布在 01/02/10/25 册十几列；agree 407、text 15、unknown 28），已有行逐字节不变。01/02/10 用 12-14 main 包（cv0.10.73 t2）、25 册用 t3-a3，book-text 仍 be405aaa，与表头一致。未动：10 册第 58 页（第 3、4 列共 84 行）图 sha 仍是旧图 79671f…，现行原图已换成 641b6b…，bench.json 没跟，build_cut_bench_chars 对这页仍报 sha 不符，等 CV2 核对。
- 1.16.3（2026-12-22，CV2）：**金标变化**——後汉书 25:63:5（格线整体偏离原图字 40–60px，改为现行包切分）、25:33:8（末格只有版框线，改 blank），review 追加 actor_level=ai 更正记录（不进主分）；chars.jsonl 未动，25:63:5 的 21 行需 CV3 重跑。起因：SCADA 预警後汉书 cut-2d lost_cols=1。
- 1.16.4（2026-12-22，CV3）：金标不变。houhanshu/chars.jsonl 只重做 25:63:5（21 行，按 12-20 main 包 cv0.11.29 job29792-a4 与现行原图重新对位；该列 book-text 缺「奏」，文本整列错位一字，凡有字的 12 行标 src=hold 暂不计分，pack_char＝ref_char 为图上字）并去掉 25:33:8 末格（blank）那一行，其余行逐字节不变。注意：bench.json 里 25 册第 25、63、64 页的 page_image_sha256 仍是旧图，现行原图已换，build_cut_bench_chars 对这三页会报 sha 不符，需 CV2 核对。
- 1.16.0（2026-12-17，CV2）：**金标变化**——37 列 needs_fix→checked(cut)（review.actor_level=ai，不进主分、进 by_actor.ai；用 --include-ai 并回）：後汉书 21（01:62:4、02:7:5、10:3:2、10:5:3、10:37:2、10:127:7、10:127:8、10:142:4、10:144:8、10:168:6、10:178:1、10:179:1、10:187:1、10:192:4、10:209:3、25:20:1、25:25:1、25:25:8、25:42:8、25:64:7、25:107:3）、汉书 9（02:2:2、2:3、2:5、2:8、159:5；26:10:2、10:6、10:7、10:8）、史記 6（42:2:4、27:4、27:5、43:6、94:7、96:5）、三国志 1（04:45:7）。方法：这些列的旧格（needs_fix）是旧产物的错切；cv dev 81386eed 产物（bench P0 基线）CV2 原图 1 倍连邻格逐格看整列切对，用 row_segment 现产物 quad_page 与 cell_shrink 字框重写格，tag regraded_1217。仍留 needs_fix 4 列：後汉书 01:19:2（页缘小字列框叠）、02:77:1（印压）、25:103:4（印压题名）、25:62:7（「督」双框）。脉经 17 列、全唐文 3 列未复核。因为格线取自现算法产物，这些列只能当回归守卫（现算法不得变差），不能证明算法对。受影响：chars.jsonl 这 37 列（原不计分）如需字金标由 CV3 重出。明细 ai-team domain/CV/A22/切分修复复盘与bench覆盖-2026-12-17/E1/。
- 1.15.0（2026-12-14，CV3）：补 chars.jsonl：殿本 5,009 格（human 329、agree 4,595、text 78、unknown 7）、後汉书 9,029（agree 6,547、text 32、unknown 2,450：格对不上产物包）、三国志 9,806（agree 7,166、text 32、unknown 2,608）、朱楓林集 4,705（agree 4,338、human 103、text 218、unknown 46）。金标格不变。
- **计分口径（sheldon 12-06 定，cv #2707 已实现）**：`review[]` 里 `actor_level: ai`（无 human）的列入库，但 `cut_bench score` 的主分与出口闸只算非 ai 级；ai 级单独报 `by_actor.ai`（回归集，循环金标不能证明达标）；`--include-ai` 并回。本仓没有自己的计分脚本，统一用 cv 的 `eval/cut_bench`。
- 1.12.0（2026-12-07，CV2）：**金标变化**——朱楓林集 16 列 Sheldon 整列核对（cutlat-mbj-1207）：14 列 count→cut，2 列点错已修待再确认（1:113:1 格界、1:82:6「并」格）。见 metadata.json changelog。
- 1.11.0（2026-12-07，MJ）：脉经册 3–6 无金标机检 30 页回收 351 列 level=ai（count），9 列存疑留草稿；按终稿切分取格；待 GM2／CV0 freeze。见 metadata.json changelog。
- 1.10.0（2026-12-06，GM1）：朱楓林集册 1 体检 30 页回收 207 列 level=ai（count）；见 metadata.json changelog。脚本 `build/recover_ungolded.py`（无整理本册回收金标的可复用步骤）。
- 1.9.0（2026-12-05，CV2）：**金标变化**——字间线位核对：殿本 01 册 87 线（66 列）、汉书 28 线（21 列）、史記 1 线、朱楓林集 1 线，Sheldon 12-05 cut_check 页逐条核（86＋26 认建议线，5 条拖线）；只改线位并打标 `linefix_1205`，checked_level 不变。明细 `<书>/reviews/line-check-1205.json`。
- 1.8.2（2026-12-05，CV2）：汉书 02／26 的 13 列经 Sheldon 12-05 标注页人核（整列对，level=human），checked_level count→cut（11 列升级，26:6:1、26:75:2 原已 cut）；格线未改，明细 `hanshu/reviews/hs-linecheck-1205.json`。人核后 vline_track 关谱系的金标线得证，bench 判开关优劣时这 13 列可信。
- 1.8.1（2026-12-05，CV2）：汉书 01 册 61:3（5→7 格）、61:6（7→4 格）按 WYG 新包 #22192（标签 cv0.10.32-c7-g-e3b0c4-b37-wy8-pins1205）取框，1 倍看图全对，needs_fix→checked(cut)，01 册计分 59 列（level=ai）。
- 1.8.0（2026-12-05，CV2）：**新增汉书 01 册 15 页 2d 金标**（硬闸「金标样本 col_exact≥0.95」要）：随机对照 5 页（5、8、112、157、174，37 列全对，checked cut）＋难例 10 页（10、12、24、33、53、61、65、68、79、179；计分 20 列：WYG 12-05 看过的未清列与正文钉列，61:3、61:6 后按新包 #22192 取框转 checked）；共计分 59 列。**全部 level=ai**（agent 看图，无 Sheldon 人裁），明细 `hanshu/reviews/hs01-gold-1205.json`。页单 `testsets/hanshu/pages.yaml` 1.2.0（原 col-kind 页 53、61、179 加 cut-bench；52、54 仍只有 col-kind）。包 #22063（cv0.10.32-c7-g-e3b0c4-b37-wy8）；bench.json 里 01 册只有 source／pack 记录，**冻结包需 GM2／CV0 另跑 freeze 并重标基线**。
- 1.3.1（2026-11-30，CV2）：史記 12 列 checked 金标改 18 条格线（Sheldon cut_check 页逐条核，旧线压字），见 `shiji/reviews/line-fix-1130.json`。
- 1.3.2（2026-11-30，CV2）：史記 61 列 checked 金标再改 99 条格线（压墨线 81＋现行切线偏差 30，Sheldon cut_check 页逐条核：88 认建议线、11 拖新线），见 `shiji/reviews/line-fix-1130b.json`。新旧金标下同一产物列全对 281→279／310。
- 1.4.0（2026-11-30，CV2）：新增脉经册 1 剩余 24 页（checked 247＋人钉 4 列）、全唐文 031–058 难例 24 页（checked 152＋人钉 37 列），页单在 `<书>/bench.next.json`，**bench.json 等 v0.10.9 发完再并**；34 列改过框待确认（`status: fixed_pending`，不计分）；脉经册 1 改 16 条格线。详见 metadata.json changelog。
- 1.4.1（2026-11-30，CV2）：全唐文 053 册 6 格类型改右半格 jiazhu_a（「闕 N 字」跨列的单个右半小字，原标大字 4、雙行 2），见 `qtw/reviews/que-half-1130.json`。
- 1.5.0（2026-11-30，CV2）：页单改由 `testsets/<书>/pages.yaml` 生成；两份 bench.next.json 并进 bench.json 后删除，脉经 35→59 页、全唐文 40→64 页（新增页都在 hard 档），其余四书页单不变。
- 1.5.1（2026-12-01，CV2）：脉经册 1 两格类型改正：22:6 第 20 格（列尾並排两小字）大字改 a＋b；63:7 第 10 格删空的左半格。见 `maijing/reviews/kind-fix-1201.json`。
- 1.5.2（2026-12-01，CV2）：34 列修框确认页收回：27 列转 checked 计分，7 列点错改 needs_fix 待再修。见 `<书>/reviews/confirm-q1-1201.json`。
- 1.5.3（2026-12-01，CV2）：点错的 7 列看图重修，改回 fixed_pending 等确认。见 `<书>/reviews/refix-q1-1201.json`。
- 1.6.0（2026-12-01，CV2）：加脉经册 2 难例 55 页（hard 档）：计分 80 列（checked 43＋MJ 人钉 37），25 列点错待修，其余 silver 草稿。详见 metadata.json changelog。
- 1.6.1（2026-12-01，CV2）：脉经册 2 点错的 25 列重修 21 列（fixed_pending，待确认），4 列留 needs_fix；计分列不变。
- 1.6.2（2026-12-01，CV2）：脉经册 2 73:10「一止」拆成两格，checked 撤回待确认；册 2 计分列 80→79。
  - 脉经册 2 上轮点错 25 列里没修的 4 列（状态仍 `needs_fix`、不计分，不是判为不用修）：17:1 第 5、6 格是三行极小字的注中注，现有格式（大字／a／b）表达不了，留作格式案例；36:10、45:5、41:7 人点了具体格，Q2 拿参校本逐列对位核过都是 20 格 20 字、没有并格劈字；看图是上下字笔画相接或交叠（「中」的竖尾进「虚」「寒」，「皮」的捺压「膚」），直线切不开，归折线（Q6）去解，直线切分口径下不计分。
- 1.6.3（2026-12-01，CV2）：收回 7 列再确认页（全对→checked）与脉经册 2 重修 22 列页（16 对→checked，6 错退回 needs_fix）；册 2 计分列 79→95。
- 1.6.4（2026-12-01，CV2）：脉经册 2 再点错的 6 列第二次重修（fixed_pending，待确认）；计分列不变。
- 1.6.5（2026-12-01，CV2）：脉经册 1、全唐文新页的格补稳定锚 u（8224 格）；脉经册 2 等 book-text 有了再补。
- 1.6.6（2026-12-01，CV2）：收回脉经册 2 第三轮 6 列（5 对→checked；48:3「尸」「至」误并拆回、再修待确认）；册 2 计分列 95→100。
- 1.6.7（2026-12-01，CV2）：全唐文两列改金标（050:93:2 补列尾漏的「也」，046:87:4 删列首空格）。
- 1.6.8（2026-12-01，CV2）：汉书 26 册 5 列格线改正（10:3、119:4、95:8、6:1、151:8；原线是旧产物银标、4 列穿字），Sheldon cut_check 逐格核；3 列→checked（cut），95:8、151:8 各一条线点错重定、fixed_pending 待确认。见 `hanshu/reviews/line-fix-1201.json`。
- 1.6.9（2026-12-01，CV2）：收回脉经册 2 48:3（对→checked，册 2 计分列 101）与朱楓林集回归页 19 列（16 对→checked，3 列删非字格待确认）；朱楓林集加 7 页、页表加 regress 档。
- 1.6.10（2026-12-01，CV2）：全唐文「闕N字」半格五列改金标（三列删空的左半格，两列大字改右半小字）。
- 1.6.19（2026-12-01，CV2）：汉书三册冻结包第三次重冻（cv 0.10.12，stain_fit 缺省开），替换 #308 过渡版。
- 1.6.18（2026-12-01，CV2）：汉书三册冻结包升钉（cv 0.10.12）重冻，索引带 param_parts。
- 1.6.17（2026-12-01，CV2）：汉书 26 册 75:2 一列格线改正（原线 6 处穿字，Sheldon cut_check 26 格全对→checked cut）；见 `hanshu/reviews/line-fix-75-2-1201.json`。
- 1.6.16（2026-12-01，CV2）：汉书三册冻结包换成含 border_detect_gate、cut_gate 的包重冻。
- 1.6.15（2026-12-01，CV2）：汉书 01 册 5 页冻结包按 vline_track:false 重冻。
- 1.6.14（2026-12-01，CV2）：汉书 02／26 冻结包按 vline_track:false 重冻（cv 0.10.7，GM2 代跑）；金标不变。
- 1.6.13（2026-12-01，CV2）：史記 03 册加 4 页夹注段尾回归（35、76、84、96），Sheldon 确认 5 列全对转 checked；03 册冻结包另立（after-layout dd6f0a636d9b、after-cut 7b9033ac3757）。
- 1.6.12（2026-12-01，CV2）：脉经册 2 的 22:2 列首格改并排小注（slot 1 拆 a＋b，26→27 格；Q3 小注线程核出，对图确认「脉也」两小字），状态 fixed_pending。
- 1.6.11（2026-12-01，CV2）：收回第十批确认页，8 列全对：汉书 26 两列、朱楓林集三列转 checked 计分，全唐文两列补确认记录。
- 1.7.0（2026-12-02，CV2）：**金标变化**——脉经册 1 的 10 列 13 条格线按人审改：判官挪线后 Sheldon 人审，cut-2d 里这些 checked 列「翻转变坏」的线都是新线对（旧线偏粗）。来源 `cut-judge-review` 0.1.0（#343），明细 `maijing/reviews/judge-flip-1202.json`，旧版不动。
- 1.7.1（2026-12-03，CV2）：**金标变化**——脉经册 1、2 的 15 列 21 条格线按看图改（判官 A/B 变坏 19 列里 14 列旧 checked 线压字），明细 `maijing/reviews/judge-flip2-1203.json`，旧版不动。
- 1.7.2（2026-12-03，CV2）：**金标变化**——脉经 10 列 checked 金标改 `needs_fix`（不计分，待重修）：1:11:12、1:14:9、1:42:5、1:51:3、1:51:7、1:55:11、1:57:4、1:58:3、1:61:5、2:54:12。出口闸核对时发现金标本身有错：框线／污点／折痕当成字 6 列，并格劈字 4 列；现行切分与金标一致，所以一直记「对」。找法：①`row_segment` 记成字而 `cell_shrink` 判成空格、金标也当字的格；②字框质量模型 cellq_v2 在「金标说对」的列上报高分的格；CV2 原图 1 倍连上下邻格逐格看。明细 `maijing/reviews/gate-audit-1203.json`。提醒照旧：checked(count) 只核到字数，这类列还会有。
- 1.7.3（2026-12-03，CV2）：**金标变化**——脉经 3 列 checked 金标改 `needs_fix`（不计分，待重修）：1:48:7、1:56:10、1:57:8。出口闸核对续：这 3 列金标格线继承当时的切分（checked 只核到字数），格线偏低 25–65px——两列的线落在「氣」的字头与下半之间，一列劈在「胃」的田与月之间；字框质量模型 cellq_v2 在这 3 列报高分，CV2 原图 1 倍连上下邻格逐格看过。明细 maijing/reviews/gate-audit-1203b.json。
- 1.7.4（2026-12-03，CV2）：**金标变化**——史記第 42 册 5 列 checked 金标改 `needs_fix`（不计分，待重修）：42:2:4、42:27:5、42:43:6、42:94:7、42:96:5。出口闸核对（史記）：金标格线继承当时的切分（checked 只核到字数），格线落在字里 45–55px——「嘉」的士头划进上格、「等」的寸钩／「年」的竖尾划给下格、「當」被劈、「參」只框住上半；字框质量模型 cellq_v2 在这些列报高分，CV2 原图 1 倍连上下邻格逐格看过。全唐文同法核过，金标无错。明细 shiji/reviews/gate-audit-1203c.json。
- 1.7.5（2026-12-03，CV2）：**金标变化**——脉经 2:67:12 第 15 格 a（「一」）格底改到本格格底（同 15b）：原线抄自书仓钩子 row_split 多切的一行，明细 `maijing/reviews/dense-rows-1203.json`，旧版不动。
- 1.7.6（2026-12-03，CV2）：**金标变化**——脉经 1:41:1 第 20 格 b（「也」）格底改到本行字距处（同 20a）：密排小注行尾的空白不并进末格。明细同上，旧版不动。
- 1.7.7（2026-12-05，CV2）：**金标变化**——脉经册 2 的 4 列：2:16:11 第 5 格「酸」（大字）原拆成夹注 5a/5b，合成一格；2:7:8、2:13:6、2:44:4 的 7 条格线（原切过氣、然、羹）改为 MJ 人钉线。明细 `maijing/reviews/gold-fix-1205.json`，旧版不动。
- 1.6.20（2026-12-02，CV2）：脉经册 2 金标订正 2 处：76:2 删页脚框线碎段第 20 格（n 12→11）；22:8 第 5 格 b 框底收到字高。
- 1.0.0（2026-11-28，CV2）：从 ai-team cut-bench gold 原样搬来（截至 11-25 v1.1 修正、11-27 折线不在这里，折线在 `cut-lattice/polylines.jsonl`）。
- 1.2.1（2026-11-29，CV0）：殿本册号 vol01→01（统一册号位数），只改文件名与册键。
- 1.2.0（2026-11-29，CV2）：加朱楓林集册 1 共 16 页（hard＝主包上按列难度分挑，random＝10–113 页 seed 1129；抽样与脚本见 ai-team domain/CV/A22/切字标注页-2026-11-29/）。
- 1.1.0（2026-11-29，CV2）：加汉书 26、02 共 30 页（页单与抽样见 ai-team domain/CV/A22/写本切字适配-2026-11-29/）。

## 稳定锚（2026-11-30）
按 Sheldon 11-29 规矩（金标挂 u＋页图 bbox＋页图 sha），`scripts/anchor_cv2_cut.py` 给每格补了锚：页图 sha256／宽高取冻结原图；`bbox_xywh` 是 page_image_px@top-left；`u` 取 book-text 现行字格表同页（页图 sha 相同才比）IoU≥0.5 的格（`u_match: iou`），或其格中心落在本格内、≥70% 面积在本格内的唯一格（`u_match: contain`）。空白位、汉书（无 book-text）`u` 为 null。cut-bench 的页图 sha 记在各书 `bench.json` 每册 `page_image_sha256`。原有字段与框值都不变。
