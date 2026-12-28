# decide-bench：第四步「定字」评测集

第四步定字＝cv 大步 `decide`：4a 整理本对位 `align_ref`、4b 上下文 `context_decide`、4c 放行 `seed_admit`（负责：CV4）。
三层设计（Sheldon 2026-11-23 定）：

| 层 | 目录 | 内容 |
|---|---|---|
| 小型 | [small/](small) | 几千格，固定输入输出，金标 100% 对 |
| 大型 | [large/](large) | 几册冻结现数据，标注可稍错，定期更新 |
| 动态 | （不进本仓，脚本 `dyn.py`） | 随时取各册现行 main 包跑，金标沿用 small＋large |
| 新册 | [qtw-new/](qtw-new) | 全唐文 031、046（cv 0.9.4 新册）的人裁金标，起步 100 格，见其 README |
| 脉经 | [maijing/](maijing) | 脉经第 1 册测试集 1,520 格（从 book-human 人裁冻结，不新标）；decide／decide-gate／decide-groups 对脉经缺省用它，见其 README |
| 三史 | [sanshi-gold-1222/](sanshi-gold-1222) | 三国志、汉书、后汉书放行字抽样金标，各 104 格共 312 格（Sheldon 快审页＋详细页人裁，1.0.0，12-22）；见其 README，含锚定偏差说明 |

**v0.2.2（2026-12-28，CV4）**：原殿本三个 `…-ren1-negfix` 冻结包（small `01` `cv0.7.90-c19-g24-m2-r16-v0790-ren1-negfix`、large `02` `cv0.7.70-c19-g24-m2-r14var-a2-ren1-negfix`、`04` `cv0.7.70-c23-g24-m2-r14var-ren1-negfix`）已不在 R2 `main`/`exp`，导致 `decide` bench（`#32246`/`#32340`）拉包失败；换钉到 R2 `main-ptr` 现役包（`01`/`02` `cv0.7.116-c21-g24-m2-rename-negfix`、`04` `cv0.7.116-c25-g24-m2-rename-negfix`）。金标与 items 不变，需重标基线。

**v0.2.1（2026-12-10，CV4）**：殿本冻结包（small 01；large 02、04）换成补改负槽格号前缀的 `…-ren1-negfix`（`vol0N:…:-N`→`0N:…:-N`，只改格号不重跑，内容同原冻结包；ZM 12-10 同意）。原因：老冻结包 u9384（01:56:8:-1）这类负槽格接不上身份账，bench 被可信门判不可信。金标与 items 不变；殿本三册 digest 变，要重标基线。

## small（v0.2.0，9,422 格）

| 书 | 册 | 格 | 其中抽审 |
|---|---|---|---|
| 史記 | 03 | 2,951 | 28＋56 |
| 全唐文 | 004 | 5,357 | 113＋24 |
| 殿本（四库总目） | vol01 | 1,114 | 82＋19 |

- **金标来源**：人在网页／artifact 上的定字裁决（D1 `events`，kind=confirm、actor=user、step=seed_admit），只收与参校本一致、明确推翻参校本、或 dataset 已有的格。
- **锚定**：`anchor.bbox` 是原图框（raw_page_px@top-right）。评测时按框找现行切分里 IoU 最大的格（≥0.5，次格 <0.2），不按格号。`key_at_freeze` 只供参考。
- **抽审**：按放行／拦住规则分层，算法与人裁不一致的全上页，Sheldon 用 guji-manager gold_sample 审了 223 格（改字 50 格）。
- **规则补例**（v0.2.0）：金标里不到 8 例的 19 条放行／拦住规则，从算法结果随机补到 8 例，Sheldon 抽审 102 格（改字 20、看不清 3 不收），`stratum=规则补例`。
- **书级改字**（Sheldon 11-23）：全唐文 內絕勳虛茲 一律作 内絶勲虚兹。抽审还显示全唐文的 愼、荆、淸、宫、隷 等也是刻形，旧人裁写成了通行字。
- **判对**：己已巳、日曰组内任一字算对；放行字与金标只差异体选形，单独记为「放成异体」，不算错字。异体对认 cv `variants` 图，外加 cv `config/hanzi/core/edges.tsv` 里 relation=variant 的对（變／𬽠、策／䇿 不在 variants 图里，11-23 复核时补）。
- **放成异体都经人看过**：算法字与金标不同的格全部上过抽审页，金标字是 Sheldon 按刻形定的。

`report.json` 是冻结时的基线：cv dev（v0.9.0 前）关人裁重跑，按书×规则×结果计数。基线合计（v0.2.0）：

| 书 | 放对 | 放错字 | 放成异体 | 拦住·首选对 | 拦住·首选错 |
|---|---|---|---|---|---|
| 史記 | 2,922 | 0 | 14 | 3 | 12 |
| 全唐文 | 5,326 | 0 | 21 | 9 | 1 |
| 殿本 | 958 | **1**（vol01:88:6:9b 管→總，match_solo） | 19 | 20 | 116（含 77 格人裁排除名单带入，非算法） |

## large（v0.2.0，11,355 格）

| 书 | 册 | 金标来源 |
|---|---|---|
| 史記 | 01、02 | 整册人裁，按 cv 绑定表绑到快照 |
| 全唐文 | 005、008 | 同上 |
| 殿本（四库总目） | vol02、vol04 | 冻结包里已落到格上的人裁（旧事件多因换图绑不上：vol02 8,430 条只绑上 161） |
| 脉经 | 01 | 冻结包里已落到格上的人裁 1,482 格（脉经人裁不存字框；只有 01 有 main 包） |

- **金标**：整册全部有字人裁，不逐格审，允许少量错。`stratum` 记来源与和参校本的关系。
- **复核**：基线放错字 27 格全部给 Sheldon 看过（11-24）：14 格改金标（史記私用码 U+EF6E 是 Unicode 未收字，最像「揚」，按揚算），1 格看不清移出，12 格确认是算法错。
- **放行抽查**：从算法放行、又没有人裁的格里每册随机抽 30 格（共 180），char_grid 页上 Sheldon 没点出放错的格（框带边框墨迹不算错）。0/180，放行错率 95% 上限约 1.7%。

基线（cv dev 73133d89 关人裁重跑）：

| 书 | 放对 | 放错字 | 放成异体 | 拦住·首选对 | 拦住·首选错 | 放行率 |
|---|---|---|---|---|---|---|
| 史記 | 4,640 | 0 | 10 | 10 | 33 | 99.1% |
| 全唐文 | 2,788 | 0 | 27 | 32 | 3 | 98.8% |
| 殿本 | 2,181 | **12** | 35 | 53 | 49 | 95.6% |
| 脉经 | 1,220 | **21** | 21 | 190 | 30 | 85.2% |

殿本 12 格放错字：note_lexicon 把 𨽾 放成 𨽻 6 格；match_solo 撫→廵、鶴→號、一→二 等 3 格；ref_lib 髣→髴、災→𠮓 2 格；match_ref 徙→徒 1 格。

脉经 01（v0.2.0 加，基线用拆步前 cv 73133d89）放错字 22 格经 Sheldon 复核：改金标 1（埶→熱），21 格确认算法错。其中 15 格在第 11、12 页（多是 context 通道，放的字像是参校本对位错开），其余是 match_solo、match_ref 形近或对位错开（24:11:13 千→干、29:4 一列整体错位、54:4:11 冐→胃）。

跑法同 small，`--shard <本仓>/decide-bench/large`。

## 怎么跑（一键跑分）

脚本在 cv 仓 `open_guji_cv/eval/decide_bench/`（跟版本走，2026-11-28 从 ai-team 搬入）：`run`（取快照、跑第四步、打分）、`score`（只打分）、`dyn`（动态层）、`gate_bench`（decide_gate）。用法 `python -m open_guji_cv.eval.decide_bench.run`。

```bash
# 现行代码对上次结果，出翻转清单
python -m open_guji_cv.eval.decide_bench.run --shard <本仓>/decide-bench/small \
  --ws 988g3f0wsu=<史記工作区> --ws 995ejelvk0=<全唐文工作区> --ws siku-zongmu=<殿本工作区> \
  --work <工作目录> --name <名字> --against <上次的 <名字>-A.jsonl>
# 改参数：A（现行）与 B（A＋参数）都跑，B 对 A 出翻转清单
python -m open_guji_cv.eval.decide_bench.run … --params '{"seed_admit": {"某参数": 值}}'
```

- 快照按 `small/bench.yaml` 的包标签从 R2 取（`guji products pack fetch --label`），取回核 digest。只重跑第四步（align_ref→context_decide→seed_admit），关人裁，不在线问 AI（只读裁定缓存）。
- 输出：按书一行（放对／放成异体／放错字／拦住·首选对／拦住·首选错、放行率、人审首选对率），`wrong_admit` 必须为 0；`--against` 时列翻转格（好转／变坏／其它）并写 `*-flips.tsv`。
- 只打分（已有产物）：`python -m open_guji_cv.eval.decide_bench.score --items small/items.jsonl --run 03=<产物根/03> … --out r.jsonl [--against 上次.jsonl]`。
- 耗时（4 核、装 torch）：史記 03 约 6 分钟，全唐文 004、殿本 vol01 各几分钟。

### 冻结包与 11-25 切字拆步（必读）

cv 11-25 起把切字拆成五小步（#1869），字块图要从新产物 `column_bands` 再生。冻结包都早于这次拆分，**缺 `column_bands`，最新 cv 再生不出字块**。
所以 `run.py`／`dyn.py` 都用评测目录自己的字块缓存（`GUJI_CACHE_DIR=<工作目录>/cache`，不和工作区日常缓存混：缓存键只按格号，混用会互相覆盖）；
缓存里没有某册字块时，加 `--warm-cv <拆步前的 cv 检出>`（如 `git worktree add ../cv-73133d8 73133d89`，models/ 软链过去），先用旧代码跑一遍补字块，再用现行代码跑第四步。

## 动态层（dyn.py）

```bash
python -m open_guji_cv.eval.decide_bench.dyn --shard <本仓>/decide-bench/small --shard <本仓>/decide-bench/large \
  --ws …（同上） --work <目录> --name <名字> --warm-cv <拆步前的 cv 检出> [--books 03,005] [--against 上次.jsonl]
```

- 每册取**现在标 main 的包**（不带 `--label`），关人裁重跑第四步；切分可能变了，金标按原图框 IoU 对现行格（`score --rebind`，对不上记「缺格」）。
- 册号跨书重名（史記 01／脉经 01）：快照、缓存、打分都按 `工作区id/册` 区分。
- 逐册跑完就打分、删快照和缓存（每册几百 MB），只留 `keep/<ws>-<册>/` 的 seed_admit 与 row_segment；断点续跑。用了哪些包记在 `<名字>-packs.json`。
- 各书 main 包是各书钉的 cv 线（如史記 0.7.x），也缺 `column_bands`，同样要 `--warm-cv`。

### 动态层首跑（2026-11-26，cv dev 9e43f4f1，各册当天 main 包）

| 书 | 册 | 放对 | 放成异体 | 放错字 | 拦住·首选对 | 拦住·首选错 | 缺格 | 放行率 |
|---|---|---|---|---|---|---|---|---|
| 史記 | 01、02、03 | 7,592 | 33 | 1 | 11 | 6 | 1 | 99.8% |
| 全唐文 | 004、005、008 | 8,039 | 50 | 0 | 40 | 4 | 74 | 98.6% |
| 殿本 | vol01、vol02、vol04 | 3,139 | 53 | 11 | 71 | 169 | 1 | 93.0% |
| 脉经 | 01 | 1,220 | 24 | 23 | 187 | 28 | 0 | 85.5% |

- 史記唯一的放错字是 02:104:8:19b（作→澤），正是 SJ 查出的「库例图没随重切分更新」那两格之一。
- 全唐文缺格 74 格：004 p162、005 p178/p190、008 p69 四页 seed_admit 报 `TypeError: '>=' not supported between instances of 'str' and 'int'`，整页没出结果（拆步前后的代码都一样报）。
- 殿本、脉经的放错字与大型层冻结基线相同（见上），算法还没改。
- 同一天用最新 dev 从零跑小型层（含 `--warm-cv` 补字块）：三册无整页失败；对 11-23 基线翻转 9 格（史記变坏 4、好转 2、其它 1，殿本变坏 2），殿本仍是 vol01:88:6:9b 一格放错字。

### 备工作区（每书一次）
空目录写 `workspace.yaml`（`id: <工作区 id>`）和 `.central.json`（`{"ws": "<id>", "branch": "main"}`），然后：
`guji db pull -w . --exclude run`（设 `GUJI_DATA_HOME`）→ 拷书仓 `code/` 进来 → `guji model fetch -w .`（全唐文再跑一次不带 `-w` 的）→
`guji glyph-db pin-build -w . --pin <册 yaml 的钉版号>` → `guji source pull <册> -w .`。要装 torch，否则文意 L2 静默弃权。
cv 是 dev 版、册钉旧语料时设 `GUJI_CORPUS_DRIFT=warn`（run.py 已设）。

### 已知限制
- 册配置、模型、字形库、裁定缓存取工作区现行（钉版的照钉版），没有整包冻结；这些变了，基线要重跑一次再比。
- 第四步不改切分，金标按冻结格号（`anchor.key_at_freeze`）对格；切分改了要按 `anchor.bbox` 重绑。

## cell-state（4c 格况，v0.1.0 起步）

见 [cell-state/README.md](cell-state/README.md)：按书分子目录（史記、全唐文、殿本），char 9,422 格＋non_char 38 格，护栏是漏字为 0；seal／occluded／seg_bad 金标待补。

## context-rank（4b 排序首选，v0.1.0）

见 [context-rank/README.md](context-rank/README.md)：史記三册 1,639 格（人裁抽样，分层带权重），指标 `b4_rank_top1`；bench id `decide-rank`。

- `ref-gap/`：全唐文 ref_gap 已有人裁 241 格（GM3，12-06，v1），回测字形库首位放行；见其 README。
- `jys-cross49/`：己已巳跨书人裁 49 格（史記 20、殿本 24、脉经 5；GM3，12-06，v1.0.0），量文意多数票放错率；3 类人裁来源与 AI 票数都在 items 里，见其 README。
