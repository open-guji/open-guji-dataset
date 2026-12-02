# human-review/qtw-995ejelvk0-lib v1（全唐文字形库人裁刻例金标）

- **来源**：全唐文字形库（中心库 rev 2024059，12-02）里 `provenance=human` 的全部刻例 10,763 例，涉 105 册：Sheldon 在审页／聚类网格页上点选、人裁事件落库的字（批次分布见 items 的 `batch`；早期 `char-review-*`、`H-r9b-*`、`H-cold-*`，后期 `H-grid-lacixing-1124`、`H-yao-cluster-1127`、`H-variant-cluster-1124`、`H-l2-*` 等）。自动例（65,479）不收。
- **锚**（不挂旧格号）：`anchor` 里 `book`、`u`（字格永久编号）、`page`／`col`／`slot`、`bbox_xywh`（原图像素，左上原点）、`page_image_sha256`／`page_image_size`、`cell_key_at_labeling`。u 与框取自 book-text dev 的 char.json／cord.json。
- **状态**：`active` 10,288（有 u 和框）；`stale` 475（格已不在 book-text 现行切分，或该册没入 book-text），评测跳过。
- **和已有分片的关系**：1,743 例同一格已在 `human-review/qtw-995ejelvk0/v1`（`also_in` 标出），报总数时去重；`char-groups/gold/ci` 等形近字金标另有出处。
- **口径提醒**：字是 Sheldon 看图按**刻形**定的（照刻形口径：嗚/鳴、剌/刺、遙/遥、望/朢 等），所以与 book-text 现字（常按码位归一）可能不同，457 例不同（`note` 里写了现字），不是错。
- **没带图**：字块 PNG 共约 70 MB，没进 git；要图时由 `guji db pull` 后从字形库 `instances.patch_png` 导出，或按 anchor 的页图 sha＋bbox 重裁。
- 重建：`python scripts/build_qtw_lib_human_gold.py --book-text <book-text> --prev human-review/qtw-995ejelvk0/v1/items.jsonl --out human-review/qtw-995ejelvk0-lib/v1`（需 `GUJI_WORKSPACE` 指向全唐文工作区并已 `guji db pull`）。
