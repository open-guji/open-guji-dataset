# page-survey —— 1a 页面预检（尺寸异常页）

CV1，2026-11-28。评测：open-guji-cv `open_guji_cv/eval/survey_bench.py`。信封见 layout/README。
`input.width/height` 是原图像素尺寸（冻结的上游输入，不需要图）。`expected.odd/kind` 是判据结论。
**种子 134 条全是 `label_origin: rule`**（按 cv d040498 判据快照，取自版面标注包原图），只能当回归，不是人核金标；
册内页数 <3 的册不放。缺：整册尺寸表、人核异常页名单。

## 人核（11-29，CV1）
汉书 02、全唐文 060、脈經 02、殿本 vol10 四册共 642 页，Sheldon 逐册看缩略图，只标异常页（其余按正常）。`label_origin: human`；`expected.odd` 只对尺寸异常类（拼页、残页）为真，`expected.human_kind` 是用户点的类型（cover 书衣、blank 空白、small 残页、join 拼页）。汉书 02:1 用户点「残页」，页面实为封面＋校官名双叶拼页，kind 取双叶横拼（待确认）。脈經 02:1、78 书衣，2、3、4、77 空白，全唐文 060:93 书衣——这些不是尺寸异常，odd 为假，留作页型／空白金标。算法反色带在汉书 02:193（御印里），用户未标反色，视为误报。

## 来源与键（11-29，CV1）
本节各条人核金标：标注人 Sheldon，日期 2026-11-29，页数见上节；全唐文 17 页框来自 QTW 书级 overrides，QTW 11-29 核过。金标挂在 `anchor.book`＋`anchor.page`＋`anchor.sha256`（原图文件 sha256，换图源后可据此判金标是否失效）上；bench 只读本分片冻结的这份，不读标注页。史記 40 方的条目沿用 SJ 清单，未补 sha。
