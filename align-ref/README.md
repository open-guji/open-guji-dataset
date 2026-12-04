# align-ref：4a 参照对位种子格（CV0，2026-12-04）

按书一份 `<书id>/seeds.tsv`。列：格号（册:页:列:格号，夹注带 a/b）、看图读字、机器字、参照字_原（12-04 现役包里对位给的字，空＝没给）、格型、把握、去向（A/A-/B/C）、来源、level。

全唐文 `995ejelvk0`：QTW 12-04 对 031–060「小注格」待审 58 格逐格看图的结论（ai-team `domain/CV/QTW/小注格-031-060-1204/58格逐格结论.tsv`），
只收看得清、读出一个字的格。**level=ai（看图读字，不是人裁）**，只用来量对位给的参照字对不对，不当放行金标。
用法：cv `eval/benches/align_ref.py`，`guji bench run align-ref --book 995ejelvk0`（从产物包只重跑 align_ref，量空参照比例与种子格参照字对错）。
