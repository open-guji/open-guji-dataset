# layout —— 第 1 大步「版面」几何金标

> A21，2026-11-23。评测代码在 open-guji-cv：`open_guji_cv/eval/layout_metrics.py`（指标）、
> `layout_gold.py`（适配器、体检）、`layout_bench.py`（入口）。

## 测什么

版面 = 直线（含破损线）→ 边框 → 界行 → 页型 → 几行几列。本分片是这一步的**几何金标**：
每页一条，记人核过的线的位置，不是「探测对不对」的判决。其他分片（`border-detection/*`、
`page-geometry`、`page-type`）仍留着，作历史回归和判决式护栏。

## 条目（统一信封，`items.jsonl`）

```json
{"id": "vol05:89", "anchor": {"book": "vol05", "page": 89, "source_rev": 5},
 "input": {"image_sha256": "…", "width": 2400, "height": 3200},
 "expected": { …LayoutDoc… },
 "label_origin": "human", "status": "active", "stratum": "keben-body|faint", "history": []}
```

`image_sha256` 必填：金标钉在**一张具体的图**上。殿本换过两次图源（IA → siku-qiefen-v2 →
文淵閣按版框重切），像素坐标换图就作废，不要按相似变换去「迁」几何金标（残差几个像素，
比要量的精度还大）；换图后重标。页型这类语义标签可以按页对照表迁。

## LayoutDoc（`expected`）

坐标：**原图像素、左上角原点**，x 向右、y 向下。竖线从**右到左**排。

| 字段 | 说明 |
|---|---|
| `width`、`height` | 图尺寸 |
| `vlines[]` | 竖线（界行＋左右版框）：`pts` 折线点 `[[x,y],…]`（y 递增）；`state`：`intact`／`faint`（淡、可见）／`broken`（有断口）／`inferred`（图上看不见，人按栅格补）；`gaps` 断口的 y 区间 `[[y0,y1],…]`（`broken`／`inferred` 必写） |
| `top`、`bottom` | 上、下**内**版框折线 `{pts}`；无则 null |
| `n_cols` | 正文列数（页内竖线数 −1）；有人核过才写 |
| `rows_per_col` | 每列字格数，右起；夹注列另记在 `tags` 里；没标写 null |
| `page_type`、`policy` | 页型与网格策略（`standard`／`custom`／`skip`），口径见 `page-type/README` |
| `frame` | 框型与外框（2026-11-23 起，可缺；缺＝没标过，不进框型指标）：`{top,bottom,left,right: {kind, outer, inner_w, outer_w}}`。`kind`：`double`（内外双线，`outer` 写外框折线）／`single`（只有一条线，如脈經上下；这条线记在 `top`/`bottom`）／`none`（没有，如装订侧）。`inner_w`、`outer_w` 线粗，像素（线两侧边缘间距，量不出写 null）。左右内框线是 `vlines[-1]`（左）、`vlines[0]`（右） |
| `tags[]` | 分层标签：`faint` `broken` `seal`（印章遮线）`wide`（宽页）`inverted`（反色带）`ink`（彩图）`bent`（折线弯页）`headraise`（抬头框）`gutter`（书口）等 |

`python -c "from open_guji_cv.eval.layout_gold import validate_doc"` 可体检一条（越界、乱序、
`broken` 没写 `gaps`、`n_cols` 与线数不符）。

## 框型与外框（2026-11-23）

各书框型不同：殿本、全唐文、史記上下都是内外双线、左右只在纸边一侧有外框；脈經上下**只有一条线**
（标在 `top`/`bottom`）、左右内外双线。金标写下每一边是哪种，评测量「框型认对没有」和「外框线位置偏差」
（`frame.kind_acc`、`frame.outer_px`）。
**规律（用户 2026-11-23 定）**：殿本（總目）、全唐文、史記上下一律内外双线（写死）；脈經上下一律单线。
左右看版心：远离版心的一侧（纸边侧）一册都是内外双线，靠版心一侧没有外框；脈經左右两侧都可能有（看页）。
抬头列的上内框、上外框标成阶梯折线（抬头处两个 x 相同、y 不同的点），页标签 `headraise`。外框整页残缺记 `none` 并打标签 `outer_lost`。
外框位置、粗细先由算法在内框线附近实测预填（`label_origin` 仍记 human 的是内框，外框历史里写明「frame prefilled」），
有把握的页直接并入，拿不准的页（外框不明、墨浅、超出图边、非正文页）做成复核包给人重标。

## 谱系与口径（2026-12-10 补）

bench 前先看这份金标「从哪来、核到什么粒度」，否则 A/B 判不了、口径差会被当成算法错（教训：汉书 226/230 列切线金标来自 vline_track 关臂冻结包，只核字数，判不了开关优劣）。
每个批次（标注包／PR）在下表登记，缺的写「未知」，不编造：

| 字段 | 含义 |
|---|---|
| `derived_from` | 人标／某算法某版本某臂的冻结产物修订 |
| `level` | `human`／`ai` |
| `grain` | `count`（只核字数）／`cell`（逐格人核）／`line`（只核线位置） |
| `caliber` | 口径：粗边框标内边（朝文字一侧），粗框内侧有细线标细线；朱楓林集四周单边框按单线；竖线偏差 ≤5px 算准确；殿本 bottom-border 只量 >30px |

已知批次（按现有 README／记忆整理，细节以各 PR 为准）：汉书、朱楓林集版面（#202、#255）人标 line 级；殿本 03:98 抬头列（#284）、史記册末印框（#286）人标；汉书切线 226/230 列为 count 级、来自关臂旧冻结包。

## 抬头护栏样本登记（CV1，2026-12-10）

| 样本 | 期望（cv dev 现测 + ZM 人裁） | 图 sha256（vol38 源件 page 66，页表 r004） | 状态 |
|---|---|---|---|
| 殿本 vol38:66 | 上内框 y≈77（斜率≈-0.002）、`head_raise` 为空；第 5 列「說」在框内，不需抬头；38:66:6/7/8 人裁已改 raised:no | `241ca1d40297f471363b057d84b1ddb7d1ebe10ef86c44f5f55c8a9ae47dd3b2` | **只登记、未建金标条目**：几何金标需人核整页线再入 `items.jsonl`；暂以 border_detect 现测为准 |
| 殿本 vol38:66:4（第 4 列） | 下游问题，非版面：根因是旧整列钉缺 geom 被原样套用，重切后列条带上移约 305px（CV2 12-10 结论，ai-team domain/CV/A22/殿本38-66-4并格-1210/结论.md）；ZM 带 geom 重钉即解，cv #2696 起缺 geom 拒切 | 同上 | 已结，无需版面侧样本 |
| 殿本 vol03:98 第 7 列 | `raised` 1（dataset layout 金标 vol03:98，12-01） | 见 items.jsonl | 已入金标，dev 现测过 |

## 标注工具怎么开

把 `tools/serve.py`、`tools/start.bat` 和 `tools/annotate.html` 放进标注包文件夹（和 pack.json 同级），双击 `start.bat`（Windows，等同 `python serve.py`）：
浏览器自动打开，把这个文件夹当工作目录，页图、草稿自动载入，导出自动存回（`items_<包id>.jsonl`），不用选文件夹。
没有 Python 时仍可直接用 Chrome 打开 annotate.html、点「选包文件夹」（会记住上次的文件夹，下次一键继续）。

## 怎么标

1. 用现役算法跑出草稿（`layout_gold.doc_from_borders`），连叠图一起给标注人；
2. 人改线（拖点、补点、标 `state`／`gaps`）、改页型、数列数和每列格数；
3. 入库前跑 `validate_doc`；`label_origin=human`，草稿未改的页不得入库。

## 分层与抽样（每套书各类型抽几页，持续增补）

| 层（stratum） | 书 | 抽法 |
|---|---|---|
| `keben-body` | 殿本、全唐文 | 清楚页、淡线页、折线弯页、抬头页、印章遮线页、宽页各若干 |
| `keben-nonbody` | 殿本 | 职名、目录、封面、书签、牌记、上谕 |
| `shiji` | 史記（写本） | 正文、职名、年表、卷末大印 |
| `beixing-grid` | 北行（网格模式） | 线残破页、整页对开 |
| `free` | 幼学（自由版式） | 块与列 |
| `modern` | 现代排印书 | 正文、卷题、脚注 |
| `ink` | 彩图墨层书 | 压朱印前后 |

**dev**（迭代用）与 **test**（冻结）按页随机分，比例约 1:2；`test` 页不得用来调参，
新增页只增不换。`stratum` 字段形如 `<层>|<难例标签>`，split 记在 `input.split`。

## 评测

```bash
python -m open_guji_cv.eval.layout_bench --products <产物根> --book vol05 \
    --gold layout/items.jsonl --page-type-gold page-type/items.jsonl --out report.json
```

指标口径见 `layout_metrics.py` 模块头：线检出 P/R@{0.02,0.05,0.10}个列距、线偏差 p95（像素与列距比）、
破损线单独汇总（断口内偏差另记）、版框偏差、列数／行数准确率、页型策略准确率与**漏切率**。

## 标注工具：触屏拖点（11-30）
命中区放大（触屏 26px、鼠标 18px 半径，点更大）；按下任意线的端点即选中并拖动，不必先选线；触屏在空白处拖动不再平移画面，要平移先点工具栏「平移」。以后由本文件生成的标注页（artifact）都带这些行为。
## 来源、标注人与批次（11-30 补，CV1）

全部 166 条 `label_origin: human`，标注人 Sheldon；每条挂 `anchor.book`＋`page`＋`input.image_sha256`（原图文件 sha256，换图源后据此判金标是否失效）。标注页包原件在项目文件 `A21/版面基准/标注包_*`（草稿 drafts.json＋页图），bench 只读本分片冻结的这份，不读标注页。

| 批次 | 日期 | 页数 | 书 | 标注包 |
|---|---|---|---|---|
| 殿本 r1／r1b／抬头 r1／总目 30 册／淡线重标 | 2026-11-23 | 47 | 殿本 vol01–10、vol30 | 殿本_r1、殿本_r1b、抬头_r1、总目30册_r1、淡线重标_r1（其中 5 页草稿经逐页复核无改动） |
| 脈經 r1 | 2026-11-23 | 11 | mj01–06 | 脈經_r1 |
| 全唐文 r1 | 2026-11-23 | 10 | qtw005／060／120／190 | 全唐文_r1 |
| 史記 r1 | 2026-11-23 | 11 | sj 11 页 | 史記_r1 |
| 史記 r2（vline_track／outer_bar 开关差异页，两批） | 2026-11-29 | 45 | sj05–40 | 史記 50 页标注页（框型按固定规则收口，粗边框标内边） |
| 外框复核 r1／r2 | 2026-11-23～29 | 29 | 殿本、全唐文、史記、脈經 | 外框复核_r1／r2，结果并入上列各页的 `frame` 字段，不另立条目 |
| 朱楓林集 r1 | 2026-11-30 | 20 | mbj1–5（`book` 记 `mbj<册>`，stratum `mbj-body\|single_frame`） | 朱楓林集版面标注页（artifact；四周單边框，`frame` 上下和纸边侧记 `single`、靠版心侧 `none`，线标粗条靠文字一侧的内边）。底稿按单线重调，用户逐页核定，多数页未再动；5:60 未点标完，未收（12-01 补收） |
| 汉书（文渊阁）r1 | 2026-11-30 | 19 | hs01／02／06／26（`book` 记 `hs<册>`，stratum `wyg-body\|double_frame`） | 汉书版面标注页（artifact，用户亲标 19 页；粗外框靠内口径，上下恒内外双线。A21 收件时把上下内框吸附到线中心、外框吸附到粗条靠文字一侧的边，偏差>6px（内）／>8px（外）的保留用户原标；06:3、06:119 是表格页，`n_cols` 不写；26:21 外框越出图边已钳到图边） |

合计：殿本 47、脈經 11、全唐文 10、史記 56 页。坐标左上原点原图像素。**汉书、朱楓林集尚无条目**，标注页已出（11-30），收回后另批并入。

> 2026-12-20（MJ）：脈經 11 页的 `input.image_sha256` 改指现行原图（R2 页表 01 r004、02 r003、03–06 r002，与 testsets/maijing 页表同图）。原值是 11-23 标注时更早一版图；宽高未变，抽看 mj02:1、mj04:30、mj06:50 金标线与现图界行重合，坐标不改。

## 补收两页（12-01，CV1）
汉书 hs26:60（粗外框靠内口径，A21 吸附）、朱楓林集 mbj5:60 用户 12-01 标完，补进本分片；其余 19＋20 页 11-30 已合，12-01 回读标注页存档逐页核对线位未变、无丢页（版面页一页一文档，无 s_ 文档）。标注人 Sheldon，2026-12-01。

## 殿本 03:98 抬头列（12-01，CV1）
殿本 vol03:98 第 7 列抬头（世祖章皇…）折线金标，`keben-body|headraise`，页表 rev5，原图 sha256 `9b9cd0c1…7151`。0.7.116 估值预填，Sheldon 12-01 在标注页核定。用途：回归护栏，dev 版 vline_track 曾把该页 head_raise 判没（0.7.116 有），殿本升钉前必须过。

**12-04 对账（CV1）**：ZM 的人裁事件 `vol03:98:7 raised=yes n_raised=1`（已推中心库）与本条金标一致（同页同列，抬头一格）。不另开分片、不重复入库；护栏就是本条。dev（cv v0.10.27+）现测：`border_detect` 03 册 p98 `head_raise=[{col:7, inner_y≈51, outer_y≈13}]`，金标折线内框 y≈52–58，过。
