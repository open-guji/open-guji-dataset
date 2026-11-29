# bottom-offset：殿本下版框金标（冻结绝对坐标）

- `frozen_absolute.jsonl`：旧图源（IA 旧图）上的人标，不动。
- `frozen_current.jsonl`：`open-guji-cv/scripts/migrate_old_gold.py` 配准到现行页表图后的坐标（`y_left_abs`／`y_right_abs`，左上原点、现行原图帧）。

## 口径（2026-11-29，CV0 确认，抄 ZM）

金标线 = **内框细线**；该页没有细线时落**粗框条上沿的白缝**（上沿 −4px）。与 cv `pull_inner_line` 的口径一致。

## 11-29 重配（cv1-bottom-gold-regold）

配准后有 42 页的某一端落在粗框条里 5–30px 深处（旧图剪裁不同、配准旋转误差），不合口径。`open-guji-cv/scripts/regold_bottom_border.py`
只改这些端点：端点落在粗框条（≥10 行、行覆盖 ≥0.6）内的，移到条上方 45px 内最靠文字的细线（≤9 行、覆盖 ≥0.30），没有细线就到条上沿 −4；
移动超过 50px 的不动。其余端点逐字不变。改过的页带 `regold`（端、落点种类、位移 px）。人没有逐页复核这 42 页，只抽看了 8 页。
