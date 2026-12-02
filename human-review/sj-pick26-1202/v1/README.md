# human-review/sj-pick26-1202 v1（史記 26 格选字页人裁）

- **来源**：CV0 标注调度第二十五批选字页 Artifact `JUEBU9oTQVzmmDjGHHyyko`（char_card 1.6.7）。CV0 收回的逐格清单快照在 `source/page-picks.tsv`。标注页只是收集工具，存档以本目录为准。
- **谁标的**：Sheldon（`label_origin: human`）。
- **日期**：2026-12-02 06:50–06:51Z（每条 `ts` 为页上点按时间）。
- **规模**：26 格。选字 13、认不出 12、切分有问题 1。
- **背景**：这 26 格原是 SJ 自判（`SJ-wiki-1130` 18 格、`SJ-ref2-1130` 3 格、`SJ-ref2b-1130` 5 格），按 12-02 定的史記改记 AI 第二步交用户裁。用户选的字与 SJ 自判只有 20:115:7:11 不同（用户选「𦊅」，SJ 判「突」）。

## 中心库

同一批点选已写进中心库，批次 `H-sheldon-1202-sj26`（25 条，actor=user，level=human，by=sheldon；选字 v=confirm，认不出 v=figure unk=无法识别），原样在 `source/events-H-sheldon-1202-sj26.jsonl`。切分有问题那格（25:114:8:20）不写人裁事件，转切分线 CV2。

## 锚

挂 `(book, vol, u)`：u 是册内永久字格号。`page_image_sha256`、`bbox`（`raw_page_px@top-right`）取自 book-text main 的 char.json／cord.json（rev 见 metadata.json `book_text_rev`）。`cell_key_at_labeling` 只供人读。

## 特殊取值

`expected.char` 为 `?`（`kind: unrecognized`）是用户点「认不出」；`seg`（`kind: seg_defect`）是「切分有问题」。这两类不是字，bench 取字金标时跳过。

## 与 decide-bench/human-rulings/988g3f0wsu 的关系

其中 5 格（02 u24703、02 u49964、04 u19418、05 u8399、08 u11797）在 human-rulings 里有更早的用户人裁，字与这次不同；这次是用户本人重判，human-rulings 0.1.1 把那 5 条标 `status: superseded` 并在 `history` 指向本目录。

## 重建

`python scripts/build_gm2_sj_pick26_1202.py --book-text <book-text>/Book/w/s/u/988g3f0wsu/default --bt-rev <sha>`（只读 `source/` 和 book-text）。以后再裁，出 v2，不改 v1。
