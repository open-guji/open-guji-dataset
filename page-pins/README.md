# page-pins —— 页钉位：这一页的首末列对不对得上整理本半叶

## 测什么
**「我们的页 ↔ 整理本半叶」钉得对不对**，只看折口处：页首（最右列）、页末（最左列）的字与整理本该半叶首行、末行是否逐字一致，多字少字都算错。中间的漏行、字错不在这里（那是 1f 的事）。对应第一步 1d，用来给 `guji start page-edges` 这个脚本做**召回／查准回归**（bench `gm1-pins-tool`，定稿见 ai-team `domain/GM/GM1/第一步bench定稿-1206.md`）。书的出口（`gm1-pins-book`）不用这份金标。

## 条目
`items.jsonl` 每行一条，键＝页图 sha256＋半叶头（不用页号，换图源后据 sha 判失效）。同一页在不同整理本状态下判断不同，所以 id 带 `ref_state`：

| ref_state | 含义 | 整理本 |
|---|---|---|
| `pre-fix-1204` | 12-04 sheldon 人标时的状态（全唐文 060／057 各 30 页；汉书 01 30 页，`ref_file` 空） | `qtw_kanripo_grid.txt`（回测用它可复现 8 个问题页中的 7 个） |
| `post-fix-1206` | 12-06 折口勘误＋重断之后，AI 按 1 倍书影看首末列（参照文字有改动的页＋新种子页） | `qtw_kanripo_grid6.txt` |
| `current-1206n` | 12-06 夜 page-edges 重扫候选抽样看图 | 各册 yaml 的现行参照 |

`expected.verdict`：`ok`／`bad`；`expected.defect`（bad 才有）：
- `fold_chars`：折口并字（半叶头尾多／少 1–几字，含整页列错位的人标页）；
- `ref_head_extra_lines`：整理本半叶头多了页上没有的整行（在上一页尾，或题目／韵目行），页首列＝识别首列；
- `pack_missing_first_col`：产物包漏了页首最右一列，整理本没错（缺陷在切分／识别，不在整理本）。

`label_origin`：`human`（sheldon 网站人标，12-04）或 `ai`（Claude 看书影，12-06）。**ai 级不是人标**；要纯人标只取 `human`。

## 口径与偏置（用之前先读）
- 060 p89：人标判对但备注「结尾多出」，按错计（GM1 口径：含多字少字备注一律按错）。
- 数量很小：`pre-fix-1204` 8 个 bad／52 个 ok；`current-1206n` 12 个 bad／4 个 ok；`post-fix-1206` 全 ok。**只当回归护栏，不当达标线**，区间很宽。
- `current-1206n` 的 12 个 bad 是**从脚本自己标出的候选里**挑出来看图的，所以拿它算召回必然偏高，只用来防「改脚本后原来能标的页标不出了」。`pre-fix-1204` 是随机抽样，召回、查准以它为准。
- 目录页（head 以 `QTW_TOC` 开头）不入。汉书小注页、史記没有金标；page-edges 对小注页本来就不比。
- 来源与标注人在每条 `history` 和 `input.source`；原始输入在 `sources/`。

## 怎么跑
```bash
python scripts/build_page_pins_gm1_1206.py            # 由 sources/ 重生成 items.jsonl，重跑不变
python <ai-team>/domain/GM/GM1/tools/scan_page_edges.py --prod … --data … --books … --out scan.tsv   # 或 guji start page-edges 的结果
python scripts/score_page_edges_pins.py scan.tsv --state pre-fix-1204
```
12-06 基线：`pre-fix-1204` 召回 7/8、查准 7/8（Wilson 95% [0.53, 0.98]），漏 060 p37（末尾只多一个字，落在「差 1」档），误报 057 p105；`post-fix-1206` 的 70 个 ok 页用修复后整理本重扫，标出 0 页。

## 增补
新一类假报先把真实旧页（带 sha、半叶头、整理本状态）补进 `sources/` 再改脚本。人标以后追加 `human-<日期>.json` 并在 build 脚本里加一行。
