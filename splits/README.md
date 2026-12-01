# splits：训练评测隔离清单

`testset.yaml` 是 CV2（切字）、CV3（识字）共用的一份清单，Sheldon 2026-11-30 同意按册留出。

## 规矩
- **test**：不进任何模型的训练、校准、调参，不拿来看图挑规则；识字评测时也不进字形库（bench 备库时把这些册的刻例去掉）。
- **dev**：调参、拟校准表、看错例。
- 没列出的册都是 **train**。
- 条目是整册，或「册＋页」（`pages: [页号…]`）。册数少的书（脉经）按页排除。
- **`testset.yaml` 是生成物**（12-01 起）：权威是 `testsets/<书>/pages.yaml`，改页单后跑 `python testsets/gen.py testset`，`gen.py check` 守着；不手改。
- 已经被别的 bench 当测试用的册也登记为 test（`glyph-near/bench3b` 的 test 册、`decide-bench` 的冻结册），免得一条线的调参册是另一条线的测试册。
- 格级、字级的留出继续有效：`glyph-match/train_exclude/<书>.cells.txt`（人裁分片与对抗集的格）、`<书>.held_chars.txt`（对抗集留出字）。

## 怎么读
```python
import sys; sys.path.insert(0, "<dataset>/scripts")
from testset import load, is_test, split_of, vols, test_pages
ts = load()
is_test(ts, "988g3f0wsu", "42")            # True
split_of(ts, "995ejelvk0", "014")          # 'dev'
vols(ts, "988g3f0wsu", "test")             # ['42', '05', '03']
test_pages(ts, "99k3i35yww")               # {'1': {5, 6, 9, …}}
```
册号按数值比（`042`＝`42`）。命令行：`python scripts/testset.py [书id [册[:页]]]`。

## 训练时怎么用
- 训练脚本读这份清单，缺省排除 test；模型来源登记（cv `config/model-provenance.json`）写上训练时的 `testset.yaml` 版本号和是否排除。
- 2026-11-30 以前训的模型没按册留出（只按格排除了评测分片），登记里如实标注，分数旁注明。

## 改这份清单
加册、换册在 `testset.yaml` 改并把 `version` 加一，PR 里写理由，通知 CV2 与 CV3（各自线程会重出基线）。把已是 train 的册改成 test 之前，先查有没有现役模型用它训过，有就在登记里标出来。

## 字金标（cut-bench 旁挂）
实页端到端识字 bench（`read-3a-page`）用的字金标在 `char-segmentation/cut-bench/<书>/chars.jsonl`，由 `scripts/build_cut_bench_chars.py` 生成，说明见该脚本头与 cut-bench README「字金标」一节。
