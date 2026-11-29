# decide-bench / book-human / 98y6h42f41（朱楓林集人裁金标）

量的是 **4 定字**（`char_decide`，旧名 `seed_admit`）：人看图定下的字、非字、切分错。书是《朱楓林集》（明萬曆四十四年歙邑朱氏刻本，book-text 98y6h42f41），明别集项目（MBJ）第一册。现有第 1 册和第 2 册，第 3–5 册还没有。

本分片冻结的是 2026-11-26 到 11-27 已标的全部人裁，共 327 格。之后网站上的新票由后续版本追加。

## 来源

| stratum | 格 | 怎么标的 | 日期 | 中央库事件 |
|---|---|---|---|---|
| 首批人审·Artifact | 141 | char_card 标注页：高把握页 https://claude.ai/artifact/8fXBWLMra7HakzEtJ3rSqa ，低把握页 https://claude.ai/artifact/29j1eGj9CDLGjJX3FivyNb | 11-26 | H-cold-0102-1126b／c |
| 首批人审·Artifact（未入库） | 57 | 同上两页。这些格点了切分错、认不出、非字，或没写成事件的选字，只存在 Artifact 里 | 11-26 | 无 |
| 参校本新字快审·Artifact | 30 | 快审页 https://claude.ai/artifact/PsUW1tMTHgPSvMCGUxWaNo | 11-26 | 无 |
| 网站精校·001-r0 | 38 | 网站待审单 001-r0 | 11-27 | H-web-01-2026-11-27 |
| 网站精校·001-r1 | 61 | 网站待审单 001-r1 | 11-27 | H-web-01-2026-11-27-2338-001-r1 |

- 标注人：Sheldon，全部 `label_origin: human`。
- `raw/` 存三张 Artifact 标注页的原始回收（collection `review`）。Artifact 只是收集工具，存档以这里为准。

## 字段与口径

- `expected.status`：`char`（有 `char`）／`notchar`／`seg`（切分错）／`unclear`（认不出）／`other`（不是页上给的字，没写是什么）。
- 锚点不靠格号：
  - `anchor.u` 是字格永久编号，只有 1 册有；
  - `anchor.bbox` 是原图框，坐标系是 `raw_page_px@top-right`，原点在右上；
  - `anchor.page_sha256` 是原图页 sha256。
  - `key_at_label` 是标注时的格号，只供参考，2 册标注后改了册号 02→2。
- `status` 与 `anchor_check` 的口径：
  - `active`：字框可信。网站票的事件自带字框。Artifact 票拿标注后最近的产物包核对，该格的放行渠道是 human、字形前 5 名、参校字或放行字里，有标注时显示或裁定的字。
  - `stale`：标注时那一版切分已经没有，用后来的包对不上，字框待重键。
  - `uncertain`：认不出、只标了“不是这个字”的格，以及快审第 2 页整页确认的格（6 秒点完，用户说只看了第一页），评测跳过。
- 字框取自哪里：1 册 Artifact 票取 `rev-001-r0` 包（11-27 01:40 切，比标注晚几小时）的 cell_shrink；2 册取 cv0.9.12 main 包。

## 重建

```
python3 scripts/build_book_human_mbj.py decide-bench/book-human/98y6h42f41
```

需要中央库数据目录 `guji-data/main/98y6h42f41/feedback/events` 和书工作区的产物包（`_packs/rev-001-r0`、`rev-001-r1`、`products/2`）。`raw/` 在本仓。
