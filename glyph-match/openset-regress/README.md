# openset-regress —— 3a 库外反证（open_set）真错回归集

CV3 Q2，2026-12-01 起。收「整册影子里库外反证超阈（会被降档）的 same 格」中**有人裁金标**的格，改 3a／open_set／异体表后回放，看该拦的还拦不拦、不该拦的会不会误伤。

- `cells.jsonl`：一格一行。身份＝`book`＋`vol`＋`u`（字格永久编号）；`cell` 是出数时的格号，只作参考。
  - `gold`：人裁字，`label_origin=human`，`label_src` 写事件来源。
  - `same_3a`：出数时 3a（关人裁、留一）判 same 的字；`expect`：`demote`（3a 认错，应降档）／`keep`（3a 对，降档算误伤）。
  - `shadow`：出数时的证据（lead、库外首位字、cv 版本、库版本、bench 运行）。
  - `patch`：字块图（当时沙箱 char_patch），`patch_sha256` 是文件哈希。
- 现有 5 格（阈 0.03）：殿本 01 四格（cv dev 4d698ab3、库 g24）——3 格 demote（凡/几、總/管、碩/額），1 格 keep（菉）；全唐文 004 一格 keep（u10144，𦫵：图是「升」的写法，全唐文照刻形记 𦫵，3a 判对；库外首位 㚈 只与正字 升 有异体边，现行规则仍会误降）。
- `label_origin`：`human`＝这格有逐格人裁事件；`human_rule`＝按人定的码位口径由该书 Project 定（没有逐格事件）。
- 条数到 30 以上再登 bench（拟 `read-3a-openset-regress`）进护栏表；每跑一册影子往里加，没有人裁的格经 CV0 标注调度标完再进。
- 出数与分析：ai-team `domain/CV/CV3/Q2-库外拒识-2026-12-01/README.md`。

- `pending.jsonl`：还没有人裁的候选（`label_origin=pending_human`，`gold_guess` 是 CV3 看图的判断，**不算金标**，不进评测）；人裁定后挪进 `cells.jsonl`。现 1 格：全唐文 061:170:1:2（3a 判 𤆌，图像「发」，lead 0.0278 未过阈 0.03，应拦的漏拦例）。
