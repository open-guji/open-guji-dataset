# 005-shiji-human-r1224（12-24 重冻版，CV3）

旧版 `005-shiji-human` 保留，两版都能指定：`guji bench run read-3a-e2e --book <书> --arg eval_set=r1224`（缺省仍旧版）。

- 重冻的册与版本：{"02": "cv v0.12.22（1058bfb9b）", "05": "cv v0.12.22（1058bfb9b）"}
- 每格来源见 expected.json 每条的 `crop_src`：{'old-2026-11-05': 1752, 'recut-r1224': 1202, 'old-kept': 47}
- 移出（标签与换后图不符，标签未改）：{}
- 规则与样本核对见 ai-team domain/CV/CV3/评测集重冻-1224/
