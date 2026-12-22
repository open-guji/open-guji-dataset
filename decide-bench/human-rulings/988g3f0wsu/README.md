# decide-bench/human-rulings/988g3f0wsu：史記真人人裁金标（v0.1.0）

量的是第四步定字（4c 放行 `seed_admit`／定字收尾 `char_decide`／gate）以及「人裁格最终字≠人裁字」（human_changed）这类守卫。覆盖书：史記（文淵閣本，988g3f0wsu）全部 42 册。

## 是什么
- **谁标的**：Sheldon 在网页／artifact 上的逐格人裁（整册快审、网站人审、补格、冷启），外加 SJ 11-27 起按「AI 看图＋文意多路一致」批量落定的人裁事件（stratum=`SJ批量落定(AI看图)`，`label_origin` 原记 human，0.1.3（2026-12-22）起其中 SJ-settle／SJ-circle 批 323 格改 ai，见下「0.1.3」；其余是给用户旧人裁补带 u 锚的重确认，仍 human）。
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

## 0.1.3（2026-12-22）来源标记核查
2026-12-22（CV3，按 SJ 核查 ai-team domain/SJ/hr-label-1222/ 与 CV4 复核）：①改来源 323 格：stratum=SJ批量落定(AI看图) 里 SJ-settle-1127*／SJ-circle-1127* 批 381 格中 321 格 label_origin human→ai（源事件 level=ai、无用户确认）；另 03 u25949、u47432 两格（SJ-fix-nobox-1127b，用户旧裁 u 指错格，字由 SJ 看图加文意定）也改 ai。②保持 human 的 59 格：同 u 后来有用户本人网站/标注页裁定且字相同，source_events 换成用户事件。③保持 human 但出处是转述：06 u10775 曰、26 u26933 己（SJ 按用户口头更正代写，submitted_by 写 Sheldon，无本人点选事件）。④改字 3 格：02 u47673 傳→𫝊（evt_H-web-02-2026-12-05-0151_000004，用户 12-05 网站两次点𫝊）；03 u31244 湯→蕩（evt_H-web-03-2026-12-05-0206_000001，用户 12-05 网站最新裁定，CV3 12-22 看原图亦为蕩，文意『遂滅蕩社』）；02 u46411 己→已（evt_SJ-restore-human-1126_000001 与原人裁 evt_char-review-sj-r1_001243 均为已，原写己为构建错误）。stratum 不变、行不删。**算分请按 stratum 分开报；SJ批量落定里 label_origin=ai 的格不能当独立真人真值。**

## 0.1.4（2026-12-22）己已巳 6 格
2026-12-22（CV3，SJ 核完）：己已巳 6 格按文意取字：02 u46411 己、02 u21177 己、01 u6904 己、11 u202 己、06 u19984 巳，共 5 格 label_origin→ai、加 label_note『按文意规则取字，不是用户裁定』（口径：12-01 CV0 转 Sheldon『所有书里己已巳都是混刻』，CV3 文意判字-2026-11-30/缓存导入/README.md 第 63 行），history 写全用户点选→12-01 按文意→12-22；36 u4237 已→己（原句『説己笑而應曰我已爲東帝』，用户 11-28 点选亦为己，来源仍 human）。0.1.3 里 02 u46411 己→已的改动作废，已恢复己。02 u46418（184:6:20b）不在本集，未收。shiji-multi 同步（items＋human_by_cell.tsv 的 02:77:3:5a、02:184:6:13b 改己）。

## 0.1.5（2026-12-22）7 格出处补记
CV0 金标混入AI 清单（ai-team domain/CV/CV0/标注调度/金标混入AI-1222/）把 01 u217、u4890、u8647，34 u7998，35 u24360，38 u11357、u30368 列为「乙·要核来源」：中心库决定表里这几格现在只剩 AI 行。SJ 核实：源事件是用户本人的整册快审（char-review-grid／-r2，10-28）和冷启字卡（H-cold-sj-1115p/q，11-15），level=human；12-14 清理无 u 的 text_decision 时因「后有同字行」被删出决定表（CV0 text_decision无u删除-受影响格-1214.tsv）。字没变，label_origin 保持 human，条目加 `source_note` 写明出处。
