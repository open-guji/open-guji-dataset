# 迥迴 14 格原图裁图（全唐文，2026-12-01，QTW 总览）

给 CV3 出高清复核页用。这 14 格在 `../items.jsonl` 里都是 `status=recheck`，上回 Sheldon 是在 64px 归一图放大到 128px 的页上标的，标成 𮞉，要重看。

- 每格两张图，原图像素，不缩放：
  - `<册_页_列_格>.png`：字框四周各留 15%。
  - `<…>_ctx.png`：带上下各约两字的上下文，红框是该格。
- 原图来自 `guji start source pull`。每页先核 sha256 与 items 的 `page_image_sha256`，14 页全部一致。框取 items 的 `bbox_xywh`（top-left，原图像素）。
- `index.tsv` 列出格、u、sha 是否一致、框、文件名。
- 018:140:3:16 原先按「𮞉」落过的人裁事件已撤回（中心库 rev 1936453），等这次复核再定。
