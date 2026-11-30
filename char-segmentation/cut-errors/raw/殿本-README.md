# 殿本已有人标切分错集中表（给 CV2 作切分检测「查全正例」，ZM-切分，只整理已有的，未重新标）

文件：`seg-positives.tsv`（列：书、册、页、列、格号、u、错误类型、来源、当前状态、备注；册按 01–99 两位）。

## 来源与口径（都读自中心库 feedback/verdicts/char-segmentation，本机 db pull 的当日副本）
| 来源 | 取哪些 | 错误类型写法 |
|---|---|---|
| manual-cells | 全部（人为该列设了手切格＝自动切分该列错）| 整列重切 |
| instances | quality≠clean（truncated／contaminated／damaged）| 截断／污染／损毁 |
| touching-cuts | verdict=moved／overlap（ok、seam_ok、idk、cand 不算错）| 切线位置错／相邻字重叠 |
| column-slots | 全部（人改了该列格数）| 列格数错 |
| 切分根因台账 | 殿本行里写了具体 册:页:列 的 | 见根因 |
| Book 11-30 点名 | 8 个旧列端切错 | 列端切错（现包核对结果见 `8列核对.md`）|

## 必读的限制
1. **「当前状态」=stale 的行，页号／列号是 GUJI-748 换图源（10-27）之前的旧页号，对现图不再对应，只能当「某册有这类问题」的线索，不能直接当格位真值。** 能直接用的只有 active／uncertain（共 117 行、88 个不同的 册:页:列）和 Book 点名的 8 列。stale 行约 900 条，保留是为了给 CV2 看类型分布。
2. **没有 u**：这些裁决存的是 册/页/列/格号（slot），没存 u；要 u 须对现 main 包按页绑定。
3. **没含网站读者「切分错误」票**和 seg check 判干净却被人标错的格：前者在 web_inbox（要 collect，量大且早期票格号同样是旧页号，见 `/mnt/project-files/zm/票账全册排查.md`），后者要对现包跑一遍 seg check 才有；这两类请 CV2 与 GM 线另取，或告诉我再补。
4. 没有「needs_fix 列」这一来源：本机中心库副本里没找到同名存储。
5. 殿本无单独的切分金标页集合（人裁里只有上述各类），layout-gold 等金标在 cv 仓/dataset，不归本线整理。
