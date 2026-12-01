# decide-bench/qtw-new：全唐文新册（031、046）定字评测集 v0.3.0（2026-11-30，CV4）

全唐文 031 起是 cv 0.9.4 的新册（001–030 与 small／large 的 004、005、008 是旧册），此前定字 bench 没有新册金标。本分片是起步版：**只收已有人裁，没新增标注**。

| 册 | 评测格（active） | 其中事件人裁 | 其中包内人裁 | 待核（review） | 争议（disputed） | 页 |
|---|---|---|---|---|---|---|
| 031 | 13 | 5 | 8（agree_ref 2、no_ref 6） | 0 | 0 | 见下 |
| 046 | 87 | 60 | 27 | 9 | 3 | 见下 |

共 100 格 active、62 页（有金标的页）。`review`（9）＝包内人裁字与参校本不同、没有推翻痕迹，先不评测，等人看；`disputed`（3）＝事件人裁与包内人裁字不同（046:138:9:11 巿／市、046:4:1:1 篋／篚、046:95:9:13 候／𠋫），等人看。

- **冻结输入**：`bench.yaml`，031＝`cv0.9.4-c80-g-a7720e-k13-qtw031-ms5`，046＝`cv0.9.4-c81-g-350dd9-k13-qtw046-ms7-a3`（各册 main 包，R2，digest 核对）。这两个包早于 3b（`glyph_near`）这一步，包里没有它，所以 `from: glyph_near`：从 3b 起重跑到定字收尾。
- **锚定**：`anchor.bbox`＝原图框（`raw_page_px@top-right`，cell_shrink 框），`anchor.page_image_sha256`＝页图 sha256（册包 `_raw_index.json`）；全唐文没有 u 账（`u: null`）。评测按框找现行切分里 IoU 最大的格，不按格号。
- **跑法**：`guji bench run decide --book 995ejelvk0 --arg set=qtw-new [--arg d4=compare]`（cv `eval/benches/decide.py`；只跑有金标的页，页内整页照跑）。`d4_3b_config.json`＝d4=compare 用的 3b 方法配法（全唐文中心库册配置里没挂 3b 方法，不给就两边都是本地现算、对照无意义）；模型在数据目录 `config/groups/`，工作区根下也要有一份。
- **基线（11-30，cv dev a12664f 本机，关人裁）**：放对 99、放成异体 0、放错字 **0**、拦住·首选对 1、放行率 0.99、缺格 0；4c 漏字 0。d4=compare（配 3b）：现役读 3b 与参照本地现算逐格差异 0／56,131 格，方法格 148/157 读 3b，本地现算 9（都是 3b 没触发），版本不符、无产物、模型缺 0。
- **局限**：金标只有 100 格，且 98% 是参校本一致的格，对放行错率没统计力；要量放行错率得补放行格的人抽查（待标，见 ai-team `domain/CV/A24/decide-bench/qtw-新册补标方案-2026-11-30.md`）。
- 构建：`decide-bench/tools/build_qtw_new.py`。

## v0.2.0 增补（2026-11-30）：放行抽查
- 来源：`qtw-spot-1130` 两页（031、046）聚类抽查页，**用户（Sheldon）当天点审**，整页默认机器字对、只点错的；共 239 格，去掉与 CV3 文意判字 232 格重叠的 28 格，余 211 格。
- 入集 195 格（11-30 终判后补 4 格机器字对，共 199；`label_origin: human_audit`，`stratum: 抽查·<通道>`，`expected.char`＝机器字，`input.ref_char` 为 null）；点错 16 格记在 `bad_flags.jsonl`：其中 4 格复核后机器字对已补入金标，其余 12 格（送审 9、放行错 3）不进评测。
- 分层与归因（11-30 终，CV4）：match_ref 随机对照 40 格 0 错；其余每通道至多 6 格。**「送审首选」层（stratum `抽查·送审首选`，20 格，点错 9）不是放行通道**：这些格 admit=false，没有放行，不会进文本，点错只说明送审格首选字不对（对应指标 `review_top1_ok`，抽查 11/20；9 格点错未再复核），**不计入放行错率**。放行格（除 match_ref 外 191 格）抽查点错 7，经 QTW 复核＋Sheldon 终判，**最终确认放行错 3 格（3/191＝1.6%，Wilson 95% 上限约 4.3%）**，另 4 格是抽查点错或误点、机器字对（已补入金标）。抽查是分层抽样、不是随机样本，通道内格数很少，只能当线索、不能当率。
- 放行错集中在单笔差字（七／匕、干／千、氏／氐），没有明显偏松的通道。

| 通道 | 抽到 | 抽查点错 | 终判放行错 | 两册放行约 |
|---|---|---|---|---|
| 送审首选（未放行） | 20 | 9 | —（未放行） | 48 |
| rare_ref | 12 | 2 | 0 | 179 |
| iron | 9 | 1 | 1 | 10 |
| coord_fallback | 9 | 1 | 0 | 10 |
| consensus_lib | 12 | 1 | 1 | 14 |
| vis_ruling | 12 | 1 | 1 | 35 |
| near_knn | 3 | 1 | 0 | 3 |
| 其余通道合计 | 约 113 | 0 | 0 | — |
| match_ref（对照） | 40 | 0 | 0 | 54,006 |

### 放行点错 7 格终判（`bad_flags.jsonl`）
QTW 形近字线两路盲判一致才写 AI 级事件（rev 1934494）；留 Sheldon 的 3 格已由 Sheldon 终判。

| 格 | 放行通道 | 机器字 | 终判 | 说明 |
|---|---|---|---|---|
| 031:40:3:16 | vis_ruling | 七 | **放行错，正字匕** | QTW 已写 AI 事件（kind=audit_admitted_wrong） |
| 046:83:4:20a | iron | 干 | **放行错，正字千** | QTW 已写 AI 事件 |
| 046:139:3:11 | consensus_lib | 氏 | **放行错，正字氐** | Sheldon 终判；QTW 落事件 |
| 031:43:8:2 | rare_ref | 純 | 机器字对 | Sheldon 点对（填純），kind=audit_misclick |
| 046:87:1:7 | near_knn | 一 | 机器字对 | Sheldon 点对 |
| 046:146:5:22 | rare_ref | 忘 | 机器字对 | QTW 复核图就是「忘」，抽查误点 |
| 046:111:1:1 | coord_fallback | 忘 | 机器字对 | 同上 |

机器字对的 4 格已补入 items（`抽查·<通道>`，label_origin：純／一为 human_audit，忘×2 为 llm_audit），共 199 格抽查金标（另有 CV3 交回 2 格）。

送审点错 9 格（kind=audit_unadmitted_top1，不放行）：031:87:1:9 士、046:99:1:1 躡、101:7:11 干、34:9:19 儓、111:6:3 仁、59:3:1 𩢍、75:4:12a 單、157:4:8 曇、34:2:4a 占。

- 送审点错 9 格不给正字、不进评测；放行错 3 格已有正字（匕、千、氐），不进评测、只作回归例。
- **decide-guards 回归例**：`gate-cases/qtw-newvol-audit.jsonl`（`tools/split_qtw_audit.py` 生成）：抽查 195 格（放行则字须＝金标）＋点错 16 格（不放行或字≠错字；放行点错的 7 格带 known_exception），decide-guards 按通道报「抽到／放行对／放行错／送审、Wilson 95% 上限」（放行错 3 格带 known_exception，修后移除），送审首选单看。
- CV3 交回 2 格（031:108:3:5 示、046:15:1:17 以）CV4 看原图判定，入集 `label_origin: llm_audit`（模型判读，非人裁）；共 197 格新增。
## v0.3.0（2026-11-30）
新增 `silver/`（与 v0.2.0 的 239 格抽查不重叠）：放行格银标抽查 75 格（模型盲读预筛＋Sheldon 点错），见 [silver/README.md](silver/README.md)。`items.jsonl` 本版不变。
