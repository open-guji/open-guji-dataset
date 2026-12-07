# testsets —— 各书共用测试页表

每套书一份 `testsets/<书短名>/pages.yaml`，是「哪些页是测试页」的**唯一权威**（跨板块接口对齐 2026-11-30 第六节、第十三节；格式由 CV0 定，CV2 维护生成脚本）。各步金标仍放各自分片，靠同一份页表和页图 sha256 绑在一起。

## 格式

```yaml
book: 史記（文淵閣写本）
book_id: 988g3f0wsu
version: 1.0.0              # 改页单就升版本
volumes:                    # 整册留出
  test: [{vol, why}]        # 不进训练、校准、调参
  tune: [{vol, why}]        # 调参用（旧名 dev）
  blind: []
  holdout: {vols: [], pages: []}
pages:                      # 一页一行
  - {vol, page, tier, split, added_by, why, page_image_sha256, gold: [分片名…]}
```

- `tier`：页的来路。`random` 随机整页（估真实准确率）、`hard` 难例、`regress` 出过错的回归页。
- `split`：留出用途，`test`／`tune`／`blind`。主指标按 `split=test` 且 `tier≠regress` 算，regress 单列报。
- `gold`：这页在哪些分片里有金标（cut-bench、cut-frame、cut-lattice、cut-foreign、shrink-ink、band-ink、shiji-seg-fix-1130 …）。
- `cut_split: none`：这页在 cut-bench 里只冻结、不计 2d 分（只有 silver 草稿，供 cut-frame 用）。
- `pages_sha` 只按 `vol、page、tier、split` 四个字段算（算法以 cv `open_guji_cv/eval/testset.py` 为准），改 `why`、`gold`、补页图 sha 不算改页单。
- 格级／字级留出目录写在 `_common.yaml` 的 `also_exclude`。

## 改页单的步骤

1. 只改 `testsets/<书>/pages.yaml`，升 `version`。新册第一次进 cut-bench 时，先在 `char-segmentation/cut-bench/<书>/bench.json` 的 `vols` 里补这册的 `source`／`pack`（册信息不是页单，留在 bench.json）。
2. `python testsets/gen.py bench` 重出各书 cut-bench `bench.json` 的 `vols.pages`、`splits`、`pages_ref`、`pages_sha`；`python testsets/gen.py testset` 重出 `splits/testset.yaml`。**这两样是生成物，不手改。**
3. `python testsets/gen.py check` 过了再提 PR（入库的生成物与再生成结果不一致会退出 1）。
4. 页单变了，相关 bench 的基线要请 GM2 重标。

## 现状（2026-12-01）

| 书 | 页 | random | hard | regress | 备注 |
|---|---|---|---|---|---|
| shiji 史記 | 45 | 15 | 25 | 5 | regress＝shiji-seg-fix-1130 的 5 列所在页（30:2、37:25、37:86、37:181、42:121），不在 cut-bench |
| qtw 全唐文 | 64 | 18 | 46 | 0 | 053 册 40 页＋11-30 新增 031–058 共 11 册 24 页难例 |
| dianben 殿本 | 40 | 27 | 13 | 0 | |
| maijing 脉经 | 114 | 12 | 102 | 0 | 册 1 的 59 页＋册 2 难例 55 页（pages.yaml 1.1.0）；按页留出（册数少） |
| hanshu 汉书 | 47 | 20 | 27 | 0 | 其中 17 页 `cut_split: none` |
| mbj 朱楓林集 | 55 | 6 | 49 | 0 | 其中 39 页 `cut_split: none` |

没做的：朱楓林集的 regress 清单还没有带页图 sha 的金标分片，没进表；各书 `blind`、`holdout` 还是空的。

## 按步冻结包（`<书>/frozen/after-<layout|cut|read>/<指纹前 12 位>.json`）

各 bench 从同一份上游产物起跑用的冻结包。**这里只放索引，包体在 R2，按内容寻址**（CV0 2026-12-01 定；格式与指纹算法见 cv `doc/参考/跨板块接口.md` 第六节）。

- 一份索引对应一个包：manifest（每页的页图 sha、各 Step 的指纹、`partial_steps`）加 `pack{sha256, bytes}`。同一本书各册参数不同，就有多份索引。
- 生成：cv `python -m open_guji_cv.eval.frozen_pack build --book <书> --stage <layout|cut> --pages-yaml testsets/<书>/pages.yaml --pack <册>=<产物包> … --out <目录>`，把出来的 `.json` 拷到这里，`.tar.zst` 按 sha256 经 guji-data 的内容寻址上传口传。产物取各册现行生产包，不重跑。
- 读：cv `frozen_pack.fetch(索引, 目录)`；核缺页 `testset.check_frozen(pages, 本目录)`。
- 改了 pages.yaml 的页单，或册的生产包换了，要重打并换索引（旧索引删掉）。第一、二步后的包 CV2 出，第三步后的包 CV3 出。

脉经册 3–6（2026-12-07，GM2）：after-layout 已冻结（cv0.10.36-c3-g1-k2-v01036，30 页，单份索引 a85965e76544，pages_ref testsets/maijing/pages.yaml@1.2.0）；after-cut 冻自 MJ 整册包 cv0.10.36-c3-g1-k2-v01036-final（含全部本机钉，钉子 12-07 已入中心库 manual-cells rev 2197916（册 3–6 共 52 条），与包内钉一致；钉页只跑到 cell_shrink，仅供 cut 类 bench）。

现有（2026-12-01，CV2）：六本书的 after-layout 与 after-cut 都有——脉经 114 页、史記 45 页、全唐文 64 页、汉书 47 页、朱楓林集 55 页、殿本 40 页。史記 42 册是 cv 0.7 的老包，`column_band` 等四步只有 1 页有，记在 `partial_steps`（bench 对没有的页记 skipped）。殿本 01 册的包是 cv 0.7.116 的，整包没有 `column_band`／`column_end`／`column_geometry`／`cut_gate` 这几步（索引 `steps` 里就没有它们）。
