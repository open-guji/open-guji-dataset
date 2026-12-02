# lib-selfcheck：字形库自检的已裁集（CV3，2026-12-01）

Sheldon 与自动规则对「库里这一刻例标得对不对」的现成裁决，按书一份 `<书id>/adjudicated.tsv`（殿本 siku-zongmu、史記 988g3f0wsu、全唐文 995ejelvk0），共 121 条，来自 11-28 库内错标审阅页（relabel 92、撤库重审 12、撤库保留字 17），已推库并被各书消费。
列：书、册、格（页:列:格号）、图 sha256 前 16 位（列名「图sha256前16」，刻例字图 PNG 字节的哈希，**按图认，不按格号**：册重切、改名后格号会变）、原标、裁决、改为（relabel 才有）、来源（human／auto_rule）。
裁决：`relabel` 标错、应为「改为」；`evict` 图本身不能当该字刻例，撤库并重审；`evict_keep` 图不对但字保留，不重审。

**只有正例（标错的），没有干净的反例**：库里没被点到的不等于对。所以只能量「查得出多少已知错」（查全），不能量误报率；误报率靠抽样人裁（抽 50–100 例上审阅页）补。
用法：自检算法在这份上不许回退（`lib-selfcheck` bench 以后读它按图 sha 对位）；主评测仍是注入集（cv `eval/benches/lib_selfcheck.py`，`guji bench run lib-selfcheck --book <书>`）。
来源脚本：ai-team `domain/CV/CV3/自检P0-2026-11-28/`。

## 史記验收抽样（2026-12-01，Sheldon 人裁）
`988g3f0wsu/验收-1201.tsv`：史記自检（pair 检测器）的 70 格分层抽样，剔文意组后 67 格，Sheldon 全看。**含干净反例**：裁决 `ok`＝原标对（页上未点即视为对，49 格），其余 18 格（evict 8、evict_keep 6、relabel 4）同时追加进 `adjudicated.tsv`（来源 human）。可用来量误报率：A 层 18/57 判错，B 层（0–1 票）0/10。格号是 v2 编号（册:页:列:格），按图 sha 认。

## 史記全量复核批1（2026-12-02，Sheldon 人裁）
`988g3f0wsu/批1-1202.tsv`：A 层 other/near 4–5 票的 98 簇（116 格，去文意组后页上 109 格/95 簇）。Sheldon 看每簇代表：ok 61、evict 14、evict_keep 10、relabel 10。**ok＝原字对，是明确反例**；多成员簇的非代表成员记 `ok_inferred`（来源「按簇推定」，14 格，代表判 ok，非逐格人裁，不当人裁事件）。非 ok 的 34 格全是单成员簇，已同时追加进 `adjudicated.tsv`（来源 human）。文意组 7 格（己已巳／日曰／未末）未上页，不在表内。

## 史記全量复核批2–4（2026-12-02，Sheldon 人裁）
`988g3f0wsu/批2-4-1202.tsv`：批 2–4 共 323 格（批 2：96、批 3：93、批 4：130，去文意组），来源 artifact 审阅页点选（lib_audit，每格一个点选；页上未点＝ok），点选人 Sheldon，level=human，日期 2026-12-02。ok 275（明确反例）、evict 21、evict_keep 10、relabel 17。簇号 `B<批>C<序>` 为各批页上的簇。
非 ok 的 48 格中，**图 sha 取得到的 17 格（relabel）已追加进 `adjudicated.tsv`**；31 格（evict 21、evict_keep 10）撤库后库里已无该刻例图，**图 sha 为空**，只按 instance_id（v2 格号）认，待补（要从产物包按格重取字图再哈希）。
