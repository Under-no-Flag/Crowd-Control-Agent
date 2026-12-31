# 论文 B 英文稿

**Evaluating pedestrian crowd control and verifiable hierarchical decisions under partial observation**

本目录为论文 B 的英文 LaTeX 工作稿，采用 Elsevier CAS 2.4 单栏模板，目标期刊为 *Transportation Research Part C: Emerging Technologies*，内容与中文定稿（提交 `df1f046`：摘要、第 1–5 章及附录 1–2）全面对齐，并依据单源报告契约（`config/experiments/protocols/paper_b_reporting_contract.json`）统一术语与命名。从 [main.tex](main.tex) 编译，所有源文件采用 UTF-8 编码。

## 文件索引

| 文件 | 内容 |
| --- | --- |
| [main.tex](main.tex) | 标题、摘要、关键词、命题/算法宏、章节顺序、数据可用性与 AI 使用声明、参考文献入口 |
| [background.tex](background.tex) | 第 1–2 节，引言（含上海外滩 `v4` 前瞻盲测结论）、四小节文献综述与研究定位表 |
| [problem.tex](problem.tex)、[table-nomenclature.tex](table-nomenclature.tex) | 第 3 节，问题定义、性质 3.1 与第 3–4 章核心数学符号汇总表（表 3-1，Scheme 1A 去重命名） |
| [method.tex](method.tex) | 第 4 节，PhysRes-Active 方法、性质 4.1–4.3、四处理论–实现衔接说明与 15 步伪代码（算法 1） |
| [evaluation.tex](evaluation.tex)、[analysis.tex](analysis.tex) | 第 5 节，实验设置、七基准跨预算对比、多目标权衡、模块消融、覆盖边界及第 5.7 节上海外滩 `v4` 前瞻跨层独立评价 |
| [discussion.tex](discussion.tex) | 第 6 节，讨论与结论（纳入外滩 `v4` 盲测发现与单重复复核边界） |
| [sites.tex](sites.tex)、[implementation.tex](implementation.tex) | 附录 A 和 B，四城三维建模（含外滩 `v4` 表 A1-11/A1-12）、实现参数、B.9 宏观排队先验与 B.10 命题证明 |
| `table-*.tex`、[figures/](figures/) | 独立表格源文件（含外滩 `table-bund-*.tex` 三张新表）及与中文定稿字节一致的 31 幅 PDF 矢量图件 |
| [references.bib](references.bib)、[highlights.txt](highlights.txt) | 完整作者–年份制参考文献（86 条，覆盖中文定稿全部引用）与符合 Elsevier \(\le 85\) 字符规范的投稿亮点 |

## 编译与打包

在本目录使用安装了 pdfLaTeX、BibTeX、latexmk、STIX 和 Latin Modern 的 TeX Live 或 MacTeX 环境。以下命令生成阅读版 `build/main.pdf` 和可上传 Overleaf 的独立源码包 `build/PaperB-cas-sc.zip`。

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
zip -X -FS build/PaperB-cas-sc.zip README.md highlights.txt *.tex references.bib cas-sc.cls cas-common.sty cas-model2-names.bst figures/*.pdf thumbnails/*.jpeg
```

Overleaf 中将 `main.tex` 设为主文档，选择 pdfLaTeX 编译。模板文件与 `thumbnails/` 来自 Elsevier CAS 原包。

## 稿件范围与投稿前核对

本稿的跨算例主评估集涵盖南京夫子庙、首尔梨泰院与香港兰桂坊三场景共 70 个独立算例（25 个可行机会，V5.1 协议，其中有序双规则回退在查看兰桂坊算例后确定，正文已如实说明时间顺序）；上海外滩滨水路网（`v4`，24 个独立算例、720 支留出真值分支）在解封前严格冻结并运行 `PhysRes-Active (V5)` 协议，于第 5.7 节独立分栏报告，不并入三场景汇总分母。

投稿前请核对作者顺序、单位、通信作者、贡献、资助与利益冲突声明，确认数据和代码的访问方式、图片授权与署名，并在作者审阅后完善 AI 使用声明。另见 [TR Part C 作者指南](https://www.sciencedirect.com/journal/transportation-research-part-c-emerging-technologies/publish/guide-for-authors) 和 [Elsevier Highlights 指南](https://www.elsevier.com/researcher/author/tools-and-resources/highlights)。
