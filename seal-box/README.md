# seal-box —— 1c 印章外框金标

CV1，2026-11-28。评测：open-guji-cv `open_guji_cv/eval/seal_bench.py`。`expected.seals[]`：`kind`（stain 大印／crisp 小印）、
`bbox [x0,y0,x1,y1]`（规范空间：右上原点，x 向左，与产物同）。`label_origin: draft` 是现行预测当底稿、未经人核，bench 不计分。
现有 2 条都是 draft；缺：人标印章框（各书有印页＋无印页）。

## 史記大印（11-29，CV1）
`sj<册>:<页>` 40 方，来源 SJ 跑批线整理的册 yaml `params.seal_detect.overrides` 人核框（`ai-team domain/史記/bench取数-2026-11-29/史記大印清单.tsv`）。`stratum: wyg|big_seal`。
**注意**：这些框本来就是书级 overrides，现跑 `seal_detect` 会整页以 overrides 为准，recall 必为 1，没意义。跑 bench 时要把 overrides 清空：运行层参数 `{"seal_detect":{"overrides":{}}}`。卷首第 2 页的印走 `stain_pages` 自动检出，不在这份里。

## 全唐文（11-29，CV1）
`qtw<册>:<页>` 17 页 32 框（005、030、060、090、120 册抽样），来源 QTW 书级 `seal_detect.overrides`，QTW 11-29 逐页核过：28 框准，补 120:3、120:87 各 1 框。`stratum: qtw|manual_seal`。其余页（全书 469 页 875 框）等 QTW 逐册核完再收（脚本 ai-team `domain/CV/脚本/qtw_seal_overrides_to_seal_box.py`）。bench 现跑同样要清空 overrides。

## 人核印章页（11-29，CV1）
Sheldon 在标注页逐页核：殿本 14、脈經 9、汉书 9、无印对照 5，共 37 页（21 页有印、16 页无印），`stratum` 为 `keben|seal`、`mj|seal`、`wyg|seal`（无印页加 `_none`）。算法框原样接受或手改；覆盖原 vol01:1、mj01:3 两条 draft。脈經 mj01:1 算法判大印，人核无印（误报）；汉书 02:193 御印、脈經 mj05:5（5 方）为算法漏认或漏框的页。

## 来源与键（11-29，CV1）
本节各条人核金标：标注人 Sheldon，日期 2026-11-29，页数见上节；全唐文 17 页框来自 QTW 书级 overrides，QTW 11-29 核过。金标挂在 `anchor.book`＋`anchor.page`＋`anchor.sha256`（原图文件 sha256，换图源后可据此判金标是否失效）上；bench 只读本分片冻结的这份，不读标注页。史記 40 方的条目沿用 SJ 清单，11-30 已补 `anchor.sha256`（取自册页表 `guji source show 988g3f0wsu <册>` 的原图 sha256）。

## 印章漏认复核页（11-29 第二批，CV1）
Sheldon 在「印章漏认复核」标注页核了 15 页（27 页里点过的；点过才算金标，没点的不算）：殿本 6（5 页无印、vol20:282 有 1 方大印）、汉书 3（hs01:12 无印，hs01:188、hs06:119 各 1 方大印）、脈經 6（mj04:86、mj06:54 无印；mj01:5、mj03:5、mj04:3、mj06:5 各 5 方）。`stratum`：`keben|seal2`、`wyg|seal2`、`mj|seal_partial`（无印页加 `_none`）。**脈經印章只标了一部分**（Sheldon：「脉经太难认了，我只标了一些」），未标页不算金标，也不计漏检分母；以后印章优先修文渊阁一系（史記、汉书），脈經印章不再追。挂 `anchor.book`＋`page`＋`sha256`。

## 汉书 hs26 两处修正（11-30，CV1）
hs26:2 原标整页大 stain 为误框（图上只有右侧淡影，无实线印，CV0 11-30 定），改「无印」；新增 hs26:169（卷四十首页大印，整册扫描 big_seal 检出，CV1 看图核）。原图 /mnt/project-files/hanshu/hs26_p2.png、hs26_p169.png，sha 见条目 anchor。

## 全唐文撤 cover 的卷末藏书印页（11-30，CV1）
61 页（册 001–003、031、061–119，状态已推；其中 qtw090:74、qtw090:152 原已在，新增 59 条），每页左下角一方斑驳小印（003:102 上下叠两方）。框来自 QTW 册 yaml `seal_detect.overrides`（rev 1879440，QTW 人量），CV1 逐页看图核过全部贴合。001:46、001:50 看图无印，未收。现行 `seal_detect`（清空 overrides）这 61 页一方都认不出（模板分 0.11–0.15 < 0.25），所以跑 bench 同样要清空 overrides。032–060 的 18 页等 QTW 推完再收。stratum `qtw|cover_removed`。

## 朱楓林集印章（11-30，CV1）
Sheldon 在印章普查页逐页看 414 页缩略图（01–05 册），只点了 mbj1:9（序末两方藏印）、mbj1:37（右下一方淡印），其余按无印。有印 2 页 3 框（均 `crisp`，A21 按原图量框；37 页印色淡，框按轮廓），另取版面标注页里 8 页作无印对照（`mbj|seal_none`）。标注人 Sheldon，日期 2026-11-30，共 10 页。算法对这本书没有印章检出（未开 overrides 时 0 框），bench 召回预计为 0，如实记。

## 史記册首叶大印（12-01，CV1）
史記 02–42 册每册第 2 页（卷首叶）一方「文淵閣寶」大印，共 41 页，此前金标里没有任何首叶条目。SJ 11-30 跑批检出（cv dev 95ce4f7a，清 overrides、去 stain_pages 限制；清单 ai-team `domain/史記/卷首大印-1130/首叶大印检出.tsv`），用户 12-01 在核对页逐页点：**38 页『有印·框对』收入本分片**（`stratum: wyg|first_leaf_seal`，`label_origin: human`，挂 `anchor.book`＋`page`＋`sha256`）；**3 页『有印·框歪』（sj15:2、sj17:2、sj27:2）暂不收**，待出调框页重标。框＝机器框内按墨迹吸附到实际印框（规范空间右上原点；在约 660px 宽带框缩图上量，误差约 ±8px，用户确认的是机器框大致罩住印）。来源：SJ 检出＋用户核，日期 2026-12-01。记录数 179→217（+38）。

## 史記册末叶新检出大印（12-01，CV1）
sj06:93、sj10:98 两页册末叶，cv #2372 检出一方大印，SJ 看原图判真，Sheldon 12-01 在核框页逐页核：06:93「有印·框对」，10:98「有印·框歪」。06:93 用检出框，10:98 由 A21 按印轮廓吸附（右边收窄 115px）。`stratum: wyg|big_seal`，原图 sha256 挂 anchor。史記大印由 78 增至 80 印（本分片 sj 条目数 78→80 页）。标注人 Sheldon，日期 2026-12-01。

## 史記册首叶 3 页框歪补收（12-04，CV1）
sj15:2、sj17:2、sj27:2 三页，用户 12-01 点「有印·框歪」，原未收。A21 12-04 按原图墨点密度剖面（印的上缘、右缘比机器给的版框正方形更靠外）量框并叠图核过，规范空间右上原点，误差约 ±10px。`stratum: wyg|first_leaf_seal`，`label_origin: human`（有无印为用户判，框为 A21 量，同 sj10:98 先例）。本分片记录 +3（史記 first_leaf_seal 38→41 页，史記 sj 条目 80→83 页）。
