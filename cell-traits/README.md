# cell-traits：3d 其他特征（`cell_traits`）人裁金标

第三步 3d 小步给每格出 `cut／border／residue／stain／merged／blank` 原始分（0–1，0.5≈原门槛，模型 `cell-traits/0`，cv 缺省关）。本目录存人看图判「本格有没有该特征」的金标；bench 读这里冻结的版本。

## 来源（v1，2026-11-29）
- 标注页：CV3 出的 3d 标注页（Artifact，只是收集工具），Sheldon 逐格点「是／否／看不清」，2026-11-29 收回。卡与原始点选在 ai-team `domain/CV/CV3/3d标注页-2026-11-29/`。
- 取样：史記 04、05，殿本 04、05 四册（v0.1 产物，cell_traits 现跑），每个键按分数分层：hi ≥0.5、mid 0.15–0.5、lo <0.15、zero =0，`stratum_weight`＝层内总数／抽中数，可估总体。
- 每行：`key book vol cell label(true/false/null) status label_origin by at labeled_at stratum stratum_weight score_at_label ev_at_label model_at_label anchor version`。`anchor` 是不随切分变的键（原图页 sha256＋原图像素框，x 从页右边量）；`cell` 只是当时的格号。殿本册号按 #163 写 `04`／`05`。

| 键 | 格数 | 是／否／看不清 | hi 层是 | 说明 |
|---|---|---|---|---|
| border 带边框 | 60 | 5／55／0 | 3/24 | |
| residue 混进邻字残笔 | 60 | 1／56／3 | 0/21 | 见下 |
| stain 背景污点 | 60 | 13／47／0 | 13/24 | mid 以下 0/36 |
| cut 切坏 | 54 | 1／53／0 | 1/4 | mid 30 格全否 |
| merged 一格两字 | — | — | — | 页上没存下裁决，待补收 |
| blank 空格 | — | — | — | 四册 ≥0.15 仅 6 格，未出页 |

## residue 与污点分开记（Sheldon 2026-11-29：「混进邻字残笔：很多是混入了背景污点」）
- `label` 只表示「有没有邻字残笔」，污点一律不算 residue（Sheldon 已按此点成否）；污点另由 `stain` 键的金标管，两键指标分开报。
- residue 分 ≥0.15 的 40 格另有 `seen_as`（CV3 看图复核，**非人裁**，只解释误报来源）：stain 污点 14、own_stroke 本字笔画（横画收笔、粗笔贴格边）14、none_seen 看不出 10、neighbor_cut 邻字被切进来 2。按子判据：`blob` 触发 28 格里污点 13；`edge_blob` 触发 12 格里污点 1。
- 结论：residue 判据现在的 hi 层查准 0/21，不能用；blob 子判据把孤立小墨点（污点）当残笔，要改判据（cv 另开 PR），改后用本份重量。

## v1.1（2026-11-29 晚）
- 每行加 `crop.path`（`img/<书>_<格>.png`）：按 `anchor.bbox` 从原图裁的字块图（`crop_patch`，同 3d `char_patch` 口径），bench `read-3d-traits` 读这份冻结图，不再要原图。标签一个没改。
