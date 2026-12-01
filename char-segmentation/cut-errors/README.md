# cut-errors：人标切分错汇总（切分检测的召回正例）

归属：CV2（切字研究 Q1「补金标缺口」，2026-11-30）。给出口闸 `cut_gate` 和切分问题检测量**召回**用：这些格、列是人看过并判为切分有错的，检测函数应当报得出来。

## 这份集子是什么、不是什么
- 是：各书线（QTW、MJ、MBJ、WYG、SJ、ZM）把手头已有的人标切分错汇到一处，CV2 归一成一张表。**只整理已有标注，没有新标。**
- 不是：切分金标。这里只知道「这格／这列切错了」，不知道正确切法。正确切法的金标在 `cut-bench`（整列）、`cut-lattice`（逐线）。
- 不是随机样本：都是人在快审页、网站、根因排查里碰到并标出的错，不能拿来估整册错误率，也量不了精度。

## 数量（`counts.json`）
| 书 | 格 | 列 | 说明 |
|---|---|---|---|
| 全唐文（qtw） | 101 正例＋44 难负例 | 247 | 难负例＝Sheldon 点了「切分有问题」，切分线看图判切分是对的（`positive: false`） |
| 脉经（maijing） | 108（其中 68 是旧格号，`status: stale`） | 149 | 列里 80 是人钉列（第 1 册部分经 Sheldon 认可，第 2 册 MJ 看图定），69 是 seg check 机器筛出、没人核（`human_verified: false`） |
| 朱楓林集（mbj） | 46（17 格 stale） | — | 带原图 bbox |
| 史記（shiji） | 53 | 449 | 人（Sheldon、网站读者）点出的 52 列；其余是 SJ 看图定框的钉子列（`human_verified: false`，较可信但不是人直接点的）。钉子修好后现行主包已切对，量召回要用修复前的产物（旧主包 cv0.7.112） |
| 汉书（hanshu） | 71 | — | 38 格是快审页「字形标错」，未必是切分错（`positive: null`，未定）；18 格是 WYG 叠图复核、已用钉子修的（`human_verified: false`，带错误类型） |
| 殿本（dianben） | 见右 | 见右 | 共 1056 条，都是中心库人裁（手切格、字块质量、挪线、改格数）。**921 条 stale**：页号是 10-27 换图源前的旧页号，对现图不对应，只能看类型分布；能直接用的是 active 117 条；Book 点名的 7 列是历史错、ZM 核过现包（cv0.7.116）已修好，`status: fixed`，量召回要用修复前的产物（原点名的 16:164:3 是列号数反、并非切错，已删）；retired 6、根因台账 5（`human_verified: false`） |

计召回时的缺省口径：`positive == true` 且 `human_verified == true` 且 `status == "active"`。

## 字段（items.jsonl 一行一条）
`id`、`book`（短名）、`book_id`、`vol`、`page`、`col`、`slot`（格级才有，含 a／b）、`u`（字格永久编号，有才填）、`granularity`（cell／col）、`error_type`（来源给的粗分或根因描述，多数为空）、`positive`（true／false／null）、`human_verified`、`labeler`、`status`（active／stale／retired／fixed（现包已修好的历史错）：stale＝标注时的格号来自更早的切分，现在只能按页、列粗对）、`bbox_page`（raw_page_px@top-right，朱楓林集有）、`source`、`note`、`raw_file`。

## 键的局限
多数条目只有「册:页:列:格号」，格号随重切会变；没有页图 sha。用的时候按 册＋页＋列 对到列，格级再用 u 或 bbox 对。补稳定锚（页图 sha＋bbox）是下一版的事：全唐文的 bbox 在中心库人裁事件 `target.anchor` 里，脉经、汉书要按当时的产物包反查。

## 用前必读：人钉列在现行包里是对的，不能当现行包的正例（12-01 更正，0.1.1）
- 来源是「manual-cells 手钉列／钉子」的列级条目（全唐文 198、脉经 80 条等），意思是**自动切分在这列切错过、人把整列的框钉死了**。钉子进了产物包以后，这一列在现行包里是按人定的框切的，**是对的**。
- 所以拿这些列量检测器的召回，只能用**不带钉子的自动切分产物**（cut-bench 的 run、`guji bench run cut-2d` 的工作目录），不能用现行包。11-30 检测线程拿现行包量，得到「报 107 列对 94」这类数字，是泄漏：人钉框不收缩、雙行小注两框重叠，检测模型认出的是「人钉框」而不是「切错」（六册 175 个人钉列报 174；没钉的列上已知错 27、报 43、对 7）。更正见 ai-team `domain/CV/A22/字框怀疑分-2026-11-30/字框质量模型.md` 12-01 节。
- `now.still_wrong` 原先是用同一个检测模型的分初判的，在人钉列上不可信。0.1.1 起：`now.pinned_in_eval_pack`＝这列在评测包（`now.eval_pack`）里是否人钉；是的条目 `now.still_wrong` 改记 `pinned`（177 条，原脚本判留在 `now.still_wrong_script`）。没钉的条目照旧（likely_wrong 7／likely_ok 43／unsure 10／gone 12），仍是脚本初判、没人看过。
- 列级真值请用 `cut-bench`（有正确切法，能判「列全对」）；本集只作「哪里出过错」的线索与难例来源。

## 用前必读：格号会漂（检测线程 11-30 实测）
- 只有格号、没 bbox 的格级正例，在**重切过的册**上量不了召回：全唐文 001（现包 cv0.7.104 k11）25 格正例按同格号看现包，绝大多数已指到别的、切对的字；朱楓林集第 1 册 28 格按 bbox 对现包，IoU≥0.8 只对上 2 格；脉经第 1 册 16 格里 11 格现包仍错、5 格现包看着没问题。脉经第 2 册（MJ 11-29／30 按现行 main 标）可直接用。
- 所以量召回只取「标注时的包＝评测包」或「bbox 仍对得上」的条目；全唐文 44 格难负例同理。
- 已并入一部分（`now` 字段，249 条：全唐文 001／046／050／053／054、朱楓林集 1、脉经 1）：`now.eval_pack`（评测用的现包）、`now.bbox`（现包同位框，raw_page_px@top-right）、`now.page_sha256`、`now.still_wrong`（likely_wrong 170／likely_ok 49／unsure 18／gone 12，**检测线程脚本初判、没人看过**，`now.verified: false`）。量现包召回先只取 likely_wrong；likely_ok 与 unsure 要看图确认后才能改 `positive` 或 `status`。拼图在 ai-team `domain/CV/A22/inbox/切分错正例-1130/still-wrong/`。
- 0.2.0 计划：其余册补齐 `now`、unsure 18 条看图定；每条加标注时的产物包 label、页图 sha、标注时 bbox，再加一列 `still_wrong`（现行包里是否仍错：检测线程脚本先筛、人看拼图确认）。

## 来源
`raw/` 是各书线交来的原表与它们自己的说明、生成脚本（原样保留）：
- 全唐文：QTW 11-30 第二版（并进切分线清单）（中心库 seg_defect 事件、字形库自检、层 2 标注页、切分根因台账）。
- 脉经：MJ 11-30（dataset #159、#206 的快审与人裁，中心库 manual-cells 钉子，第 2 册现行 main 的 seg check）。
- 朱楓林集：MBJ 11-30（`decide-bench/book-human/98y6h42f41` v0.1.0＋书仓 structure.tsv）。
- 史記：SJ 11-30（网站 seg_defect 事件与待审票、manual-cells 钉子 448 列、touching-cuts；钉子列的正确格框在中心库 manual-cells）。
- 殿本：ZM 11-30（中心库 verdicts 的 manual-cells、instances、touching-cuts、column-slots，切分根因台账，Book 点名 8 列；没含网站读者切分票）。
- 汉书：WYG 11-30（快审页 698wF3、W3u1 的点选，叠图复核）。
归一脚本 `build.py`。

## 版本
- 0.1.0（2026-11-30，CV2）：六书 2324 条首版（五书 1268＋殿本 1056，殿本 921 条是旧页号 stale）。
- 0.1.1（2026-12-01，CV2）：`now` 加 `pinned_in_eval_pack`；评测包里已是人钉的 177 条 `now.still_wrong` 改 `pinned`（原值存 `now.still_wrong_script`）；README 写明人钉列不能当现行包的正例。条目数不变。
