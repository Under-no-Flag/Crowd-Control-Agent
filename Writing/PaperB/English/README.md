# Paper B 英文 LaTeX 模板

英文稿使用 Elsevier 的 `elsarticle` 文档类与 `elsarticle-harv` 作者–年份参考文献样式，默认采用单栏审稿排版。`main.tex` 沿用[论文 B 现有大纲](../Chinese/00_论文大纲与各章标题.md)的暂定英文题目和七章结构。方括号内为待填写内容，作者与单位为占位信息。

- `main.tex` 是主稿入口。使用 `\citet{key}` 生成叙述式引用，使用 `\citep{key}` 生成括号式引用。
- `references.bib` 保存 BibTeX 条目，已收录一篇相关 TR Part C 论文用于演示引用。
- `highlights.txt` 用于单独起草 Highlights。填写 3–5 条，每条最多 85 个字符（含空格），按投稿系统要求另存为 Word 文档上传。[Elsevier Highlights 指南](https://www.elsevier.com/researcher/author/tools-and-resources/highlights)

## 编译

在本目录运行以下命令，生成 `build/main.pdf`。

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```

本地需安装含 `elsarticle` 的 TeX Live 或 MacTeX、BibTeX 和 `latexmk`。在 Overleaf 中上传 `.tex` 和 `.bib` 文件，选择 `main.tex` 为主文档，编译器使用 pdfLaTeX。

提交前请在期刊指南中核对稿件和附件要求。[TR Part C 作者指南](https://www.sciencedirect.com/journal/transportation-research-part-c-emerging-technologies/publish/guide-for-authors) · [Elsevier LaTeX 指南](https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions)
