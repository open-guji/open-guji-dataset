# rare-char / mbj-98y6h42f41（朱楓林集 第 1 册 生僻字金标）

朱楓林集（book-text 98y6h42f41）第 1 册里，用户在待审页和网站精校页上直接填的字。用来量第三步「识字」对生僻字给不给得出候选、真字排第几。2026-11-30 由 CV3 建，CV0 转 Sheldon 的要求。

## 来源与标注
- 从中心库（只读，GUJI_DATA_TOKEN_READ，数据库 rev 1930544）取朱楓林集第 1 册的人裁事件，只收 `actor=user` 的 `confirm`，reviewer、批次、来源、level 都不带 AI 或模型的。AI 看图批（`MBJ-ai-yue-1130`、`MBJ-ai-yue3-1130`）和 14,000 多条机器自动入库事件都不收。
- 标注人：用户本人。三批人裁：
  - `H-web-1-2026-11-30-0955`（reviewer `1-r2`，11-30，用户在朱楓林集待审单 1-r2 上填，网站精校意见）：172 条，是主体；
  - `H-web-01-2026-11-27*`（reviewer Sheldon／sheldon，11-27，网站精校 001-r0、001-r1）；
  - `H-cold-0102-1126b／c`（11-26，冷启动字卡，旧切分，事件里没有 bbox）。
- 同一格（身份是永久编号 u）多次裁决取最后一次；`~u` 副本只用来补 u。
- 数量：**321 格**（去重后）。其中有字块图 239 格，无图 82 格（冷启动字卡事件没带 bbox，保留金标但不进评测）。

## 生僻分档
按 Big5 码表（Python 内置 `big5`）判，只用来分层，不是字的价值判断：

| tier | 含义 | 格数（有图） | 例 |
|---|---|---|---|
| `nonbig5` | Big5 里没有：扩展区字，以及宐勲衞畱囘这类基本区非常用码。**生僻字主体** | 88（72） | 宐 勲 衞 蕐 𣱵 䟦 |
| `big5_2` | Big5 次常用字表 | 34（25） | 淶 閫 懌 |
| `big5_1` | Big5 常用字表 | 199（142） | 大 書 軍 |

另有 `block`：basic（基本区）／extA／extB+／compat。`nonbig5` 里 extA 10、extB+ 15（其中有图 23）、基本区 63（有图 49）。共 41 个不同的生僻字（宐、勲最多）。

## 文件
- `items.jsonl`：每格一行，`layer=C`，格式同 `char-candidates`，另有：
  - `anchor`：`book／vol／page／col／slot／u／bbox／space／page_sha256`。身份用 **u**；换切分后用 **页号＋原图 sha256＋bbox** 找回。bbox 空间 `raw_page_px@top-right`（x 从右往左量），原图是 R2 页表 `98y6h42f41/1` r001 的页图，`page_sha256` 是页图文件的 sha256。
  - `crop`：`patches/` 里按 bbox 直接从原图裁的图（灰度，`kind=page_crop`，评测时照产线 `normalize_patch`）；没有 bbox 的格是 null。
  - `input.pool`：出单版产物包（`products/98y6h42f41/1/rev-1-r2`，2026-11-28 07:05Z）冻结的候选：3a glyph_match 前 5（`lib`）、3b rare_candidates（`rare`）、4b context_decide（`ranked`）。`pool_clean=true` 表示人裁晚于该包，3a 前 5 没泄漏；早于它的格 3a 不计分。`cut_changed=true` 表示该包切分和人裁时对不上（bbox 与包里 quad_page 的 IoU<0.8），不用候选。
  - `stratum`：`tier／block／rare／batch`。
- `patches/`：字块图。
- `baseline.json`：3c 基线（cv dev 上的 `eval_cands.py`，r5 emb-807344bd）。
- 重建：`python scripts/build_rare_char_mbj.py …`（open-guji-cv 仓，参数见脚本头）。

## 跑
```
PYTHONPATH=. python scripts/eval_cands.py <dataset>/rare-char/mbj-98y6h42f41 --part 3c --no-mlm --out r.json [--per per.jsonl] [--against baseline.json]
```
组名：`C·nonbig5`、`C·big5_2`、`C·big5_1`、`C·扩展区(extA/extB+)`、`C·非Big5且基本区`、`C·全部`。

## 基线（2026-11-30，只量有图格 239）
命中率 %，格式 top1／topN：

| 组 | n | 3a 前 5（无泄漏格） | 3b rare_candidates top10 | 3c r5 全字表 top1／top10／top50 |
|---|---|---|---|---|
| nonbig5 | 72 | 66.0 / 77.4 | 80.0 | 63.9 / 98.6 / 98.6 |
| 其中扩展区 | 23 | 0 / 41.7 | 40.9 | 39.1 / 95.7 / 95.7 |
| 其中基本区非常用码 | 49 | 85.4 / 87.8 | 97.9 | 75.5 / 100 / 100 |
| big5_2 | 25 | 40.0 / 55.0 | 100 | 96.0 / 100 / 100 |
| big5_1 | 142 | 70.7 / 75.8 | 89.9 | 74.6 / 88.7 / 93.0 |

3c 未命中的主要是 big5_1 里 16 格常用字（序、書、其、二……），原因没有逐个核，生僻字档以外，不在这条线上。

## 已知偏差
- 金标全部来自审查流程挑出的待审格，不是全书抽样，数字不能当全书准确率。
- 3a 是 2026-11-28 出单版的结果。11-30 批之前的人裁（11-27 批）当时可能已在库里，这些格 3a 不计。
- 3c 的 r5 向量来自字体渲染的模板，生僻字有字体才有模板，扩展区字 top1 偏低（39%），top10 才是 KPI。
- 冷启动 82 格无图，只留金标和 u。
