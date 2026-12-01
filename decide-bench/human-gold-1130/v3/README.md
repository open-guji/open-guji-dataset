# decide-bench/human-gold-1130 v3（3.0.0）：单笔差字对 10 格

2026-11-30 CV4 抽查「大模型小图判与机器字不一致」的单笔差字对放行格（量法见 ai-team `domain/CV/CV4/单笔差字对放行格-量法与现状-2026-11-30.md`）。v1、v2 是别的批，评测三版都读。

| 批 | 格数 | 字 | 来源 | label_origin |
|---|---|---|---|---|
| 复核页（char_grid，Sheldon 点） | 8 | 殿本 士土、千干于（6）；史記 太大（2） | Sheldon 全点「对」＝机器字对，Sonnet 小图判的另一字是误判 | human |
| 文意组重判 | 2 | 殿本 末未（01:168:3:7、01:155:1:21） | claude-fable-5-2 看整列图＋特写，均判「末」（紀事本末類 0.9；增刪之始末 0.85），未经人看 | ai |

- 谁标：Sheldon（8 格）；fable-5-2（2 格，评测默认只认 human，ai 行只作参考）。何时：2026-11-30／12-01。
- 册：殿本＝四庫全書總目（book 96mid1ogzk）vol 01；史記＝988g3f0wsu vol 03。
- 锚：不挂旧格号。`anchor.content_sha`＝页图 sha256，`bbox`＝页原始像素（原点页右上，`raw_page_px@top-right`）；`u` 本批没取到（null），靠页号＋sha＋bbox 定位；`cell_at_cut` 只备查。
- 原始件：`source/复核页冻结卡.jsonl`（页 sha、bbox）、`source/复核页读回.json`（点即存读回）、`source/fable-5-2-重判.json`。
