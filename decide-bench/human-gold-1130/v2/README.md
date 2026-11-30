# decide-bench/human-gold-1130 v2（2.0.0）：全唐文 Sheldon 11-30 抽查 3 格

2026-11-30，全唐文 031–060 有 7 格 AI 放行疑似放错。其中 3 格看图拿不准，CV4 交给 Sheldon 看图给字。按 Sheldon 11-29「人审金标当天进 dataset」的规矩存档。v1 是另外几批（殿本终审试点、嗚 pilot），和本版不重叠，评测两版都读。

| 格（切分时格号） | u | 机器字 | Sheldon 给字 | 说明 |
|---|---|---|---|---|
| 031:43:8:2 | 8461 | 純 | 純 | 认机器字 |
| 046:139:3:11 | 27268 | 氏 | **氐** | 机器字错；已作人裁事件落中心库（rev 1934518），走 collect |
| 046:87:1:7 | 16877 | 一 | 一 | 认机器字 |

- 谁标：Sheldon；何时：2026-11-30；格数 3，全部 `status=active`，`label_origin=human`。
- 原始件：`source/CV4-抽查3格-Sheldon给字.tsv`（CV4 交付原文）。
- 构建：`scripts/build_qtw_sheldon_spot_1130.py`（命令见 `metadata.json`）。

## 锚（不挂旧格号）
- 身份：`anchor.u`（全唐文 u 账，中心库 `feedback/uid/<册>.jsonl`）；`id` 写作 `qtw:<册>:u<u>`。
- 核图：`content_sha` 是页图 sha256，取自册包 `_raw_index.json`；`bbox` 是 cell_shrink 的 `bbox_page`，坐标系 `raw_page_px@top-right`。这个框与 u 账框一致（x 从页右边量）。
- `cell_at_cut`／`cut_pack` 只记取框时用的是哪个 main 包的哪一格，备查用，不当身份。
