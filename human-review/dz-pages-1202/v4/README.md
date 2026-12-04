# human-review/dz-pages-1202 v4（殿本确认页点选：三张页 40 条＋小卡 2 条；v2 的两条作废已撤回）

- **来源**：Sheldon 2026-12-02 18:19–18:21Z 在三张 char_card 1.6.7 页点选：九格卡 `XoiGMtkjRqZvo1zDXkecuQ`（9 格）、补迁移页 `M5GJw4YP1FNCrQh9REeAah`（17 格）、职名页 `CSWY1PjayRsB5aw9Rkre1s`（14 格）。读回表在 ai-team `domain/文本/降待审/殿本/用户点选读回-2026-12-02.md`，`source/page-picks.tsv` 是本页的快照。
- **谁标的**：Sheldon（`label_origin: human`）。**规模**：40 格——选字 34、不是字 4、认不出 1、切分有问题 1。
- **中心库**：选字 30、不是字 4 共 34 条已写进中心库，批 `ZM-sheldon-pages-20261202`（`source/events-…jsonl`），无 u 的 4 格和难认 1 格、切分 1 格没写事件。
- **锚**：册＋u，`page_image_sha256`、`bbox`（`raw_page_px@top-right`）取自 book-text main 的 char.json／cord.json（rev 见 metadata.json）。

## 特殊条目（status 不是 active 的）

- `pending_u`（4）：38:66:5:-1 說、38:66:5:6b 採；05:115:2:6a 卷、01:46:2:-1 王（**v4 恢复**，同 v1，见下）。现行切分无此格、无 u，用页坐标（GM2 12-02 定的 `raw_page_px@top-right`）＋页图 sha 锚，待重切补出格、IoU≥0.5 且页图 sha 相同后绑 u、补写人裁。待审条目在中心库 `feedback/lists/pending/96mid1ogzk/{38,05,01}.items.jsonl`。
- `void`（2）：01:87:9:13（认不出，用户另写「职」，进难认登记，不是字金标）；05:21:4:12（用户点「切分有问题」，但现行包 12a=撫 切对、12b 本空，卡上画的是旧无 sub 整格框，CV0 12-02 结为非缺陷）。
- `stale`（3）：02:92:4:2、08:7:6:21（不是字）与 01:88:7:21a（选「一」）在 book-text main 暂无该格，bench 取金标时以 u 为准。
- `expected.kind`：`not_a_char`＝用户点「不是字」，`unrecognized`＝认不出，`seg_defect`＝切分有问题；这三类不是字金标，取字金标时跳过。

## 重建

`python scripts/build_zm_dz_pages_1202.py --book-text <book-text>/Book/g/z/k/96mid1ogzk/default --bt-rev <sha>`（只读 `source/` 和 book-text）。v2 只改上面两条的 status／note，v1 冻结不改；源文件同 v1。

## v2 变更记录（2026-12-02，CV4）

- 05:115:2:6a、01:46:2:-1：`pending_u` → `void`，原因「目标格不存在，卡图错位」（见 dataset #333 后续核对）。
- 05:21:4:12、01:87:9:13 本来没写事件，仍是 void，备注不变。
- v1 文件一字未动。

## v3 追加

小卡 Artifact `94S3gtgi8Rf59E4qYrFHrj`（2026-12-02 22:28Z，Sheldon 点选）：01:2:7:18（u283）选「今」、01:112:9:21（u16137）选「淸」，已写进中心库，批 `ZM-sheldon-pages-20261202b`（`source/events-ZM-sheldon-pages-20261202b.jsonl`）。其余条目同 v2（v1/v2 不动）。重建：`python scripts/build_zm_dz_pages_1202_v3.py --book-text <book-text>/Book/g/z/k/96mid1ogzk/default --bt-rev <sha>`（先把 v2 拷成 v3）。

## v4 变更（2026-12-04，CV4）：撤回 v2 的两条作废

- 05:115:2:6a（卷）、01:46:2:-1（王）：`void` → `pending_u`，status／note 恢复为 v1 原样（Sheldon 2026-12-04 05:49Z 明确同意撤回；按 12-02 规矩作废人标须用户定，v2 当时未经用户定）。
- 其余条目同 v3（含 v3 追加的今、淸）；v1/v2/v3 冻结不动。
- 注意：这两格 v2 所述「目标格不存在、卡图错位」的核对结论本身未被推翻，只是作废由用户裁；日后用 crop_cell 重出小卡请用户重看的路径仍在，由标注调度排。
