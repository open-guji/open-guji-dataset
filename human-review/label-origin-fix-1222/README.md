# 金标来源更正（CV0 12-22，协调者定：改来源，不撤出、不改字）

30 条金标原标 `label_origin: human`，实为 AI 裁决（ZM-cmpqc-vol01/02-2026-11-12，写成 actor=user、level=ai，被旧 label_origin_of 当人标）。
改成 `label_origin: ai`，并加 `label_origin_fix`（原值、原批次、原因）。before.jsonl／after.jsonl 是改前后清单。
- decide-bench/small 5（殿本 vol01，来源事件号直接对上）
- decide-bench/large 24（殿本 vol02「包内人裁」，这格中心库只有这批 AI 裁决）
- char-candidates 1（殿本 vol02，来源事件号直接对上）
核查做法与另外 179＋ 条「要核来源」的清单见 ai-team domain/CV/CV0/标注调度/金标混入AI-1222/。基线文件不手改，由 CV3 下次重跑时换。
