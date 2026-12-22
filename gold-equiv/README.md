# gold-equiv：金标分片等价登记（CV3 建，CV0 12-22 定）
只补来源字段的改动，分数可比，不该让 manager 显示「金标变化待重标」。`gold-equiv.tsv` 登记 (分片, 旧树哈希, 新树哈希, 理由, 核对人, 核对办法, 日期)，树哈希＝git 目录树对象号。
`verify_gold_equiv.py` 可重跑：判分文件（items.jsonl／pairs.jsonl／cells.jsonl.gz）逐行全等，只许**新增**白名单字段（batch、source_events、batch_partial、gold_src、op、seq、ts；cells 里是 label.gold_src）；行数变、标签变、已有字段变都报错、不许登记；其余文件字节全等，说明类文件（README／CHANGELOG／source_audit.tsv）和 metadata／info／meta 的 version 键除外。
登记：`python verify_gold_equiv.py --add <分片> --old <旧提交> --new <新提交> --reason … --verifier GM2 --date …`；全表重核：`python verify_gold_equiv.py`（有一行不过退出码 1）。以后补来源字段都走这条。
