# riyue 日曰（史記）
- `items.jsonl`：15 格人判（Sheldon 11-27 看图页核对模式）。`silver.jsonl`：66 格银标（非人判）。
- `ai.jsonl`（2026-11-30，v1）：45 格大模型（claude-opus-5-5）按文意判，**label_origin=ai**，字段 `conf`、`why`；`status=pending_human` 的 11 格 `char` 为空，等 Sheldon 在小页确认后并入 `items.jsonl`。
- v1.1（2026-11-30）：首轮 conf<0.8 的 11 格用 claude-fable-5-2 带前后各 60 字上下文＋原图重判，全部 conf≥0.93，`status=active`；不再交 Sheldon（CV0 定），仍是 ai 判，不当人裁金标。二轮约 5.1k 输入、10.1k 输出 token。
