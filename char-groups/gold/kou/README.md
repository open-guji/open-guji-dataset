# kou 寇 𡨥（全唐文，Sheldon 人裁，v1，2026-12-03 入）

- `items.jsonl` 460 格：𡨥 401、寇 59，全部 `src=human`，是 Sheldon 11-27 聚类页点选的标签（含 12 个弃权格由 Sheldon 看图定为 𡨥；宼并入 𡨥）。其中 35 格的 human 事件 11-27 漏写，12-03 补写（ai-team `domain/CV/QTW/kou-family-1203/H-sheldon-qtw-kou-20261203.jsonl`）。
- 只收人标格。冠 596、「他」类 1054 来自库 same＋整理本一致，**不是人确认**，不进金标，只可作训练或参照（见 ai-team 同目录 `kou_family.spec.json`）。
- 身份：`u`（册内永久格号，`guji_manager.u_stamp.u_map` 查得）＋ `cell`（册:页:列:格）＋ `anchor`（book vol page col slot u）。无页图 sha 与 bbox。
- 划分：`fold`＝册号%5（与 shape_family 分类器的按册留出同口径）。逐折格数：

| fold | 寇 | 𡨥 | split |
|---|---|---|---|
| 0 | 22 | 97 | test |
| 1 | 15 | 52 | test |
| 2 | 7 | 38 | dev |
| 3 | 6 | 102 | dev |
| 4 | 9 | 112 | dev |

- **逐折 test 寇 ≥10 做不到**：折 2、3、4 的寇只有 7、6、9。所以此版把折 0、1 合作 test（寇 37、𡨥 149，都是 Sheldon 点的），折 2–4 作 dev（寇 22、𡨥 252）。寇共 59 格、只分布在 001–003、039–055 的 19 册里。
- 分类器的留出成绩（n=2103、错 0）是分类器自己的成绩，**不是 decide-bench 放错数**。
