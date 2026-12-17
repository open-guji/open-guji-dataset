# 新唐書 册12 整页型嫌疑·人核（2026-12-16）

归属：CV2 收；标注人 Sheldon（`seg_cause` 页，每页一条）；出题与整理：切分检测线（Agent）。书 `988g2xjmdl`，册 12。
- seg check 把 36 页标成「整页型嫌疑」（Lh 等整页旗），用户逐页看图判：**32 页切对了（`cut_ok`，不是切分问题，整页型旗是误报）、4 页特殊页型（`special_page_type`：第 16、17、146、147 页，表格类，要在册 yaml 声明页型）**。0 页真切错。
- `items.jsonl`：`page_layout_verdict`，每页一条；`ai_pre` 是出页时 AI 预判（「看不出」），**不是金标**；金标是 `verdict`。
- 用途：整页型旗的查准（本批 0/36）、页型声明；也是「Lh 对表格页误报」的依据（manager b67fb670 已按声明页型压掉）。
- `raw/review_seg.jsonl`：artifact 里文档的精简副本。
