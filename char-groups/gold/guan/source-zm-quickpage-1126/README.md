# 殿本宫官 26 格金标（用户 11-26 快速确认页点选，ZM，2026-12-01）

- 来源：批 llm-ctx-20261126-ZM-gongguan-user，用户在快速确认页点的宫官组 26 格，label_origin=human，挂 u（册＋u）。已按人裁补写 confirm（批 zm-human-gongguan-20261201）。
- `26格清单.tsv`：册、u、旧格号、现行格号、所点字、现字、是否一致、页图 sha256、bbox（页图像素，x y w h）、字块图文件名、seed_admit 整条记录（JSON，含 channel、evidence 全部字段：cov、ctx_margin、group、lane、near/cnn、3a 等，CV3 要的 near:cnn_small:gong 的 p、p_src 和 3a 的 verdict／top1／sim 都在 evidence 里）。
- `char_patch/`：26 张字块图，页图按 bbox 裁出（外扩 10%），文件名 册_u.png。
- `6格现字不等于所点.tsv`：现字与用户所点不同的 6 格（80:15:4:13、82:175:6:15、86:135:9:6、93:165:8:3、94:131:8:20、98:177:3:17），含各自 seed_admit。其中 82 是 witness3 通道放了宫（用户点官）；86、80 是 group_flow／rare_ref 放了官（用户点宫）；93、94、98 是 group_flow_disagree 降级后没放行，现字取了官（用户点宫）。
- seed_admit 取自 main 包 cv0.7.116-c38/c39-g24-m3-rename 的 seed_admit/pNNNN.json。
