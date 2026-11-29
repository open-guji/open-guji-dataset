# decide-bench/ai-release/988g3f0wsu：AI 两路盲读放行的 27 格（v0.1.0，银标）

量的是 SJ 11-29「降待审」方案第四节：AI 两路独立盲读（看原图＋上下文）都判同一字且置信均高，放行写成 AI 裁定事件的 27 格（批 SJ-ai-release-1129，来源 `rounds/v02/降待审-1129/SJ-ai-release-1129.jsonl`）。

- `label_origin=ai_vision`，**银标，不是人工金标**；`source_events` 可回溯到事件 id。
- 用途：测 AI 放行门槛（两路一致＋高置信）是否可靠；之后若网站人审推翻其中某格，改 `status` 并在 `history` 记 why。
- 锚：`u`＋页号＋cord 框＋页图 sha256＋事件原图框 `bbox`。
