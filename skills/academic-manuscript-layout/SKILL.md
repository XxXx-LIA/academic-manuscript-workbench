---
name: academic-manuscript-layout
description: Plan or audit journal manuscript columns, continuous line numbering, and final-size research artwork. Use for 中英文混排、Word 快速样式、公式制表位、图表定位、PDF 字体替换、双栏排版, 单栏审稿稿, WPS 双栏行号裁切, 跨栏图片, 工程类论文框图, or multi-panel figure delivery.
---

# 论文版式与科研插图

处理 Word 字体、快速样式或导出偏差时，先读[手稿版式与行号](references/manuscript-and-line-numbers.md)。无专用模板时，正文、题注和表内中文用宋体，英文与数字用 Times New Roman；标题字体可单独指定。A4 单双栏默认四边 12 mm、正文五号（10.5 pt），双栏参考 Elsevier 3p 栏距。快捷样式含三级标题、图表定位与两种公式定位，按所在节的实际宽度设置制表位，已有稿件按授权范围处理。

有图件专项任务时联动：按宿主技能目录定位独立的 `academic-figure-studio`，读取其根 `SKILL.md` 和相对该根的 `references/figure-standards.md`。该文件统一维护个人图件标准。工作台核对图文含义、单位、符号、引用、题注和实际排版尺寸，绘图工作室检查图内样式、源文件与导出。将图号、最终尺寸、原图和适用的期刊要求传给它，按图号合并证据。同一任务只做一次专项检查。工作室不可用时继续检查可见内容，无法核实的个人图件规格标为材料不足。

1. 先确定当前任务是初投、修回、出版预览还是正式图源交付，以及目标期刊、Word/LaTeX 和用户给定的模板。用户指定模板时保留其版式。若要判断现行合规性，核对目标期刊对该阶段和文件类型的现行指南，记录核对范围。只有通用或历史指南时，将期刊具体要求标为待确认。
2. 分别给出手稿的正文可用宽度、图的最终出版宽度和图在手稿中的插入宽度。手稿单栏和正式图按双栏尺寸设计可以同时成立。不得用同一个宽度替代这三项。
3. 规划初投稿、审稿行号或双栏预览时，读[手稿版式与行号](references/manuscript-and-line-numbers.md)。规划框图、曲线图、组合图或图源文件时，读[科研插图与组图](references/research-artwork.md)。
4. 有尺寸、像素或缩放计算时，可运行 [layout_calculator.py](scripts/layout_calculator.py)，或按参考文件公式计算。按缩放后的尺寸检查最小字号、关键线宽和图例辨识度。
5. 审查现稿时，分别写出定位、所见、依据和建议。成品要在实际交稿尺寸下查看页面或 PDF，核对跨栏图、公式、行号和题注。若交稿系统会生成审稿 PDF，使用该版本的页码和行号写回复信。

如果 WPS 导出的 PDF 裁掉了右栏行号的首位，先查[双栏行号裁切排查](references/wps-line-number-clipping.md)。可打开其中的 DOCX 样稿和验收 PDF 作对照。

按任务范围与本插件的学术写作、DOCX 编辑技能配合。一般语言润色、引文核验、公式内容替换和三线表边框已有相应技能。仅给出排版建议时无需改稿。
