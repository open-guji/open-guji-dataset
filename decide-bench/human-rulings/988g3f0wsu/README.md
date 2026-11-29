# decide-bench/human-rulings/988g3f0wsu：史記真人人裁金标（v0.1.0）

量的是第四步定字（4c 放行 `seed_admit`／定字收尾 `char_decide`／gate）以及「人裁格最终字≠人裁字」（human_changed）这类守卫。覆盖书：史記（文淵閣本，988g3f0wsu）全部 42 册。

## 是什么
- **谁标的**：Sheldon 在网页／artifact 上的逐格人裁（整册快审、网站人审、补格、冷启），外加 SJ 11-27 起按「AI 看图＋文意多路一致」批量落定的人裁事件（stratum=`SJ批量落定(AI看图)`，`label_origin` 仍记 human，因事件 kind=confirm、经 GM4 规矩进库）。
- **日期**：事件时间 2026-10-28 至 2026-11-29，每条的 `input.events` 有时间和批号。
- **格数**：11,805 格（12,221 条事件，同格多事件合并，字完全一致）。`status=active` 11,783，`stale` 22（19 条事件本身无 u；3 条 u 已不在现行 book-text）。
- **分层**：整册快审人裁 8,181、补格／冷启人裁 2,309、SJ批量落定 806、其它人裁 321、网站人审 188。**不是随机样本**，易格偏多，不能估全册错率。

## 怎么锚（S12：不挂旧格号）
每条 `anchor`：
- `u`：字格永久编号（册内唯一、永不改），主键＝`book`＋`vol`＋`u`；
- `page`、`cord_box_xywh`（该格在页图 canvas 上的框 `[x,y,w,h]`，来自 book-text cord.json）、`page_image_sha256`（页图 sha256，换图源后可比对）；
- `bbox`、`space`：事件当时带的原图框（`raw_page_px@top-right`，`[x0,y0,x1,y1]`），3,703 条有，其余人裁来自早期无框事件，靠 `u` 绑回；
- `key_at_freeze`：冻结时的格号，**只供参考**，重切后会挂到邻格；`key_now`：book-text dev b6cc0a5cfc 当前格号。

`expected.char`＝人裁字；`input.book_text_char_now`＝冻结时 book-text 现字，`input.later_non_human_event`＝该人裁之后有无非人裁事件（AI 盖过的线索）。

## 来源与重建
- 事件源：中心库 `feedback/events`（批 `char-review-*~u`、`H-web-*`、`H-fill-*`、`H-cold-*`、`SJ-*`），清单见 ai-team `domain/史記/史記人裁真值表-2026-11-29.tsv`。
- 重建：同目录 `items.jsonl` 由 SJ 的构建脚本从上述 tsv＋事件＋book-text 的 `char.json`／`cord.json` 按 u 联表生成（逻辑在 PR 说明里）；改标注只改这一份，重新生成后 `history` 记 why。
- 评测请读本仓冻结的这份，不要读运行时的真值表。

## 已知局限
见 metadata.json `known_limitation`：人裁不一定全对（盖人裁／错位事故例另在 `decide-bench/gate-cases/shiji-incidents.jsonl`）；旧切分上的整册快审可能有极少数错位；book-text 现字与人裁字不同的 136 格不等于金标错。
