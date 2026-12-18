# 手稿版式与行号

## 先确定规则来源

初投、修回、接收后的出版交付与出版预览使用不同规则。同一刊物的 Word 和 LaTeX 也可能不同。核对期刊对应阶段的作者指南、官方模板与投稿系统要求。如果资料冲突，说明具体差异。下面的通用配置适合缺少专用模板时预排版，期刊合规仍以当期规则为准。

- 工程类 Word 审稿稿可以从单栏、1.5–2 倍行距和连续行号开始。Elsevier 的 [Your Paper Your Way 通用指南](https://www.elsevier.com/en-gb/subject/next/guide-for-authors)给出单栏文本示例。遇到 Energy Conversion and Management（ECM）、Applied Energy 或 Energy 时，分别查各刊。ECM 历史检查单的行距、字号与分栏要求需要在当前指南或系统中重新确认。[ECM 作者指南](https://www.sciencedirect.com/journal/energy-conversion-and-management/publish/guide-for-authors)
- IEEE PES 技术论文有自己的模板和参数。例如其排版指南给出 US Letter、88.9 mm 栏宽与约 4.2 mm 栏间距。只有目标刊物采用该规范时引用此数值。[IEEE PES 排版指南](https://ieee-pes.org/publications/authors-kit/preparation-of-a-formatted-technical-work/)

## Word 中英文与快速样式

无指定模板时，单双栏共用十种快捷样式。标题中文可替换。英文、数字和式号均用 Times New Roman。样式只影响段落，不会改写图内字体。

| 样式 | 中文 | 字号 | 位置 |
|---|---|---|---|
| 标题 | 黑体 | 16 pt | 论文题名居中，不占大纲级别 |
| 标题 1、2、3 | 黑体 | 14、12、11 pt | 依次对应三级大纲，与下一段同页 |
| 正文 | 宋体 | 五号 10.5 pt | 两种版式一致 |
| 题注、表内文字 | 宋体 | 9 pt | 图下、表上；单元格另用表内文字 |
| 图表定位 | 宋体 | 10.5 pt | 居中，左、右、首行缩进均为 0；原生表格还需设表格属性居中，左缩进 0 |
| 公式定位（通栏）、公式定位（双栏内） | 宋体 | 10.5 pt | 两个制表位，保留公式内部的数学字体 |

- 先设文档默认字体和所用样式的东亚字体（`w:eastAsia`）与西文字体（`w:ascii`、`w:hAnsi`）。检查同一字体槽是否仍有主题属性、链接字符样式或逐段直接格式覆盖。按修改范围移除冲突，不全局清空格式；保留数学字体、变量斜体、上下标、域和修订。
- 用 `w:qFormat` 控制快捷候选，同时检查 `w:latentStyles` 的默认值与例外。保留页脚、行号、列表、公式及其他内置样式；不删定义、不改全局模板。已有稿件只在要求改版时整理候选项，保留必要的多级标题及期刊样式。
- 对照实际渲染结果检查标题汉字、节号、正文中英文、行号、页码、图表题注及表内数字。检查 PDF 字形使用的字体和嵌入状态，不把字体列表当作各位置正确的证明。缺字体时指出替代位置与影响；未经确认不以其他字体冒充。图中文字若是位图，另核生成脚本、源图和插入尺寸。
- 复现样稿可运行 [build_layout_proof.py](../scripts/build_layout_proof.py)，详见[验收记录](../../../tests/validation/manuscript-layout.md)。字号和版心是样例，不是所有文稿的强制设置。

## 单栏和双栏共用版心

工作台新稿和看图预览默认 A4 210 × 297 mm，上下左右各 1.2 cm，版心 186 × 273 mm。正文不随分栏缩小，默认 1.15 倍行距、段后 4 pt；审稿所需行距另按要求设定。单栏和跨栏图均可使用 186 mm，双栏内可用（186 − 栏距）÷ 2，放图前还应扣除容器边距和缩进。

只借用 [Elsevier elsarticle 的栏距](https://mirrors.ctan.org/macros/latex/contrib/elsarticle/elsarticle.dtx)，不声称所有期刊采用相同版心。3p 双栏为 2 pc（24 TeX pt，约 8.44 mm），默认使用，每栏约 88.78 mm。5p 为 18 TeX pt（约 6.33 mm），每栏约 89.84 mm，可用于无行号预览。1 TeX pt = 25.4/72.27 mm。若有目标刊排版要求，用其实际参数重算。

### 公式怎么放

从当前栏左边界起算。用左对齐、无缩进段落，先清除冲突制表位，再设置居中位 W/2 和右对齐位 W，均不用前导符。输入顺序为 Tab → 行内原生 OMML 公式 → 退出公式 → Tab → 括号与 SEQ 式号，书签包住数字域，正文用 REF 引用。不要用空格定位。

| 场景 | 快捷样式 | 居中位 | 右对齐位 |
|---|---|---:|---:|
| 单栏或双栏间的通栏节 | 公式定位（通栏） | 93 mm | 186 mm |
| 3p 栏距下的左栏或右栏 | 公式定位（双栏内） | 44.39 mm | 88.78 mm |

固定制表位不随分节自动缩放。切换到 5p 时重设双栏内为约 44.92、89.84 mm；更改纸张、栏距、缩进或页边距也需重算。长公式与编号相撞时优先在运算符处断行或改通栏，避免随意缩字。检查 PDF 中公式中心、编号右端与同行关系；式号替换见[原生公式](../../academic-docx-editing/references/word-equations.md)。

在允许的 LaTeX 工作流，可分别预览 `elsarticle` 的 `[preprint,review,12pt]` 和 `[final,5p,times,twocolumn]` 选项。如模板允许，可用 `lineno` 及 `\linenumbers`。重新编译后检查公式、跨栏图和两栏阅读顺序。模板已提供行号时沿用其实现。[Elsevier LaTeX 指南](https://www.elsevier.com/en-gb/researcher/author/policies-and-guidelines/latex-instructions) · [CTAN lineno](https://ctan.org/pkg/lineno)

## 连续行号验收

- Word 在打印布局下选择相应各节，使用“布局 → 行号 → 连续”，常用起始值 1、间隔 1。审稿可优先采用全文连续编号。期刊另有重置规则时按指南。单栏从距正文 3–5 mm、9–10 pt 开始试排。双栏参考下述 WPS 实测；三位及更长行号应单独检查。这些是设计起点。
- 用导出 PDF 核对同页左栏到右栏、跨节和跨页编号是否按预期延续。检查长行号、邻近跨栏图、多行公式及分节符。Word 的表格与图形按一个对象计，表内各行、脚注、页眉页脚等不宜用正文行号定位。[Microsoft 行号说明](https://support.microsoft.com/en-us/word/add-or-remove-line-numbers)
- WPS 导出时若右栏部分数字只显示右侧一半，按[双栏行号裁切排查](wps-line-number-clipping.md)在副本上测试栏间距与行号离正文的距离，再按导出的 PDF 核验。
- 修回定位采用最新提交的带行号稿件。正文可写 “Lines 325–338 in the revised manuscript”。表内或图中问题用表号、行名、子图号或公式号定位。
