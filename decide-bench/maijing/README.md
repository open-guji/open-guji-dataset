# decide-bench/maijing：脉经定字测试集（v1.1.1，CV4，2026-12-02）

量第四步定字收尾（`char_decide`）在《脉经》上的放错字、放行率；`decide`／`decide-gate`／`decide-groups` 三项护栏对脉经缺省用这个集（cv `eval/benches/decide.py` 的 `BOOK_SET`）。只有第 1 册。

**来源**：全部从 [`decide-bench/book-human/99k3i35yww`](../book-human/99k3i35yww) 挑，不新标。标注人 Sheldon（MJ 快审页、人审页、网站校对，2026-11-18 至 11-27）。**不是随机样本**（快审按「待审」挑格），能比算法、不能估全册错率。

## 内容

| 文件 | 条数 | 说明 |
|---|---|---|
| `items.jsonl` | 1,520 格／59 页 | 测试集：`vol1-u` 里 verdict=confirm 的人裁，页在 `testsets/maijing/pages.yaml` 1.1.0 第 1 册 split=test |
| `tune.jsonl` | 10 | 调参集：测试页之外 1 格（p66）＋ events-no-u 第 01 册补上 u 的 9 格（status=uncertain，见下） |
| `dropped.jsonl` | 50 | 剔掉的格与理由 |
| `wenyi-check-1202.jsonl` | 6 | 己已巳、日曰 6 格的文意核对（依据、上下文、谁判） |
| `build-stats.json` | — | 生成时逐类计数 |
| `near-1202/` | 274＋1 | 形近簇快审＋组内选字（12-02，Sheldon）：定字 274 格（严格码位）、切分错 1 格不计分；**不并进 `items.jsonl`**，见该目录 README |

## 锚与跑法

- `id`＝`99k3i35yww:<冻结格号>`；`anchor.key_at_freeze` 是冻结包（`bench.yaml`：第 1 册 main 包 `cv0.9.11-c1-g-577c2a-k2-cover8`）里的格号，另带 `u`、原图框 `bbox`（raw_page_px@top-right）、`cord_box_xywh`（身份账 cord 框）、`page_image_sha256`（与页表一致，已核）。
- 绑格：金标的 u 框（cord，左上原点）换成右上原点，与冻结包 `row_segment` 的 `quad_page` 做 IoU（≥0.5、次格 <0.2）。1,537 格里 1,528 格绑到的格号与金标 `key_now` 相同。
- 从 3b `glyph_near` 起重跑到收尾（包早于 3b；书配置开着 `group_flow_near_from_3b`，从 align_ref 起跑 3b 通道不生效）。关人裁（`use_human_verdicts: false`＋`vis_ruling_skip_human`）。脉经裁定库里没有 ctx_ruling，覆盖档为 0，主分＝全部 1,520 格。
- `python -m open_guji_cv.eval.decide_bench.run --shard <本仓>/decide-bench/maijing --ws 99k3i35yww=<脉经工作区> --work <目录> --name bench --books 1 --no-warm-check`；或 `guji bench run decide --book 99k3i35yww`（缺省即本集）。

## 口径

- **严格码位**：金标就是 Sheldon 定的码位，不折叠异体；score 仍把异体选形单列为「放成异体」（不进 wrong_admit），严格码位要把它加回去看。
- **己已巳、日曰按文意**（Sheldon 12-01：全书混刻，录字按文意）：测试集里 6 格，上下文按 `utils.final_ctx.flatten` 取，逐格核对，金标都与文意一致，没改字（见 `wenyi-check-1202.jsonl`）。
- 沿用 `decide-bench/large` 上 Sheldon 11-26 的复核：1:51:2:2 埶→熱（vol1-u 里还是旧字）。

## 剔掉与没收的（都不需要用户新标）

- `vol1-u`：非字金标 17（切分错 16、非字 1，留给 4c／切分）；框绑不上冻结包格 20（IoU 0.22–0.63，cover8 与当时切分不同）。
- `events-no-u`：第 02 册 498（11-27 重切，旧格号作废、无字块索引）、第 03–06 册 1,529（没有产物包与身份账）挂不上 u，全剔；第 01 册 57：非字 17、旧格号查不到 8、框绑不上 10、与已收格重格 13（其中 12 格同格不同字：1118q 批格号整体错位，后来另出 rebind 批），只有 9 格补上 u，因旧格号不可靠只进 tune、status=uncertain。
- `glyph-human` 3,515：就是本书字形库（h1:3514）本身，当测试题等于考库里原题，不收。
- 第 2 册带 u 的人标（v2-*，约 320 格）：多在备选列上（cells_sha 带 @alt），没绑；等第 2 册冻结包选定再做。

## 已知局限

- 冻结包的 3a `glyph_match` 是用含本册人裁刻例的库（h1:3514，第 01 册 1,488 例）跑的，3a 首位可能借到本格自己的刻例；本集只量第四步，绝对放行率偏乐观。`human_leak` 只查第四步有没有走人裁通道。
- 字组样本少：全页跑 56 组有数据、全部 <30 格；1.1.0 用 `near-1202/` 补了 15 组（见该目录）。

## 基线（2026-12-02，cv dev 2b17f23＋cv4/maijing-decide-set，从 glyph_near 起）

| 放对 | 放成异体 | 放错字 | 拦住·首选对 | 拦住·首选错 | 缺格 | 放行率 | human_leak |
|---|---|---|---|---|---|---|---|
| 1,244 | 21 | **2** | 206 | 47 | 0 | 83.4% | 0 |

- 放错字 2 格都是 Sheldon 11-26 已确认的算法错，也在 `gate-cases/mj-incidents.jsonl`：1:24:11:13 千→干（match_ref）、1:54:4:11 冐→胃（context）。在算法修好前，这两格会让 `decide` 护栏 wrong_admit=2。
- 放成异体 21 里 1:25:3:12 胄→胃、1:60:7:20 大→太 两格在异体表（variants 图／edges.tsv）里算异体，严格码位下应记错；是表该改还是金标该核，已报 CV0、CV3（共用折叠表）。
- decide-gate（全页）：放错 2 格检出 0；放对 1,244 格 fail 误报 0；人裁冲突 0。decide-groups（全页）：组内格 237，wrong_admit 1（千→干，zy 组）。
- 耗时：exp 约 40 分钟，其中 37 分钟是 rare_candidates 首次建生僻字模板缓存（每个新缓存目录建一次），其余各步合计约 3 分钟。

## 版本

- 1.1.1（2026-12-02）：near-1202 不对 9 格选字收回：8 格定字（刺→剌 6、令→冷、間→閒）并进 near-1202/items.jsonl，1 格切分错进 seg.jsonl 不计分。
- 1.1.0（2026-12-02）：加 `near-1202/`：形近簇快审 266 格（15 个形近组，8 组补到 30 格）＋不对 9 格待选字；`items.jsonl` 不变。
- 1.0.0（2026-12-02）：首版，CV4。
