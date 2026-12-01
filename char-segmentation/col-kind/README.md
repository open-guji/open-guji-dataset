# col-kind：列类型金标（非正文列）

给 cut-gate 的 `nonbody_cut` 旗和 `column_geometry.col_kind`（cv 分支 cv2/q12-col-kind）用：版心列、被假竖线劈开的半列有没有认出来，认出来的有没有还被切出字框。

- 来源：CV2 Q12 线程 2026-12-01 扫汉书 01、02、26，史記 42、03，殿本 01 的现行产物包（列宽异常或字框稀疏的列），看图归因；明细在 ai-team `domain/CV/A22/Q12-非正文列-2026-12-01/`。CV2 Q1 线程整理成分片。
- 0.1.0 是**看图稿**：正例 7 列由 CV2 看图定，还没经 Sheldon 确认（确认页走标注调度）；负例是同页其余列，按「没发现异常」记 `assumed`，没有逐列看。

## 一行一列（`items.jsonl`）

| 键 | 含义 |
|---|---|
| `id`、`book`、`book_id`、`vol`、`page`、`col` | 列号是产物包（`sources`）里第一步给的列号，只备查 |
| `page_image_sha256`、`page_image_size` | 页图（稳定键） |
| `col_x_top`、`col_y` | 这一列左右列线在列顶的 x、上下版框 y（`page_image_px@top-left`，稳定键：列线变了靠它对回来） |
| `width_ratio` | 列宽÷本页列宽中位 |
| `col_kind` | `banxin` 版心列（含版心并进正文列的）／`split` 一列被假竖线劈成的半列／`body` 正文列／`merged` 两列并成一列 |
| `role` | `pos` 非正文列正例／`neg` 正文列负例／`excluded` 不当正例也不当负例 |
| `n_cells_expected` | 这一列应出几个字框；非正文列为 0。版心并进正文列的（01:53:1、01:61:1）列里还有正文字，留 null |
| `n_cells_pack` | 产物包里实际切出了几个框（备查） |
| `label_origin` | `visual` CV2 看过图／`assumed` 没逐列看、按正常列记／`human` Sheldon 确认过 |
| `pinned` | 该列有整列人钉：只当列类型正例，不当「非正文列被切出字框」的正例 |
| `border_error` | 可缺。true＝这列的列线（边框）识别错了（如过宽），是「边框识别错」的正例，与列类型无关 |
| `in_testset` | 这页在不在 `testsets/<书>/pages.yaml` |

## 现有

48 列、6 页，都在汉书：正例 7（`split` 4：01:52:5、01:52:6、01:54:1、01:54:2；`banxin` 3：01:53:1、01:61:1、26:10:8），负例 40（同页其余列，加 01:179:8 这条 1.33 倍宽的正常小注列），排除 1（26:10:5 两列并一列）。

汉书 01 册这 5 页已进 `testsets/hanshu/pages.yaml`（1.1.0，gold 只有 col-kind）。

0.1.1（2026-12-01）：Sheldon 确认 6 个正例（`label_origin: human`）；01:179:8 不是版心但过宽，是边框识别错，负例照收并标 `border_error: true`；26:10:8 的确认记录不一致，仍是看图稿。

样本很少（版心被当正文切在汉书 571 页里 3 页，史記、殿本 0），只够当回归例，不够定门槛。
