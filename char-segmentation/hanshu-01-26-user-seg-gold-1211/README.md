# 汉书（文渊阁）册01、册26 人工切分钉子金标（2026-12-11）

归属：汉书01线（HS1）整理，交 CV2 作切分 gold。格式与 `../hanshu-02-user-seg-gold-1211/` 一致：键用页:列（物理坐标，右上原点：x 是离页面右缘的距离），不依赖旧格号。

## 内容（items.jsonl，41 条 `column_pin`）
- 册01 33 列、册26 8 列：中心库 `verdicts/char-segmentation/manual-cells` 里这两册的全部有效人钉（`status=active`，`label_origin=human`），`expected.cells` 是人定的格框（x0/x1/y0/y1）。
- 来源：Sheldon 点选切分错的格，WYG 线按其点选量取边界写成钉子（11-29 至 12-10 各批，含 12-05 的 01:61:3、01:61:6）。

## 不在本目录（别重复）
- 汉书 01/02/26 的 cut-bench 金标（01 册 15 页 57 列 level=ai、26 册线位核对、02 册）在 `../cut-bench/`，由 CV2 维护。
- 册02 的人钉与 12-10 复核页结果：`../hanshu-02-user-seg-gold-1211/`。
- 12-10 对 28/29/31/33 册 bleed 的 24 格抽验是 agent 看图判断（约 2/3 邻字/栏线墨误挂，1/3 真错），不是人标，明细在汉书书仓 `经验/实验记录/2026-12-10-六族与bleed抽样核对.md`，仅供参考不进金标。
- 汉书无 col_check 点选页（col_check 是后汉书线 12-09 的）；汉书 12-08 网站上用户标的格级切分错没有单独的切分事件，已落成待审与 `pending add --recheck`，不在此。
- 人裁字级结果（形近字、核对页、库检）在汉书书仓 `feedback/events`，不属切分金标。
