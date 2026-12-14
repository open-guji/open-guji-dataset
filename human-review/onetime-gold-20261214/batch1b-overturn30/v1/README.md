# 批1B：AI 推翻机器首选 30 格（一次性金标，待办 #46）

- 来源：中心库 text_decision 里 12-12 起 level=ai 的 confirm（汉书文渊阁 988g89tszv、全唐文 995ejelvk0），挑出 AI 字≠机器首选的格，去掉「疑被框切」；种子 1213，非混用字对 22 格（稀有对全收）＋混用字组 8 格。
- 盲看：`sheets/` 拼图只有图（红框＝字框，外扩 4px，上下各带邻格），不显示 AI 字、机器首选、参校字。AI 字与机器首选只在 `key/hidden-ai-and-machine.jsonl`，标完再对。
- 标法：每格填红框内真字；看不清填「?」；字被框切填「切」。填入 `items.jsonl` 的 `human_char`、`status=done`，标注人写进 `labeler`。
- 键 `(ws, vol, u)`；`page_sha256`、`bbox`（页图像素，x 从页左量）取自现行包；格号 key 仅供人读。
- 混用字格（曰日、干千、己已巳）图上本就难辨，金标按文意，不当字形金标，单独统计。
- 出图：`guji text crops`；时间 2026-12-14，GM3 线。
