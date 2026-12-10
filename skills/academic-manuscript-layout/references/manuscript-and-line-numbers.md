# 手稿版式与行号

## 先确定规则来源

初投、修回、接收后的出版交付与出版预览使用不同规则。同一刊物的 Word 和 LaTeX 也可能不同。核对期刊对应阶段的作者指南、官方模板与投稿系统要求。如果资料冲突，说明具体差异。下面的通用配置适合缺少专用模板时预排版，期刊合规仍以当期规则为准。

- 工程类 Word 审稿稿可以从单栏、1.5–2 倍行距和连续行号开始。Elsevier 的 [Your Paper Your Way 通用指南](https://www.elsevier.com/en-gb/subject/next/guide-for-authors)给出单栏文本示例。遇到 Energy Conversion and Management（ECM）、Applied Energy 或 Energy 时，分别查各刊。ECM 历史检查单的行距、字号与分栏要求需要在当前指南或系统中重新确认。[ECM 作者指南](https://www.sciencedirect.com/journal/energy-conversion-and-management/publish/guide-for-authors)
- IEEE PES 技术论文有自己的模板和参数。例如其排版指南给出 US Letter、88.9 mm 栏宽与约 4.2 mm 栏间距。只有目标刊物采用该规范时引用此数值。[IEEE PES 排版指南](https://ieee-pes.org/publications/authors-kit/preparation-of-a-formatted-technical-work/)

## A4 单栏审稿稿的备用配置

| 内容 | 建议配置 |
|---|---|
| 纸张与版心 | A4 210 × 297 mm，四边 25 mm，正文宽 160 mm |
| 正文 | Times New Roman 12 pt，左对齐，无首行缩进，1.5–2 倍行距，段前 0 pt、段后 6 pt |
| 标题 | 论文标题 16 pt 加粗，一、二级标题 12 pt 加粗，三级标题 12 pt 斜体 |
| 图表及公式 | 图题、表题和表内文字 10–11 pt，独立公式约 12 pt；期刊模板另定时用模板 |
| 文末与定位 | 参考文献 11–12 pt，页脚居中页码，正文连续行号 |

用样式管理标题、正文和题注。正文中的图表引用应与题注一一对应。正文宽度扣除缩进、容器内边距后才是该处允许的最大插图宽度。

## 双栏出版预览

通用 A4 设计示例为左右各 15 mm、上下各 20 mm，版心 180 mm。两栏等宽时，栏宽等于（纸宽 − 左边距 − 右边距 − 栏间距）÷ 2。栏间距 5 mm 得到 87.5 mm 每栏，正文约 10 pt、图题约 8 pt。这是出版预览的示例。若双栏审稿还需为行号加宽栏间距到 8–10 mm，以 180 mm 版心重新计算栏宽为 86–85 mm，再核对图表尺寸。双栏总宽包含栏间距。

在允许的 LaTeX 工作流，可分别预览 `elsarticle` 的 `[preprint,review,12pt]` 和 `[final,5p,times,twocolumn]` 选项。如模板允许，可用 `lineno` 及 `\linenumbers`。重新编译后检查公式、跨栏图和两栏阅读顺序。模板已提供行号时沿用其实现。[Elsevier LaTeX 指南](https://www.elsevier.com/en-gb/researcher/author/policies-and-guidelines/latex-instructions) · [CTAN lineno](https://ctan.org/pkg/lineno)

## 连续行号验收

- Word 在打印布局下选择相应各节，使用“布局 → 行号 → 连续”，常用起始值 1、间隔 1。审稿可优先采用全文连续编号。期刊另有重置规则时按指南。单栏从距正文 3–5 mm、9–10 pt 开始试排。双栏可从 2–3 mm、7–8 pt 开始试排，留出可读的栏间空间。这些是设计起点。
- 用导出 PDF 核对同页左栏到右栏、跨节和跨页编号是否按预期延续。检查长行号、邻近跨栏图、多行公式及分节符。Word 的表格与图形按一个对象计，表内各行、脚注、页眉页脚等不宜用正文行号定位。[Microsoft 行号说明](https://support.microsoft.com/en-us/word/add-or-remove-line-numbers)
- WPS 导出时若右栏部分数字只显示右侧一半，按[双栏行号裁切排查](wps-line-number-clipping.md)在副本上测试栏间距与行号离正文的距离，再按导出的 PDF 核验。
- 修回定位采用最新提交的带行号稿件。正文可写 “Lines 325–338 in the revised manuscript”。表内或图中问题用表号、行名、子图号或公式号定位。
