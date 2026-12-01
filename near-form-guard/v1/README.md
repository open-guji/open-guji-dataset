# near-form-guard v1（1.0.0）：形近字放行规则基准金标补锚（GM3，2026-12-01）

- **是什么**：N01 形近字放行规则研究的人裁格（库候选与参校字的关系分类 A–E），殿本 1,014、史記 559、全唐文 332，共 1,905 格。cv `guji bench run near-form-admit` 读的仍是上一级目录的 `<书id>/gold.tsv`（原样不动）；本目录是同一批金标的存档版，补了不随切分变的锚。
- **谁标的**：Sheldon 人裁（`label_origin: human`），源表 guji-manager `doc/参考/待审原因/near_form_guard/benchmark/gold_human.tsv`（A24 建，2026-11）。
- **锚**：`anchor.u`（册内永久字格号，键）＋`page`＋`bbox_xywh`（cord 框，页图 canvas 坐标）＋`page_image_sha256`／`page_image_size`；`cell_key_at_labeling` 是当时的页:列:格，只备查。取自 book-text main（`char_json_version` 记当时版本）。
- **核对**：现行 char.json 该格字＝人裁字才记 `active` 并挂 u；对不上记 `stale`（不挂 u，评测跳过），共 58 格：殿本 vol01 40、vol02 6、vol03 2、vol04 2，史記 3，全唐文 5。殿本 vol01 重切过，格号漂了；要救回需按旧框 IoU 做格级对照表（`guji swap` 路径），尚未做。
- **重建**：`python scripts/build_gm3_near_form_guard.py --book-text <book-text 检出>`。
- **版本**：金标不随算法变；补更多格或救回 stale 时升版本并在 `history` 记 why。
