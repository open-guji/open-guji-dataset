# char-candidates 更新记录

## 0.2.0（2026-12-22，CV3）
只补来源，不改 expected／label_origin／行数／裁剪图。
- items.jsonl：5,443 行加 `source_events`（有事件号的）或 `batch`（只有批次名的），来自各书字形库 admissions 的 `evidence.event/batch`（甲层）；乙层原有 `source_events` 不动。已撤库、字与库不一致、库里查不到的甲层格不补，按「来源不明」。
- `source_audit.tsv`：逐格来源与档位（档位＝按 GM2 普查批次清单：真人／真人·第③类／模型／模型档·匿名提交／不明；「字未核」＝乙层格库里无实例，只凭事件号）。
- `tools/backfill_source.py`：生成脚本（需先 `guji db pull` 取三书字形库）。
- 共用判定函数 cv `open_guji_cv/eval/gold_origin.py` 读 `batch`／`source_events` 即可。
