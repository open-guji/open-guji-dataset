# decide-bench/shiji-multi v1：史記 02／03／18 定字多册测试集（CV4，2026-11-30）

**来源**：全部抽自 `decide-bench/human-rulings/988g3f0wsu`（v0.1.0，Sheldon 人裁＋SJ 批量落定），不新增标注；`label_origin=human`，`SJ批量落定(AI看图)` 层是 AI 看图后落定的人裁事件，当参考而非独立真值。
**为什么**：small 只有史記 03、large 只有 01／02，缺 18 册；护栏回归例（`gate-cases/shiji-incidents.jsonl`）只有 41 格；GM4 11-29 补落的 436 条 u-only 人裁（无框、靠 u 绑，批 `GM4-human-1129-sj-a`，02＝127、03＝306、18＝1，另 24、27 各 1 不在本集）没有专门回归例。
**内容**（2,453 格）：必收＝非整册快审层全部＋GM4 u-only 434 格＋事故回归例命中 15 格；整册快审每册再随机抽 300（seed 1130）。分层计数见 metadata.json。必收部分可当总体；抽样部分**不能估全册错率**。
**锚**：`anchor.u`（册内永久号）＋`page`＋`page_image_sha256`＋`cord_box_xywh`（页图 canvas 框）；有 `bbox`（raw_page_px@top-right）的 1,619 格可走 decide-bench 的 IoU 找格，834 格 `tags` 含 `no_bbox`，只能按 u 找格（用 `human_by_cell.tsv`）。`key_at_freeze` 仅供参考。
**怎么用**
- 护栏：`python -m open_guji_cv.eval.decide_bench.guards_check --root <产物根>/<册> --human decide-bench/shiji-multi/v1/human_by_cell.tsv`（`cell\tchar`，u 经 SJ 身份账 `u2cell` 落到 11-29 现役 main 切分；换切分后要按新 u 表重生成，见 `scripts/build_shiji_decide_multi_1130.py`）。要求 human_changed＝0。
- `gm4_u_only_1129.tsv`：436 条的 u、字、事件 id；`tags` 含 `gm4_u_only_1129`，换钉后检查这些格是否按 u 绑上、终字＝人裁字。
- 已知局限：人裁并非全对（见 human-rulings README）；`human_by_cell.tsv` 的格号随切分变，不是真源，u 才是。
**重建**：`python scripts/build_shiji_decide_multi_1130.py <ai-team domain/史記/bench取数-2026-11-29/u2cell>`。

## 1.0.1（2026-12-22）
随 human-rulings 0.1.3：SJ批量落定层中 label_origin 改 ai 的格不能当独立真人真值，算分按 stratum 分开报；改字 3 格（02 u47673 傳→𫝊、03 u31244 湯→蕩、02 u46411 己→已），human_by_cell.tsv 同步 2 行。

## 1.0.2（2026-12-22）
随 human-rulings 0.1.4：己已巳 02 u46411／u21177 改己（来源 ai，按文意规则取字），human_by_cell.tsv 02:77:3:5a、02:184:6:13b 改己；1.0.1 的 02 u46411 已作废。
