# decide-bench/qtw-new：全唐文新册（031、046）定字评测集 v0.1.0（2026-11-30，CV4）

全唐文 031 起是 cv 0.9.4 的新册（001–030 与 small／large 的 004、005、008 是旧册），此前定字 bench 没有新册金标。本分片是起步版：**只收已有人裁，没新增标注**。

| 册 | 评测格（active） | 其中事件人裁 | 其中包内人裁 | 待核（review） | 争议（disputed） | 页 |
|---|---|---|---|---|---|---|
| 031 | 13 | 5 | 8（agree_ref 2、no_ref 6） | 0 | 0 | 见下 |
| 046 | 87 | 60 | 27 | 9 | 3 | 见下 |

共 100 格 active、62 页（有金标的页）。`review`（9）＝包内人裁字与参校本不同、没有推翻痕迹，先不评测，等人看；`disputed`（3）＝事件人裁与包内人裁字不同（046:138:9:11 巿／市、046:4:1:1 篋／篚、046:95:9:13 候／𠋫），等人看。

- **冻结输入**：`bench.yaml`，031＝`cv0.9.4-c80-g-a7720e-k13-qtw031-ms5`，046＝`cv0.9.4-c81-g-350dd9-k13-qtw046-ms7-a3`（各册 main 包，R2，digest 核对）。这两个包早于 3b（`glyph_near`）这一步，包里没有它，所以 `from: glyph_near`：从 3b 起重跑到定字收尾。
- **锚定**：`anchor.bbox`＝原图框（`raw_page_px@top-right`，cell_shrink 框），`anchor.page_image_sha256`＝页图 sha256（册包 `_raw_index.json`）；全唐文没有 u 账（`u: null`）。评测按框找现行切分里 IoU 最大的格，不按格号。
- **跑法**：`guji bench run decide --book 995ejelvk0 --arg set=qtw-new [--arg d4=compare]`（cv `eval/benches/decide.py`；只跑有金标的页，页内整页照跑）。`d4_3b_config.json`＝d4=compare 用的 3b 方法配法（全唐文中心库册配置里没挂 3b 方法，不给就两边都是本地现算、对照无意义）；模型在数据目录 `config/groups/`，工作区根下也要有一份。
- **基线（11-30，cv dev a12664f 本机，关人裁）**：放对 99、放成异体 0、放错字 **0**、拦住·首选对 1、放行率 0.99、缺格 0；4c 漏字 0。d4=compare（配 3b）：现役读 3b 与参照本地现算逐格差异 0／56,131 格，方法格 148/157 读 3b，本地现算 9（都是 3b 没触发），版本不符、无产物、模型缺 0。
- **局限**：金标只有 100 格，且 98% 是参校本一致的格，对放行错率没统计力；要量放行错率得补放行格的人抽查（待标，见 ai-team `domain/CV/A24/decide-bench/qtw-新册补标方案-2026-11-30.md`）。
- 构建：`decide-bench/tools/build_qtw_new.py`。
