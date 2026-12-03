# cut-gate-cells：出口闸格级检测的评测集（人判过对错的字框＋当时的切分结果）

归属：CV2（Sheldon 2026-12-02：「检测的 gate 的准确率、召回率做 benchmark 和标注集，用最近标注的数据来定」）。
bench：cv `guji bench run cut-gate-cell --book <书>`（`open_guji_cv/eval/benches/cut_gate_cell.py`）。

## 量什么
`cut_gate` 的两条格级检测在**人判过对错的字框**上报不报：
- 字框外来墨规则 `foreign_ink`（旗 `cell_foreign_ink`／`cell_frame_ink`／`cell_frame_line`，拦截档 `hold`）；
- 字框质量模型 `cell_quality`（cellq 四个头：带入邻字、字被切掉、并字、劈字）。

出三个数：坏格检出率（召回）、好格误报率、被报的格里坏格占比（查准）。列级闸看 `cut-gate`（真值＝cut-bench 列全对）。

## 为什么把切分结果一起冻住
标签标的是「这个框切错了／没错」。切分一改框就变，旧标签对不上（`cut-errors` 的教训：只有格号的正例在重切过的册上量不了）。
所以每一页连同标注时的切分结果一起存：各列各格的框、格距、折线、人钉标记。bench 拿原图＋这份冻结结果直接调 `cut_gate` 的检测函数，
不重跑切分。切分怎么改，这份数只反映检测本身。

## 标签从哪来（`tier`）
| tier | 来源 | 真值是谁定的 | 0.1.0 数量 |
|---|---|---|---|
| `human` | `cut-foreign` 评测份（tune／blind）里口径明确（`major` 非空）、没标 stale 的格 | Sheldon 在人审页上逐格点（只算大错） | 史記 42：27 格（坏 5）；全唐文 053：30（坏 5）；脉经册 2：9（坏 4） |
| `pin` | 人钉列：去掉人定切分后自动重切，逐格与人钉的框比墨量 | 人钉的框（SJ、QTW 看图定，Sheldon 认可的钉子） | 史記 36 册 5357 格（坏 295）；全唐文 22 册 1263 格（坏 65）；0.2.0 全唐文另加 23 格（坏 23，见下） |

`pin` 的判法（脚本在 ai-team `domain/CV/A22/字框怀疑分-2026-11-30/scripts/`，pinmine）：先去污点碎墨；坏＝一格吞了两个金标格各六成墨（并）、
自己那格的墨被两个框各分走四分之一（劈）、格里三成以上的墨属于别的金标格（带入），或自己那格四成以上的墨没进来（截）；
干净＝带入 <2%、截掉 <6%、框外墨 <5%；中间的不收。类型在 `kinds`。

**QTW 四类漏检例（0.2.0，`source: qtw-four-1202`）**：QTW 12-02 交的四类例（ai-team `domain/CV/QTW/切分四类漏检例-1202/四类例.tsv`，90 列）
里，去钉重切有产物的列逐格对人钉框，对得上类型的格记进 `kinds`、原类名记 `cls`（`build/label_four.py` → `build/qtw_four_cells.jsonl`）：
| `kinds` 里的类 | 判法 | 格数 |
|---|---|---|
| `blank`（空白格记成字） | 这格落在人钉格里的面积不到四分之一：人钉那里没有字（印章残墨、污点、框线被切成了字） | 27：新增标签 23（评测份 9）＋原有坏格补类 4 |
| `fake_pair`（整字劈成左右小注） | 自动切成半格（a／b），人钉那里是一个整格 | 8，都是原有坏格补类（训练份） |
| `pair_merged`（并排小注挤成整格） | 自动切成整格，盖住人钉的两个半格各三成以上 | 14，都是原有坏格补类（训练份） |

「格带框线」在现行自动切法上复现不出（要拿钉之前的旧包量），「格界重叠」只出在人钉格上（按几何查，cv `cut_gate.overlap_ratio`），都没有格进来。
bench 的 `by_kind` 按这些类分报检出。

**不是整册随机样本**：`human` 是难例挖掘（按规则旗和模型分数分层抽的）；`pin` 是「人觉得有问题、动手钉过」的列里的全部格。
所以查准只在同一份样本上前后比才有意义，不能当整册的查准；整册报警量看 `cut-vol`。

**脉经出口闸核对（0.3.0，`tier: audit`，`source: gate-audit-1203`）**：cv v0.10.27 重切脉经册 1，字框质量模型 cellq_v2 在「金标说对」的列上报了高分的格，
CV2 在原图 1 倍连上下邻格逐格看（只算大错，微小带入不收）：坏 14 格（并格 6、带入邻字 5、被切 3，`note` 写了是哪两个字）、好 16 格
（扁字和笔画少的字「心、上、之、旦、地」、小注半格、高字，都是模型的误报）。这些格是被模型自己挑出来的——坏格必然被它报、好格全是它的误报——
所以记 `split: train`，**不进主指标**，留作以后训练的难例和回归样本（`build/mj_audit_cells.jsonl`）。真值是 CV2 看图定的，不是人逐格点的。

## 分份（`split`）
- `eval`：进 bench 主指标。`human` 全部；`pin` 里训练字框质量模型时特意留出的册——史記 06、21、28、29、32、34，全唐文 055、056。
  **这 8 册以后训练 cellq 也不要用。**
- `train`：`pin` 的其余册。cellq 训练见过这些册的格，模型在上面的数偏乐观，bench 只在 `by_split` 里另报；规则旗没有训练，两份都可看。

## 文件
- `<短名>/bench.json`：`{"book", "vols": {册: {"pages": […], "src": 切分结果的来源}}}`。
- `<短名>/pages/<册>.jsonl`：一行一页。`page_sha256`＝原图页 png 的 sha256（bench 核对，不同就记缺页）；`columns[].cells[]`：
  `slot`、`sub`、`bbox_page`（同 cell_shrink：raw_page_px@top-right，x 从右边量）、`manual`（人钉格）；有标签的列里带折线的格另有
  `bbox_col`、`x0`、`seam_top`／`seam_bottom`（同 row_segment 落盘写法，游程 `{"n", "runs"}`）。
- `<短名>/labels.jsonl`：一行一格。`key`、`vol`、`page`、`col`、`slot`、`sub`、`box`（左上原点 [x0,y0,x1,y1]）、`label`（bad／ok）、
  `tier`、`split`、`source`；`pin` 另有 `kinds`、`foreign_frac`、`trunc_frac`；`human` 另有 `stratum`、`ref`（cut-foreign 的 key）。
- `build/mk_sources.py`、`build/freeze.py`：重建脚本（来源产物在 CV2 本机，路径写在 `mk_sources.py` 头上）。
- `counts.json`：各书数量。

## 待并入（下一版）
- 字框检测第四轮人审 273 格（按实际字块判，含 cut-foreign 标 stale 的 67 格重看；朱楓林集册 1、脉经册 1 也在里面）——待 Sheldon 点完；
- 用户在字审页点的「切分有问题」：脉经册 2 的 19 格（CV2 看图核：真错 11）、汉书 02；
- `cut-frame-train`（列端难例 200 格，对 187／错 13）、上下边框审阅页（cut-tb-frame）；
- 汉书、殿本、朱楓林集目前没有格（汉书由 Q1 金标线程排标注）。
