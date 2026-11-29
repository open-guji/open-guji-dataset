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
本节各条人核金标：标注人 Sheldon，日期 2026-11-29，页数见上节；全唐文 17 页框来自 QTW 书级 overrides，QTW 11-29 核过。金标挂在 `anchor.book`＋`anchor.page`＋`anchor.sha256`（原图文件 sha256，换图源后可据此判金标是否失效）上；bench 只读本分片冻结的这份，不读标注页。史記 40 方的条目沿用 SJ 清单，未补 sha。
