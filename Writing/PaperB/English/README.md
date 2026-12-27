# Paper B 英文 LaTeX 模板

英文稿使用所提供的 `els-cas-templates.zip` 中的 Elsevier CAS 2.4 单栏模板 `cas-sc`。`main.tex` 沿用[论文 B 现有大纲](../Chinese/00_论文大纲与各章标题.md)的暂定英文题目和七章结构。方括号内为待填写内容，作者与单位为占位信息。

- `main.tex` 是主稿入口。填写正式摘要时一并删除占位摘要末尾的 `\par\vspace{4\baselineskip}`。这段间距用于使短摘要下方的分隔线避开左侧关键词。更换题目和作者时同步更新 `\shorttitle` 和 `\shortauthors`。
- `cas-sc.cls`、`cas-common.sty`、`cas-model2-names.bst` 和 `thumbnails/` 均来自模板原包。参考文献采用作者–年份格式，使用 `\citet{key}` 生成叙述式引用，使用 `\citep{key}` 生成括号式引用。
- `references.bib` 保存 BibTeX 条目，已收录一篇相关 TR Part C 论文用于演示引用。
- `highlights.txt` 用于单独起草 Highlights。填写 3–5 条，每条最多 85 个字符（含空格），按投稿系统要求另存为 Word 文档上传。[Elsevier Highlights 指南](https://www.elsevier.com/researcher/author/tools-and-resources/highlights)

## 编译

在本目录运行以下命令，生成 `build/main.pdf`。

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```

本地使用 TeX Live 或 MacTeX，需具备 pdfLaTeX、BibTeX、`latexmk`、STIX 和 Latin Modern 字体。若从旧模板迁移，请使用空的 `build/` 目录重新编译。

在 Overleaf 中上传包含 `main.tex`、`references.bib`、上述模板文件和 `thumbnails/` 目录的 ZIP 包，选择 `main.tex` 为主文档，编译器使用 pdfLaTeX。

提交前请在期刊指南中核对稿件和附件要求。[TR Part C 作者指南](https://www.sciencedirect.com/journal/transportation-research-part-c-emerging-technologies/publish/guide-for-authors) · [Elsevier LaTeX 指南](https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions)
