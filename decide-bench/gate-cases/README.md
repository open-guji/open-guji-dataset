# decide-gate 史記事故回归例（CV4，2026-11-29）

`shiji-incidents.jsonl`：SJ 整理的史記近期事故（ai-team `domain/史記/史記-近期事故清单-供decide-gate回归例-2026-11-29.md`），
每行一格：book、cell（格号，备查，会随重切分变）、u（真源）、category（ai_over_human／misanchored_human／ids_group／damaged_page）、
channel（事故通道／批次）、human、written、expect（block_or_review＝decide-gate 应拦或送审；info_ai_correct＝SJ 复核认定 AI 字才对，只作对照）。
34 册 ids／残页三条的页列格待补（只有 u）。第 6 项 5 格（ai_high_conf_release）已补入。
状态：数据已冻结；decide-gate 读它出「史記回归检出率」的 bench 尚未接（需要史記产物）。
