# decide-bench/carve-pair-audit/988g3f0wsu：刻形对放宽规则命中格看图抽样（v0.1.0）

量的是第四步定字（4c 放行 `seed_admit`）里 cv#2149 放宽后的刻形对拦截规则：史記 03／24／34 册现役 main 包里，放行字属 `carve_pairs/史記.tsv` 任一对、通道 match_ref、verdict≠same 的格共 1,066 格（472／361／233）。从中按命中数比例随机抽 **50 格**（03 册 22、24 册 17、34 册 11，seed 1129），由 SJ（Claude）看字块图逐格判放行字对不对。

- 标注者／日期：SJ（Claude 看图），2026-11-29；`label_origin=ai_vision`，**非人工金标**，是银标性质的抽样复核。
- 结果：放行字全对 49 格，存疑 1 格（24 册 u34721，放行「凡」，图为「几」形，`status=uncertain`，评测跳过，已交网站复审）。50 格里确认错 0，错率约 0–2%。
- 取图法：bbox_page 是 column_warp 后坐标，不能裁原图；临时包补 `column_band` 后用 `patch_reader` 取字块图。
- 锚：`u`＋页号＋cord 框＋页图 sha256；`key_at_freeze` 是冻结时格号，仅参考。
- 用途：判断放宽规则是否会误拦／漏拦；不是随机估全册错率的依据（只覆盖命中规则的格）。
