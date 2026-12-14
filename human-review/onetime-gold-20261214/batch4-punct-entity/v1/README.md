# 批4：标点、专名金标（一次性金标，待办 #46）

- 书与章：殿本总目（96mid1ogzk）第 40 章（`guji text punct|entity sample`，种子 1213，文件指纹在各表头）。
- `punct/punct-ch40.tsv`：主样本 60 处＋补抽（书名号、小注等不足层）。`entity/entity-ch40-<类型>.tsv`：dynasty、office、people、place、reign、work 各 30 条（每类一份，约 5 分钟）。
- 标法：在「结果」列填 对／错；错的在「错因」写一句。专名看「上下文」里【】内的专名及实体 id 是否对；标点看⟦⟧位置。
- 标完用 `guji text punct|entity record --list 表 --signed-by 名` 算错率；同时这批就是标点、专名的一次性金标，按 ai-team/3c 过线：每类 30 条、点估计错率 ≤10%。
- 注意：这是「机器结果对不对」的判断，不盲；章 40 是正文章，凡例类章节另说。
