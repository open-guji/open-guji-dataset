# char-candidates 更新记录

## 0.3.0（2026-12-23，CV3）换尺子：殿本甲层去掉不能当逐格金标的格
旧版留在分支 `archive/char-candidates-0.2.0`（tag 推不上去）。行数 7,873→7,440（删 433 行，全在殿本甲层），清单见 `items_removed_0.3.0.tsv`。
- 406 行：殿本字形库（ZM 12-23 两批写完后重拉）admissions 的 `evidence.not_gold=true`（整簇点选、预填接受、未知）。
- 27 行：库里查不到实例号、且查不到可用后继（撤库；或后继字与金标不一致；或后继也已撤）。另 131 行实例号换过（evictions 的 `rekey…->新号`），新号在库、字同、非 not_gold，保留。
- 数变化是**换尺子，不是模型变好**：殿本甲层 3c 首位 76.68%→80.36%（前5 94.02→94.18，前10 95.47→95.71），格数 3,045→2,612（cv v0.12.12，r5 emb-807344bd145b，--part 3c）。
- baseline.json 仍是 0.2.0 的数；新旧两列并存一轮，全套基线（4b、卡片）等整套重跑后再立 0.3.0 基线。乙层、史記、全唐文未动。

## 0.2.0（2026-12-22，CV3）
只补来源，不改 expected／label_origin／行数／裁剪图。
- items.jsonl：5,443 行加 `source_events`（有事件号的）或 `batch`（只有批次名的），来自各书字形库 admissions 的 `evidence.event/batch`（甲层）；乙层原有 `source_events` 不动。已撤库、字与库不一致、库里查不到的甲层格不补，按「来源不明」。
- `source_audit.tsv`：逐格来源与档位（档位＝按 GM2 普查批次清单：真人／真人·第③类／模型／模型档·匿名提交／不明；「字未核」＝乙层格库里无实例，只凭事件号）。
- `tools/backfill_source.py`：生成脚本（需先 `guji db pull` 取三书字形库）。
- 共用判定函数 cv `open_guji_cv/eval/gold_origin.py` 读 `batch`／`source_events` 即可。
