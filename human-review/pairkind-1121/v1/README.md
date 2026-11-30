# human-review/pairkind-1121 v1（形近字对：同义异体还是纯形近）

- **来源**：GM2（原 A31）11-21 出的审阅页「形近字：异体还是纯形近」（Artifact `7YzXeobC7WUkYDu4kWjChj`），页内存的裁决 11-30 读回，快照在 `source/page-data.json`。审阅页只是收集工具，存档以本目录为准。
- **谁标的**：25 对由 Sheldon 裁（`label_origin: human`，全裁 C）；同页另列 111 对是 A31 按字义自动定的、给用户翻看（`label_origin: ai`），用户没改判。
- **日期**：2026-11-21（每条 `ts` 是页上点按的时间）。
- **规模**：136 对（human 25、ai 111；V 74、C 62），见 `metadata.json`。

## 口径

`expected.pair_kind`：`V`＝同义异体（同一个字的不同写法，意思一样，如 衛/衞），`C`＝纯形近（意思不同、只是长得像，或只是通假，如 土/士）。
人裁的 25 对都是「关系图里只有一家字典（教育部异体字字典或汉语大字典）说是异体」的对，是最难判的一层，`stratum` 里写明。

## 锚

字对本身：`anchor.pair`（两字）与 `anchor.codepoints`。不挂格、不挂册，切分怎么改都成立。

## 谁在用

open-guji-cv `config/dicts/variants.pairkind.tsv`（cv #1781）里来路「人定」的 25 对就是本集 human 部分；那张表是代码用的配置，本集是金标存档。3b 形近字组、4d 字组判异体／纯形近时可拿本集验收。

## 重建

`python scripts/build_gm2_pairkind.py human-review/pairkind-1121/v1`（只读 `source/page-data.json`）。以后再裁，出 v2，不改 v1。
