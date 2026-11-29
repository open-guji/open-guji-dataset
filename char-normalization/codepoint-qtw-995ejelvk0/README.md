# codepoint-qtw-995ejelvk0：全唐文码位线人裁结果

2026-11-29 起 Sheldon 人审结果一律长期入本仓。本目录收码位线（形近字·码位异体）的人裁，按小步分目录，目录名带版本号，重建见 `scripts/build_codepoint_qtw.py`。

| 目录 | 内容 | 谁标 | 日期 | 格数 |
|---|---|---|---|---|
| [lishi-1105-v1](lishi-1105-v1) | 𨽾／隷／隸 左上部件 | Sheldon | 11-05 | 43 |
| [sanpair-1115-v1](sanpair-1115-v1) | 剌刺、疎踈、攢攅 部件刻形 | Sheldon | 11-15~16 | 467 |
| [yaoyao-1127-v1](yaoyao-1127-v1) | 遙／遥 聚类问法 | Sheldon | 11-27 | 275 |
| [shi-1127-v1](shi-1127-v1) | 巿→市（含 畝 1 格） | Sheldon | 11-27 | 98 |

## 金标挂在哪
每条的 `anchor.u` 是字格永久号（来自书的 uid 账）；`anchor.bbox`／`content_sha` 只有当时人裁事件带了锚的格才有（`anchor_status=event`），其余为 `u_only`。旧的 `册:页:列:格` 只作参考，重切后会挂到邻格，不能当键。未收原图整页 sha（本机取不到整页原图）；找回格子用 u 查 uid 账。

## 码位页规则类裁定（无逐格点击，不入 items）
码位页 5（11-05）统一：歴→厯、宮→宫、讖→䜟、陰→隂；分开：卻／却、𨽾／隷／隸。口径表在中心库 `config/codepoints.yaml`（本书码位表）。
