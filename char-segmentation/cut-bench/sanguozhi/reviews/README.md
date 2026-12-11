# 三國志（文淵閣寫本）切分整列人核 12-11

用户（Sheldon）12-11 PST 在 col_check 页（一列一图、叠本版切分格框）逐列核对 03–07 册 293 列：292 列整列对，1 列错（04:45:7 格 2、3「二／祖」之间界线偏）。
随机层（旗列之外的随机整页，233 列）全对，Wilson 下界 0.984；难页层 60 列错 1。被机检旗出的列（03–07 共约 470 列）另由书线 AI 逐列看过，无新的真错，不在本文件内。

- 文件：`colcheck-1211.jsonl`，首行 `_meta`，其后一列一行：`id`＝册:页:列，`verdict`（ok／bad）、`bad_cells`、`cells[].quad`（格四边形）、`page_image_sha256`（原图）、`stratum`（random／hard）。
- 用途：可并入 cut-bench 作 level=human 的金标（ok 列全格对；bad 列只有 `bad_cells` 标错，其余格未逐格核）。键用原图物理坐标，不随格号变。
- 交接：书线 WYG-三国志线 → CV2。并入 cut-bench（新增 `sanguozhi` 书、页单、版本号、metadata changelog）由 CV2 决定与执行。
