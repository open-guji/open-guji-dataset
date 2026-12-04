# glyph-match —— 字形匹配基准

被测对象：`open-guji-cv` 的匹配栈（normalize_patch → 特征 →
verify_pair_cov 排序）。与 `char-clustering`（聚类 purity）互补：
这里量的是**单对排序**——同字形必须比形近异字更匹配。

| 分片 | 单元 | 数量 | 说明 |
|---|---|---|---|
| [triplets](triplets/) | 三元组 | 98（hard 38 / control 60）| 体检人裁产出的排序金标 |
| [pairs-siku-v2](pairs-siku-v2/) | 图块对 | 27,370 | 殿本人裁金标（char-clustering 004）派生的阈值标定集，2026-11-05 冻结 |
| [pairs-shiji](pairs-shiji/) | 图块对 | 23,884 | 史記人裁金标（005）派生 |
| [pairs-qtw](pairs-qtw/) | 图块对 | 26,587 | 全唐文人裁金标（006）派生 |
| [advset-siku-v2](advset-siku-v2/)、[advset-shiji](advset-shiji/)、[advset-qtw](advset-qtw/) | 题（留出字刻例＋候选） | 1,550／919／1,704 题 | 3a 子基准 A2「库外拒识」：库里没有的字 vs 形近对家与生产粗排候选，量匹配层误认（cv `scripts/eval_advset.py`；2026-11-23 冻结，见下节） |
| [damaged-siku-v2](damaged-siku-v2/)、[damaged-shiji](damaged-shiji/) | 查询格＋固定候选池 | 554／261 格 | 3a 子基准 A5 退化：真实残损（残笔／细笔／对照），字是人裁（cv `scripts/eval_match_pool.py`；2026-11-23 冻结） |
| [openset-regress](openset-regress/) | 格（人裁金标＋期望降档／不降） | 12 格（含 human_rule 7；攒够 30 再登 bench） | 3a 库外反证 open_set 真错回归集（CV3 Q2，2026-12-01 起） |
| [bench](bench/) | 分档标注＋基线 | 3 书 | 新图×字形库 比对基准（查询用 char-clustering 三书人裁分片，2026-11-06） |


## advset-*：库外形近字对抗集（A23，2026-11-23 冻结）

来源：ai-team `domain/CV/字形领域/5a相似度CNN深化-2026-11-15/advset/`（11-15 建，做法见该目录 `code/advset_build.py` 模块头）。
原集只存刻例 id，图块在当时的 glyph.db 里；这里用 `scripts/build_glyph_advset.py` 按 11-22 中心库 main 的库取 `derived.norm`
（64×64 归一图）落进 `crops/`，**打分只看分片、不碰字形库**。

- `items.jsonl`：一行一题 `{query_id, held, query_provenance, candidates: [{id, char, partner, variant}]}`。
  `held` 是留出字（当库外字），`partner` 标形近对家（否则是生产粗排 HOG 前 15），`variant` 标同形异码／异体（逐码位判，单列一层）。
- `info.json`：来源库 sha、和原集的差别（已撤库刻例去掉、库订正过标签的题丢掉、候选现标签等于留出字的去掉）。
- 判官用生产的：殿本、史記覆盖分 `verify_pair_elastic`；全唐文 `sim_model: glyph_sim_qtw` + `fuse: mean`。
- **已知偏乐观**：现役 CNN 用全库训，留出字的刻例在训练集里；训练隔离的版本另做（识字 benchmark 第 2 期 c）。

基线（cv 21be710）：

| 分片 | 判官 | 形近误认（题） | 其中对家 | 异体下 same |
|---|---|---|---|---|
| advset-siku-v2 | 覆盖分 | 34／1,549 | 23 | 11／392 |
| advset-shiji | 覆盖分 | 7／919（与 11-15 原集一致） | 7 | 1／293 |
| advset-qtw | CNN+fuse | 0／1,691 | 0 | 0／189 |

## damaged-*：真实残损集（A23，2026-11-23 冻结）

来源：ai-team `domain/CV/字形领域/5a相似度CNN深化-2026-11-15/残笔细笔/金标/真实残损集.tsv`（11-16 建）。字是人裁金标；「残笔／细笔」属性是规则（缺失率、墨量比）加看图定的，不是人标。
`scripts/build_glyph_poolset.py` 按 11-22 中心库 main 的库为每格建固定候选池（按物理格留一：同字 HOG 前 8 例、最像的 8 个异字各 3 例、形近表对家），
查询与候选的归一图都落进 `crops/`，打分不再碰库。殿本有 6 格残笔已撤库、没有归一图，没收（见 info.json）。

`items.jsonl`：`{query_id, gold, kind, candidates: [{id, char, same}]}`。

基线（cv c0e4bf7，生产判官＝覆盖分）：

| 分片 | 全部首位 | 残笔首位 | 细笔首位 | 对照首位 | 全部放行 | 误放 |
|---|---|---|---|---|---|---|
| damaged-siku-v2 | 90.4% | 69.9%（83） | 98.6%（71） | 93.2%（400） | 19.9% | 9 |
| damaged-shiji | 95.4% | — | 90.2%（61） | 97.0%（200） | 28.7% | 3 |

参考（非生产）：`--sim-model models/glyph_sim_qtw/model.pt` 的 CNN 一路殿本残笔首位 85.5%、误放 0。

## nearform-qtw：形近字组（3a A6，CV3 2026-11-23 冻结）

来源：ai-team `domain/CV/字形领域/形近字组字形判别基准-2026-11-18/data/`（OCR 研究 11-18 建，三轮人裁 11-17 夜并成最终标签）。
全唐文 001–045 册，118 对（己已／已巳／己巳／望朢 整对不用）、34,041 格、40,259 个「字对×格」。
`scripts/build_nearform_qtw.py` 按 `boxes.jsonl` 从原图（`guji source pull --book-id 995ejelvk0`，页表 r001）裁灰度块
（x 从右起量，裁 `im[y0:y1, W-1-x1 : W-1-x0]`），cv `normalize_patch` 归一成 64×64，packbits 存 `crops.npz`；打分不碰原图。

`items.jsonl`：`{pair, a, b, kind(异字/异体), ctrl, id(册:页:列:位), v, split(册号奇＝dev), fold(OCR 三折), released(放行字), gold, flipped, label_src, tier, hard}`。
`label_src`：人裁（80 对有逐格改标：翻 1,841、不计 62 已剔）／放行字（对里没人改）／文意（千干、日曰、天夭：人看字形也分不开，标签由文意定，评测单列）。
格号是 b1 切分的旧键（册:页:列:位），切分一改就对不上；框表和格号逐行对应，要换切分时按框重挂。

基线（cv `scripts/eval_nearform.py`，全唐文生产嵌入 glyph_sim_qtw 对 11-22 中心库 main 全唐文库 74,739 例近邻，同一物理格的 3,417 个库刻例已去掉）：

| 口径 | n | 全库首位对 | 对家误认 | 两字间判对 |
|---|---|---|---|---|
| 头条（不含文意三对） | 38,028 | 95.72% | 651（1.71%） | 98.01% |
| 　dev／test | 19,813／18,215 | 95.53／95.93% | 361／290 | 97.90／98.13% |
| 文意三对 | 2,231 | 85.30% | 309（13.85%） | 86.10% |

对家误认最多：日曰 207/1339、千干 98/602、簡𥳑 51/290、卑皁 38/165、冑胄 36/110、迥迴 33/352。
注意：glyph_sim_qtw 是用全唐文全库训的，库里含这批格的刻例，数偏乐观；比算法时只比 test、改模型时用 `train_exclude/` 那套隔离重训。

## train_exclude/：训练隔离清单（A23，2026-11-23）

识字评测分片里的查询格（`<书>.cells.txt`）和对抗集留出字（`<书>.held_chars.txt`）不许进相似度 CNN 的训练，否则 CNN 一路的数偏乐观
（现役 `glyph_sim_qtw`、`glyph_sim_base_v1` 训练时没有这份清单，对抗集与残损集的 CNN 数要当上限读）。
`python scripts/build_train_exclude.py` 从各分片汇出；训练时给 cv `train_glyph_sim_cnn.py --exclude <书>.cells.txt --exclude-chars <书>.held_chars.txt`。

dev／test：识字评测器按格号册号奇偶分（奇数册 dev、偶数册 test），调门槛、挑方法只看 dev，报数看 test。
