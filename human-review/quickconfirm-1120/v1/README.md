# human-review/quickconfirm-1120 v1（殿本 快速确认页人裁）

- **来源**：审阅页 Artifact `CR6dh89CjRT4X7cgQsc13r`（db 集合 decisions）。页内存的点选 2026-11-30 读回，原样快照在 `source/page-data.json`。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon（`label_origin: human`）。
- **日期**：2026-11-20/21（每条 `ts` 为页上点按时间）。
- **规模**：96 格，`expected.char` 分布 {'母': 1, '本': 3, '關': 1, '通': 1, '鐵': 1, '隸': 1, '歲': 1, '兩': 2, '寥': 1, '?': 16, '開': 2, '陽': 1, '大': 1, '干': 3, '遥': 1, '𡚶': 1, '園': 1, '内': 1, '戌': 1, '自': 1, '蓋': 1, '面': 3, '晉': 1, '間': 4, '愼': 1, '傳': 1, '夫': 1, '入': 2, '問': 3, '宫': 2, '千': 2, '封': 1, '閩': 2, '末': 2, '論': 1, '賓': 1, '聞': 2, '郷': 1, '于': 1, 'seg': 3, '逄': 1, '李': 1, '槪': 1, '句': 1, '祇': 1, '集': 1, '類': 1, '回': 1, '楊': 1, '未': 1, '閒': 1, '不': 1, '女': 1, '物': 1, '九': 1, '編': 1, '二': 1, '山': 1, '閨': 1, '採': 1}。

## 口径

`choice` 为点选的字；`L`／`R` 为页上两个候选；`reason` 是该格进页的原因。

## 锚

挂 `(book, vol, u)`：u 是册内永久字格号，切分怎么改都不变；`cell_label`（页:列:格）只供人读，不作键。u 对照取自 book-text main 11-26 的 char.json，快照在 `source/u-map.json`。

## 页图 sha 与 bbox

`anchor.page_png`／`page_sha256` 取自产物包 `_raw_index.json`（页图原件的 sha256）；`anchor.bbox_page` 是该格在整页图上的框 [x0,y0,x1,y1]（像素），取自 cell_shrink 的 char_index，`anchor.pack` 记取的是哪个包（label、digest）。bbox 随切分包变，读时以 (u, page_sha256) 为准、bbox 只作该包下的参考；所取包是 11-30 的 main 包，不一定是点选当时那版。0 格 `bbox_page` 为 null：该包里查不到这个格号（旧格号／该格已重切），待重新定位。

## 重建

`python scripts/build_zm_human_review.py human-review/quickconfirm-1120/v1`（只读 `source/`）。以后再裁，出 v2，不改 v1。

## 特殊取值

`expected.char` 为 `?` 是页上点「看不清」，`seg` 是点「切分有问题」：这两类不是字，bench 取字金标时要跳过。
