# cut-frame-train：字与框切分训练标注（split=train，不进评测）

Q7「框线掩膜」研究补的列端真标签（负结果的缺口：列端字碰框难例没有训练标签）。归属 CV2。

- 谁标：Sheldon，2026-12-01 夜，col_check 单格卡，只点「框不对」。
- 页数／格数：朱楓林集册 2 共 100 格（80 页中挑，ok 96／坏 4）；脉经册 2 共 100 格（23 个非测试页，ok 91／坏 9）。
- 挑样：列端字框外沿 20% 里最长横墨线／框宽＋旗标加分，难例 75＋对照 25（stratum tb／ctl）。**人判坏只有 13／200，难例挖掘命中真错的比例低**，不是「难例大多真坏」。
- ok 格 tight＝算法框按 cut-frame 0.5.0 口径收边（ok＝人看了没标错，不是人画框）；坏格 tight 为 null。
- 坐标右上原点；锚 `anchor.page_image_sha256／bbox_xywh`，`u` 未挂（null）。
- 训练前必须再按 `testsets/<书>/pages.yaml` 排除测试页。
- 构建脚本 `build_mk_train.py`（路径写死，原始点击在原 Artifact 库）。
