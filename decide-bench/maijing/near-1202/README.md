# decide-bench/maijing/near-1202：脉经第 1 册形近簇快审（CV4，2026-12-02）

**来源**：Sheldon 在[形近簇快审页](https://claude.ai/artifact/4pCvwGSFb6ZWK6EFgBVFBd)（manager review-pages char_grid 1.4.2，db 集合 `review`，原图裁块、--no-ink-fit）上点的，2026-12-02，10 屏全提交，275 格：**对 266、不对 9**。收回 tail-gaps 0 缺、275 格与上页格一一对上。CV0 收回原件 `raw-review.tsv`（ai-team domain/CV/CV0/标注调度/收回/脉经形近簇275格-1202.tsv）。

**怎么挑的格**：第 1 册 cover8 包、cv dev（#2487）从 glyph_near 起关人裁重跑的收尾产物里，机器字／整理本字／3b 组属于 15 个形近组、且不在 maijing 1.0.0 测试集与调参集里的格；每组按机器字轮流取、优先待审格与库前 5 含组内别字的格，补到每组约 30 格。按文意判的组（jys 己已巳、ry 日曰、wm 未末）不上页；含「日」「未」的 rm、sz 也没上。**不是随机样本**。

| 文件 | 条数 | 说明 |
|---|---|---|
| `items.jsonl` | 266 | 点「对」：`expected.char`＝机器字（人确认，严格码位） |
| `wrong.jsonl` | 9 | 点「不对」：只知机器字错（`expected.verdict=wrong`、`status=pending_char`），待组内选字页补正字后追加 |
| `page-items.jsonl` | 275 | 上页格（冻结格号、机器字、组、是否放行、通道） |
| `ubind.json` | 275 | 格号→u 绑定（IoU 最低 0.776，无重 u） |
| `raw-review.tsv` | 275 | 收回原件 |

**锚**：`anchor.key_at_freeze`（同 maijing 1.0.0 冻结包 `cv0.9.11-c1-g-577c2a-k2-cover8`）、`u`（身份账 feedback/uid/1.jsonl 现存 u）、原图框 `bbox`（raw_page_px@top-right，manager `crop.load_boxes` 含备选列换列，就是页上裁块的框）、`cord_box_xywh`、`page_image_sha256`。

**split**：按 `testsets/maijing/pages.yaml` 第 1 册页表，266 格都在 split=test 页上。**没有并进上层 `items.jsonl`**（1.0.0 冻结测试集不变，基线可直比）；要进 decide／decide-groups 跑分另开 cv PR 读本目录。

**与旧标注重格 7 格**（`prior_label`）：5 格一致；u 895（1:11:5:8）旧标「候」、本页确认「𠋫」（候／𠋫 异体，严格码位以本页为准，旧标是 11 月快审）；u 1602（1:14:9:17a）旧标「冷」、本页点「令」不对，一致；u 6888（1:40:11:17a）旧标切分错、本页点「目」不对，一致。

**按组**（本目录对格数 ＋ 1.0.0 已有 → 合计；仍缺到 30）：dt 20+10=30；rr 25+5=30；zy 22+8=30；gm 25+5=30；xb 24+6=30；sy 27+3=30；men 10+20=30；chuo 13+17=30；mz 28+1=29（缺 1）；xjz 4+25=29（缺 1）；wj 21+6=27（缺 3）；ci 20+3=23（缺 7）；liang 14+3=17（缺 13）；yz 9+3=12（缺 18）；hou 4+6=10（缺 20）。不对 9 格：刺 6（1:37:12:9、1:38:3:10、1:39:2:19、1:40:1:8、1:40:5:3、1:41:11:17）、令 1:14:9:17a、間 1:20:9:14、目 1:40:11:17a。

生成：`python scripts/build_cv4_maijing_near_1202.py --pack1 <第 1 册冻结包产物根/1>`。
