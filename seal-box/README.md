# seal-box —— 1c 印章外框金标

CV1，2026-11-28。评测：open-guji-cv `open_guji_cv/eval/seal_bench.py`。`expected.seals[]`：`kind`（stain 大印／crisp 小印）、
`bbox [x0,y0,x1,y1]`（规范空间：右上原点，x 向左，与产物同）。`label_origin: draft` 是现行预测当底稿、未经人核，bench 不计分。
现有 2 条都是 draft；缺：人标印章框（各书有印页＋无印页）。

## 史記大印（11-29，CV1）
`sj<册>:<页>` 40 方，来源 SJ 跑批线整理的册 yaml `params.seal_detect.overrides` 人核框（`ai-team domain/史記/bench取数-2026-11-29/史記大印清单.tsv`）。`stratum: wyg|big_seal`。
**注意**：这些框本来就是书级 overrides，现跑 `seal_detect` 会整页以 overrides 为准，recall 必为 1，没意义。跑 bench 时要把 overrides 清空：运行层参数 `{"seal_detect":{"overrides":{}}}`。卷首第 2 页的印走 `stain_pages` 自动检出，不在这份里。
