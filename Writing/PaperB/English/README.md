# 论文 B 英文稿

**Evaluating pedestrian crowd control and verifiable hierarchical decisions under partial observation**

本目录为论文 B 的英文 LaTeX 工作稿，采用 Elsevier CAS 2.4 单栏模板，目标期刊为 *Transportation Research Part C: Emerging Technologies*，内容与中文草稿（摘要、第 1–5 章及附录 1–2，V5.1 核定口径）全面对齐，并依据单源报告契约（`config/experiments/protocols/paper_b_reporting_contract.json`）统一术语与命名。从 [main.tex](main.tex) 编译，所有源文件采用 UTF-8 编码。

## 文件索引

| 文件 | 内容 |
| --- | --- |
| [main.tex](main.tex) | 标题、摘要、关键词、章节顺序、数据可用性与 AI 使用声明、参考文献入口 |
| [background.tex](background.tex) | 第 1–2 节，引言、四小节文献综述与研究定位表（对应中文第 1–2 章与表 2-1） |
| [problem.tex](problem.tex)、[method.tex](method.tex) | 第 3–4 节，问题定义与 PhysRes-Active 方法（对应中文第 3–4 章与表 4-1） |
| [evaluation.tex](evaluation.tex)、[analysis.tex](analysis.tex) | 第 5 节，实验设置、七基准跨预算对比、多目标权衡、模块消融与覆盖边界（对应中文第 5 章与表 5-1 至 5-13） |
| [discussion.tex](discussion.tex) | 第 6 节，讨论与结论（对应中文大纲第 6 章三条讨论主线与全文实证） |
| [sites.tex](sites.tex)、[implementation.tex](implementation.tex) | 附录 A 和 B，四城三维建模与阈值表、方法实现参数、求解器验证与补充对照（对应中文附录 1–2） |
| `table-*.tex`、[figures/](figures/) | 独立表格源文件及与中文草稿一致的 31 幅 PDF 矢量图件 |
| [references.bib](references.bib)、[highlights.txt](highlights.txt) | 完整作者–年份制参考文献（覆盖中文草稿全部引用）与符合 Elsevier 字数规范的投稿亮点 |

## 编译与打包

在本目录使用安装了 pdfLaTeX、BibTeX、latexmk、STIX 和 Latin Modern 的 TeX Live 或 MacTeX 环境。以下命令生成阅读版 `build/main.pdf` 和可上传 Overleaf 的独立源码包 `build/PaperB-cas-sc.zip`。

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
zip -X -FS build/PaperB-cas-sc.zip README.md highlights.txt *.tex references.bib cas-sc.cls cas-common.sty cas-model2-names.bst figures/*.pdf thumbnails/*.jpeg
```

Overleaf 中将 `main.tex` 设为主文档，选择 pdfLaTeX 编译。模板文件与 `thumbnails/` 来自 Elsevier CAS 原包。

## 稿件范围与投稿前核对

本稿的跨算例在线决策对比涵盖南京夫子庙、首尔梨泰院与香港兰桂坊三场景共 70 个独立算例（25 个可行机会），其中有序双规则回退机制在查看兰桂坊算例后确定，正文已如实说明该时间顺序；上海外滩滨水路网保留作为未开封前瞻多层盲测验证集（图 5-1d 另以先导试验示意跨层局部观测与方案布局）。

投稿前请核对作者顺序、单位、通信作者、贡献、资助与利益冲突声明，确认数据和代码的访问方式、图片授权与署名，并在作者审阅后完善 AI 使用声明。另见 [TR Part C 作者指南](https://www.sciencedirect.com/journal/transportation-research-part-c-emerging-technologies/publish/guide-for-authors) 和 [Elsevier Highlights 指南](https://www.elsevier.com/researcher/author/tools-and-resources/highlights)。
