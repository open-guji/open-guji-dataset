# 全唐文部首第一层拆分：看图标注（research，不计分）

- 来源：CV3「部首识别与 IDS 第一层拆分」研究（ai-team `domain/CV/CV3/部首第一层拆分-2026-11-30/`）。全唐文（995ejelvk0）字形库留出册（册号 mod 5 = 0）里模型有无判对的格，20 个部首各 10 格，组内按掩码形状聚类取代表。
- 被标的东西：模型 `c20n_qtw` 的概率图经折线分界（`polyline.py`）得到的「部首／其余」拆分，折线点在 `lines`（64px 归一字图坐标）。
- 标注人：Sheldon；日期：2026-11-30（PST）；页面 https://claude.ai/artifact/K6N2PPsyXZ9DRoofSCQGy2 第二版。
- 条数：200。通看只点有问题的：`verdict=bad` 16 条，其余 `ok_unmarked`（没点算对）。
- 键：`instance_id` 是字形库实例 id（`v2:册:页:列:格`），不是字格永久编号 u；要对到 u 需另行换算。
- 用途：研究用，`status=research`，`label_origin=human`，不进任何计分分片。`stratum_weight` 是该簇占本部首格数的比例，`rad_n` 是本部首格数，可估总体。
- 注意：按 12-01 口径 v1.3，巷、葬、摩、麾、鹿 的部首标签本身算口径不清，统计时宜剔除。
- 页尾的「看完了」没有被点；标注人在线程里说「标好了」（2026-11-30 17:18 PST），据此把没点的 184 格记为 `ok_unmarked`。本页不是带「本页没问题」的页型，没有 page_ok 记录。
- 184 格 `ok_unmarked` 的依据：Sheldon 2026-12-01 03:38 UTC 经 CV0 转达，部首页他看完了，「没标的都算对」。
