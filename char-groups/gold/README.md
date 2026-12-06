# char-groups/gold：字组定向金标（史記，CV4，2026-11-29 起）

来源：SJ 形近字线 2026-11-29 整理（ai-team `domain/史記/史記-形近字看图判定-2026-11-29/`）。字段：`book vol u cell char group src split by at note`（`u` 是该册内格的稳定号，`cell` 是 册:页:列:格）。

| 文件 | 含义 | 能干什么 |
|---|---|---|
| `items.jsonl` | **金标**：`src=human`，Sheldon 看图页核对模式逐格确认（jisi 15、riyue 15，AI 判字 30/30 对） | 当 test 金标，量放错字 |
| `silver.jsonl` | **银标**：`src=vis`，Claude 放大看图判（sui 44、guanm 16、riyue 66 的「字」＝当时字＝参校字），非人确认 | 只作 dev 参考与翻转清单里的对照，**不进 test、不当金标报准确率**；guanm 把握中等，待 Sheldon 抽查 |
| `undecided.jsonl` | 肉眼分不出刻形（yinv 12、can 13），`char` 为空 | 只记格号，不当标签 |

- riyue 66 格没有逐格人判，`char` 是当时字（＝参校字），仅「按整理本走的候选」，别当金标。
- Sheldon 11-26 暂归一 歲／關／陰／參，11-27 日曰、己已巳只做文意不做字形区分：这些组的刻形标签暂不用于字形判法，用来量「退出 group_flow 后按整理本走」是否更对。
- 人确认的格再攒到每组 30–50 格才能出 test（整体方案第十一节）；标注暂停中（Sheldon 11-27），本目录只收已有的。

## 全唐文 wu 嗚鳴、ci 刺剌（CV3 标注页，Sheldon 人裁，2026-11-29 入）
- `wu/items.jsonl` 48 格、`ci/items.jsonl` 50 格：`src=human`，全唐文 001–030（v0.1 册），split 留空。机器银标（seed_admit）与人裁 100% 一致；「其他」类 char 是干扰字（鴻、鴨、利、羽、則）。
- 每行带 `stratum`、`stratum_weight`（层内总数／抽中数，可估总体）和 `silver`。`u` 暂空：全唐文没有 u 账，补 u 时按 `cell` 回填。
- 卡与原始裁决：ai-team `domain/CV/CV3/标注页-2026-11-29/`。

## 全唐文 hou 候侯𠋫（CV3 标注页，Sheldon 人裁，2026-11-29 入）
- `hou/items.jsonl` 50 格（全唐文 031/046，split 按 bench3b：046=test、031=dev），`src=human`，`u` 暂空。组内 39 格银标对 38，046:95:9:13 银标𠋫、人裁候。
- 候 只有 6 格，不足 10，待补；俟等其他字作干扰（char 为实际字）。徒徙 tx 64 格全部标完（v2）；之矣 Sheldon 认为不是形近字，不入 gold。

## 存档口径与版本（CV3，2026-11-29，Sheldon 定金标存档要求）
- 标注页（Artifact）只是收集工具，**本目录才是存档**；bench 读这里冻结的版本，不读本机临时文件。
- 每行除旧字段外加：`anchor`（不随切分变的键：`book vol page page_img content_sha`＝原图页 sha256、`space: raw_page_px@top-right`＋`bbox`＝原图像素框，x 从页右边量；`cut_pack`／`cell_at_cut` 只记当时是哪次切分的哪一格，重切后不作身份）、`label_origin`、`status`、`labeled_at`（逐格点选时刻，UTC）、`version`。史記另有 `u`。
- 版本：wu、ci、hou **v1.1**（v1＝CV4 #145／#147 入的原样，v1.1 只补上述字段，`char` 一个没改）；tx **v2**（v1＝14 格，v2＝64 格全标，原 14 格裁决未变）。

| 组 | 书／册 | 格数 | 谁标、何时 | 状态 |
|---|---|---|---|---|
| wu 嗚鳴 | 全唐文 001–030 | 48 | Sheldon，2026-11-29 | 组内银标 100% 对 |
| ci 刺剌 | 全唐文 001–030 | 50 | Sheldon，2026-11-29 | 组内银标 100% 对 |
| hou 候侯𠋫 | 全唐文 031（dev）／046（test） | 50 | Sheldon，2026-11-29 | 组内 38/39；候 6 格待补 |
| tx 徒徙 | 史記 04（dev）／05（test） | 64（dev 36／test 28） | Sheldon，2026-11-29 | 组内 52/52 与银标一致；test 徙 12、徒 6 |

## 全唐文以外：史記 tx 徒徙（CV3 标注页，Sheldon 人裁，2026-11-29 入，v2）
- `tx/items.jsonl` 64 格：组内 徙 35（dev 23／test 12）、徒 17（dev 11／test 6），与银标全一致；「其他」12 格（银标 従 10、役 1、從 1）。`u` 有值。
- 成员格数：徒 17 ≥10、徙 35，够准入下限；test 18 格组内（不到 30），作临时 test，正式准入还要补格。
- 裁图修过一次（原先左右各放宽 12% 带进界栏竖线，改为左右不放宽），14 格裁决在修前修后都保留。

## 不在 gold 的同批标注
- 之矣 23 格：`char-groups/labels/zhiyi-shape-2026-11-29/`，之矣已移出形近字组（cv #2199），只备查。
- 殿本 unified 按页重绑抽样 50 张：`char-groups/labels/unified-rebind-check-2026-11-29/`。
## 全唐文 ci 刺剌 全量网格 480 格（字形线，Sheldon 人裁，2026-11-24 标、11-29 入）
- 并入 `ci/items.jsonl`（与 CV3 抽样 50 格重叠的 38 格字一致，不重复）：全唐文 003–030 册里 剌（19）、刺（461）**全部 480 格**，Sheldon 在聚类网格页逐格确认，464 格＝格下标的字，16 格不对（剌刺二选一，改成对方字：13 刺→剌、3 剌→刺）。`stratum=全量网格`、`stratum_weight=1.0`（全量，不是抽样），`silver` 是格上原标的字。
- `u` 来自 `guji uid table <册>`（旧格号→u，全唐文已有 u 账）；cell 仍保留作人读。
- 原始标注 JSON：QTW 项目共享盘 `qtw-tools/异体组刻形-5a-1124/剌刺-Sheldon网格标注-480格.json`（ok／bad／bad_to）。

## 第二批：rr 人入八、guan 官宫、dt 大太（CV3 标注页，Sheldon 人裁，2026-11-29 入，v1）
| 组 | 书／册 | 格数 | 组内与银标 | 备注 |
|---|---|---|---|---|
| rr 人入八 | 史記 04（dev）／05（test） | 43（人 16、入 15、八 10、看不清 2） | 41/41 | `u` 暂空，身份看 `anchor` |
| guan 官宫 | 殿本 04（test） | 40（官 20、宫 9、其他 8、看不清 3） | 29/29 | 殿本宫宮归一，宮 点宫；册号已按 #163 写 `04` |
| dt 大太 | 全唐文 031（dev）／046（test） | 50（大 22、太 20、其他 8） | 42/42 | 图用 bench3b 冻结 char_patch |
- 「看不清」记 `char: null`、`status: uncertain`，不进准确率。「其他」类 `char` 记「其他」（页上没让写实际字）。
- 卡与原始点选：ai-team `domain/CV/CV3/标注页-2026-11-29/`；成员格数：rr 八 10、guan 宫 9（差 1 到 10）。

## 补准入：dt 大太、guan 官宫（CV3 补准入标注页，Sheldon 人裁，2026-11-30 入，v1.1）
- 为凑够正式校准表准入（每组 test ≥30、成员各 ≥10）补标，行 `version: v1.1`，原 v1 行一个没改。
- dt：全唐文 046 补 12 格（大 6、太 6），全部 `split: test`；dt 共 62 格，test 组内 40（大 20、太 20）。
- guan：殿本 06 补 7 格（官 4、宫 3），`split: test`。06 是 bench3b 的 fit 册，这 7 格拟合时排除、只进 test；guan 共 47 格，test 组内 36（宫 12、官 24）。
- 19 格人裁与银标（seed_admit）全一致；图用 bench3b 冻结图（dt 046 char_patch、guan vol06 原图块 r.png），已排除已在 gold 里的格。
- 卡、出页脚本与原始点选：ai-team `domain/CV/CV3/标注页-2026-11-30/`。

## 2026-11-30 补字格永久编号 u（CV3）
- 按 CV0 11-30 自查要求，给原先只挂锚点（页图 sha＋原图框）的行补 `u`（行顶层 `u`，`anchor.u` 同值，`u_src` 写来源）。来源：中心库字格身份账 `feedback/uid/<册>.jsonl`（史記、全唐文、殿本 siku-zongmu，2026-11-30 拉取），按当时格号 `cell` 查；同一格在账上多份切分里 u 一致才填。
- 核对：已有 u 的 tx 64、ci 493 用同法查回，557/557 一致。
- 标签一个没改，版本号不变（只加键）。
- 补 u：wu 48、hou 50、rr 43、guan 47、dt 62（全部）。
## 史記 mn 蒙𫎇、sui 嵗歲、日曰 ai（CV4，2026-11-30 入，v1）
| 组 | 格数 | 谁标 | 备注 |
|---|---|---|---|
| mn 蒙𫎇 | 60（蒙 34、𫎇 26） | Sheldon 2026-11-30，快审页（字形聚类、全对点错、看刻形） | 点「不对」1 格 |
| sui 嵗歲 | 54（嵗 39、歲 15） | 同上 | 点「不对」15 格；机器歳 6 格没上页 |
| riyue `ai.jsonl` | 45（曰 20、日 14、待人确认 11） | **大模型 claude-opus-5-5 按文意判（label_origin=ai，不是人裁）** | 带图＋前后 12 字；conf≥0.8 记 `status=active`，其余 `pending_human`（char 空）已另出小页请 Sheldon 确认；在已人判 15 格上 13 一致、2 个不一致的 conf 为 0.6、0.3 |
- 全部带 `u`、`anchor`（页图 sha、bbox）；分层取样，`split` 留空，不能当总体估计。ai 行只当 dev 参考，Sheldon 确认后再并入 `items.jsonl`。
- 大模型花费：60 格一次调用，输入约 1.4 万 token、输出约 2 万 token（含思考），按 Opus 档位每百万 15／75 美元粗估约 1.8 美元（非账单实数）。

## 文意字组：大模型按文意判（CV3，Sheldon 11-30 定，2026-11-30 入，v1）
- Sheldon 11-30 定：己已巳、日曰、未末这类只能靠上下文分的字组不交人看图标，先由大模型按文意判，拿不准的才交人。各组 `llm.jsonl`，`src=label_origin=llm`，**不是人裁**。
- 模型 claude-sonnet（子代理），每格判两次：一次只看上下文文字，一次加看列条图（目标格红框）。两次一致且把握都≥0.9 才定（`status=active`、`char` 有值、`conf` 取两次较小值）；其余 `status=pending_human`、`char` 为空，两次判的字、把握、理由都在 `llm` 字段。`silver` 是送判时的机器字。
- 校准（同法）：史記人裁 30 格 30/30；殿本旧 OCR 上下文 日曰 95/110、己已巳 174/183，把握≥0.9 时 15/15、69/73（并入上面两次一致后更严）。
- 格来源：GM4 待判清单（史記 25、朱楓林集 74，有 `u`，无 anchor）＋CV4 decide-bench 全唐文 031/046 文意格 232（无 `u`，身份看 `anchor`）。

| 目录 | 组 | 格数 | 定了 | 备注 |
|---|---|---|---|---|
| jisi | 己已巳 | 181 | 52 | 1 格改字（046:137:9:16 巳→己） |
| riyue | 日曰 | 69 | 29 | 朱楓林集 25 格机器字 □，定为 曰 |
| weimo | 未末 | 12 | 0 | 史記，全部待人裁 |
| rimu | 日目 | 6 | 1 | 全唐文 |
| wenyi-misc | CV4 4b 上下文与机器字不合的格 | 63 | 34 | 定了的 34 格全部＝机器字 |

- 未定的格：全唐文 142 格出了人裁页（CV3 2026-11-30），史記、朱楓林集回 GM4 走网站待审。人裁回来后并入各组 `items.jsonl`（src=human），本文件不改。
- 工作目录与原始输出：ai-team `domain/CV/CV3/文意判字-2026-11-30/`（`run2/results.jsonl`）。
- **v1.1（同日，Opus 复判）**：215 格未定的交 Opus 复判。上下文加长到前后 70 字，判字说明加了把握刻度。先在金标上校准：史記人裁 30 格，把握≥0.9 的 28 格全对；殿本随机 52 格，把握≥0.9 的 43/44 对。然后判两次（只看文字／加看图），两次一致且把握都≥0.9 的定下来，共 140 格。剩下 75 格再做一次图文合看，满足下面三条的再定 39 格：
  - 三次判里至少两次是同一个字、把握≥0.9；
  - 没有任何一次以把握≥0.85 判成别的字；
  - 跟 Sonnet 两判一致的结果不冲突。
  - 这一轮定下的行 `version: v1.1`，`by` 里写明是 opus 两判还是三判，三次判的结果都存在 `opus` 字段。
- 合计 331 格定下 295 格，剩 36 格（`status=pending_human`，`route` 写去向）：
  - `wenyi_human` 24 格（全唐文 9 出人裁页，史記／朱楓林集 15 在网站待审）；
  - `misread` 8 格（机器认错，实为组外字，如 永、淶，或 4b 格认同机器字但把握不够）；
  - `variant` 3 格（𥳑／簡）；
  - `blank` 1 格。
- **v1.3（同日，Sheldon 人裁＋己已巳改多数票）**：在全唐文复核页上，Sheldon 对文意格点了 4 格：日曰／日目 3 格认 AI 判的「日」，以 `src=human` 并入 riyue、rimu 的 `items.jsonl`。他说「己已巳我也不会判」，所以剩下的己已巳 10 格（全唐文 6、史記 3、朱楓林集 1）不再交人，按 Sonnet 2 判＋Opus 3 判的多数票定字，`status=llm_lowconf`，票数存在 `vote` 字段；**这些格不进金标评测**。他在页上点过「已」的 031:138:1:6 也按这条处理，人裁记录留在 `human_click`，不当人裁用。今后己已巳一律不出人工页。
- **v1.4（2026-12-01，组外答案改 misread）**：朱楓林集 4 格（u2916 jisi「決」，u3714「沐」、u7253「𣱵」、u13667「求」，weimo）原记 `active`，但 AI 读出的字不在本组：是机器把别的字读进了本组，不是文意判字。改 `status=pending_human`、`route=misread`、`char` 置空，AI 读的字留在 `ai_suggest`，按普通待审。CV4 核文意缓存读口时指出。llm 定字因此由 295 降为 291。
- riyue ai v1.1（2026-11-30）：原 11 格待人确认的，改由 claude-fable-5-2 带 60 字上下文重判，全部有字（conf≥0.93），`ai.jsonl` 现 45 格全为 `status=active`（曰 27／日 18）；仍是 ai 判（label_origin=ai），不是人裁。
- **v1.5（2026-12-01，jisi／riyue 史記 30 格补锚）**：`jisi/items.jsonl` 15 格、`riyue/items.jsonl` 史記 15 格原先只有 `u`，按 book-text 现行 char／cord（rev 5ae404c0，char.json 0.1.3）补 `anchor`：`u`、`page`、`bbox_xywh`（cord 格框，页图像素，左上角原点 x,y,w,h）、`page_image_sha256`、`page_image_size`、`cell_key_at_labeling`、`text_char`（现行文本那格的字）。30 格的 u 都找得到、格号与标注时相同、文本字＝金标字；`char` 一个没改。脚本 `scripts/anchor_cv3_jisi_riyue.py`（做法同 near-form-guard v1，#239）。注意这 30 行的锚是 book-text 口径，与本目录其他行的 `content_sha`＋`raw_page_px@top-right` 口径不同，字段名不同以免混用。
## 殿本 06 官宫 guan v2（CV4，Sheldon 人裁，2026-11-30 点完、12-01 入）
- `guan/items.jsonl` 追加 48 行（`version=v2`，`split=test`）；与 v1 已有的 06 册 7 格同格不重复。合计 06 册 55 格：官 38、宫 5（宮宫同字记宫）、其他字（对照）12。**全部 55 格 Sheldon 逐格点过**（官 38 + 宫 5 + 其他 12，见 `source-vol06-1130/verdicts.jsonl`，时刻 `t`），没有一格改判机器定字：机器官 38／宫 5 全对，12 个「3a 前三含官宫但机器没定成官宫」的对照格全是别的字。
- 来源页：CV4 按 review-artifact 壳自建（`source-vol06-1130/build_page.py`），按机器定字聚类，只看刻形；候选＝殿本 06 册 main 包（`cv0.7.116-c23-g24-m3-rename`）seed_admit 定字或 align_ref 参校字是官／宫／宮的 43 格，加 12 格对照。`cards.jsonl` 是建页时冻结的候选（机器定字、通道、3a 前五、页图 sha、bbox）。
- 挂不随切分变的键：`u`（字格身份账 feedback/uid，取每页最后一条）、`anchor.page`、`anchor.content_sha`（页图 sha256）、`anchor.bbox`（`raw_page_px@top-right`，x 从页右边量）；`cell_at_cut` 只记当时是哪一格。
- 局限：宫只有 5 格（成员 <10），按准入下限只作回归门、不报准确率；对照格 `char=其他` 不知道具体是什么字。构建脚本 `scripts/build_cv4_guan_vol06_1130.py`。
- **数字怎么对上（55 / 48 / 43）**：
  | 数 | 含义 | 构成 |
  |---|---|---|
  | 55 | 本次标注页的格数（Sheldon 全点） | 官 38＋宫 5＋其他字对照 12 |
  | 7 | 其中已在 v1.1 金标里的 06 册格（不重复写） | 官 4（06:12:3:20、06:87:8:7、06:47:3:3、06:42:1:20）＋宫 3（06:59:4:8、06:63:6:18、06:71:5:11） |
  | 48 | `items.jsonl` 新追加的 v2 行＝55−7 | 官 34（38−4）＋宫 2（5−3）＋对照 12 |
  | 43 | `dianben-gold.jsonl` 回归例＝官宫格 | 官 38＋宫 5（含那 7 格，所以比 48 多 7 个官宫、少 12 个对照）；对照格是「别的字」，不进「放行必须等于金标」类 |
  即：43＝55−12（去掉对照）；48＝55−7（去掉与 v1 重复）；两数不互推。06 册金标合计 55 行（v1.1 的 7＋v2 的 48）。
- 同批回归例 `decide-bench/gate-cases/dianben-gold.jsonl`（43 格，category=`wrong_admit_gold`），接 cv `decide-guards`（`guji bench run decide-guards --book 96mid1ogzk --vol 06`）：放行了就必须等于金标字。06 册现役包（cv0.7.116）判 43/43 过，放错 0。

## 全唐文 jionghui 迥迴、diaojun 釣鈞（CV3 near_pair 标注页，Sheldon 人裁，2026-12-01 入，v1）
- 来源：Q4 组内判别器在 nearform-qtw 上与 gold 不一致的 18 格（不是随机抽样，`stratum_weight` 空，不能估总体）。
- `jionghui/items.jsonl` 14 格：Sheldon 全部点「都不是」并填 **𮞉**（迴 的异体，辶＋囬）。即这批格既不是 迥 也不是标准形 迴，迥迴 这一对在全唐文要按三种刻形（迥／迴／𮞉）看；018:140:3:16 现行文本作 迥，人看是 𮞉。
- `diaojun/items.jsonl` 4 格：全部 鈞（与 nearform gold 一致，判别器错）；002:74:6:11、002:176:7:5 现行文本作 釣，人看是 鈞。
- 每行带 `u`（book-text 现行 char.json）、`anchor`（页图 sha256＋格框）、`verdict`（页上点的键）、`silver`（nearform gold）。原始点选在各组 `source-1201/decisions.json`，生成脚本 `scripts/build_cv3_jionghui_diaojun_1201.py`。
- **2026-12-01 补**：jionghui 14 格全部改 `status: recheck`，**暂不可当金标**。原因：标注页上待审格图是 nearform 64px 归一图放大的低清图，「迴」示例排里混有 𮞉 形；同日 Sheldon 看字形库高清刻例，「迴」20 例只认 2 例是 𮞉。等高清图复核后再定。
- **2026-12-01 高清复核（v2）**：Sheldon 在原图像素裁图页（`jionghui/recheck-crops-1201/`）逐格复核，14 格全部仍判 **𮞉**，与低清页一致；`status` 回 `active`、`version: v2`，原判存 `char_v1`，点选原样 `source-1201/decisions-recheck.json`。可当金标。

## guan 官宫 v3：殿本快速确认页 26 格难例（ZM 页，Sheldon 人裁 2026-11-26，CV3 2026-12-01 入）
- `guan/items.jsonl` 加 26 行（`tag: zm-quickpage-1126`、`version: v3`，原 95 行一个没改）：殿本 21–98 册，宫 23、官 3，挂 `u`；
  `anchor` 是页图 sha256＋页图像素框（`page_px@top-left`、`bbox_xywh`），字块图在 `guan/source-zm-quickpage-1126/char_patch/`。
- 来历：Sheldon 11-26 在 ZM 的快速确认页逐格点的，当时写成了裁定（批 llm-ctx-20261126-ZM-gongguan-user，model=user-quick-page）；
  12-01 ZM 按人裁补写 confirm（批 zm-human-gongguan-20261201）。
- **难例样本，不是随机抽样**：25/26 格人点的字与当时机器字不同（整理本作「官」、刻形是「宫」为主）。可量判法在难例上的准确率，
  不能拿来估总体放错率。`split` 留空，暂不进 3b bench 的 test 计数与校准准入格数；要用时按 `tag` 取。
- 宫官模型（cv `models/glyph_near_gong`，near:cnn_small:gong，按册留出折）在这 26 格上首位 26/26 与人裁一致，
  p≥0.99 的 7 格全对；打分见 `guan/source-zm-quickpage-1126/gong模型打分-CV3-1201.json`。
- 6 格 book-text 现字与人裁不同（80、82、86、93、94、98 册各 1）：放错的 3 格通道是 rare_ref、witness3、group_flow（文意规则），
  另 3 格是 group_flow_disagree 降级后未放行；都发生在没接宫官模型的 cv0.7.116 产物上。
- 生成：`python3 scripts/build_cv3_guan_quickpage_1201.py`。
## 全唐文 kou 寇𡨥（形近字线，Sheldon 11-27 人裁，2026-12-03 入，v1）
- `kou/items.jsonl` 460 格（𡨥 401、寇 59），`src=human`，带 `u`、`fold`（册号%5）、`split`（折 0、1＝test：寇 37／𡨥 149；折 2–4＝dev）。冠、他类不是人确认，不入。逐折格数与局限见 `kou/README.md`（寇在折 2、3、4 只有 7、6、9，逐折 test 做不到 ≥10）。

## 全唐文 qiangan 千干（Sheldon 盲标，2026-12-06 入，v1）
- `qiangan/items.jsonl` 29 格（千 19、干 9、看不清 1），`src=human`，页上不显示 AI 字；q13 本人更正为干。`split` 留空（<30 格）。说明见 `qiangan/README.md`。
