# 科研插图与组图

本文中的通用示例仅供缺少专项设置时估算版面。个人绘图参数以 academic-figure-studio 的全局标准为准，具体期刊要求和用户指定例外按其优先级处理。

## 先定最终宽度，再定字号

- 工作台 A4 预排版按单栏稿或跨栏 186 mm、双栏内约 88.78 mm 评估实际放图效果。独立出版图源按目标期刊规格制作。单栏曲线图常用 60–100 mm 高，单栏流程图常用 100–160 mm 高。180–190 mm 宽的跨栏结果组图可先按 90–140 mm 高规划，系统架构图可先按 90–150 mm。高度随信息密度调整。
- Elsevier 的通用图源尺寸示例为 90、140、190 mm。它与目标期刊最终栏宽需要分别核对。例如 A4 单栏审稿版心为 186 mm 时，190 mm 的图源可在稿件内等比插入为 186 mm，单独保留出版图源。审稿 PDF 中 9 pt 将约为 8.81 pt，需检查小字。140 mm 是可选的图源宽度档位，并不在所有期刊中对应一个实际版式位置。[Elsevier 插图尺寸](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing)
- 最终字号或线宽等于图源值 × 放置宽度 ÷ 图源宽度。例如 360 mm 缩至 180 mm 时，16 pt 文字变成 8 pt，1.5 pt 线条变成 0.75 pt。确认轴标题、单位、图例、误差线、箭头和上下标在印刷尺寸下可辨。

## 工程类画图起点

| 项目 | 框图建议 | 定量图建议 |
|---|---|---|
| 字体 | Times New Roman，模块标题 9–10 pt 加粗，正文 8–9 pt，连线标注 7–8 pt，公式 8–10 pt，上下标 6–7 pt | 本例轴标题与子图编号 10 pt 加粗、刻度 9 pt 加粗，图例 9 pt |
| 线条 | 常规模块边框 0.75 pt，核心边框 1.0–1.25 pt，普通连线 0.75–1.0 pt，重点箭头 1.25–1.5 pt，分组虚线 0.75–1.0 pt | 轴线 0.75–1.0 pt，曲线 1.0–1.5 pt（常用 1.25 pt），强调线 1.5–2.0 pt，网格 0.3–0.5 pt |
| 间距 | 水平 5–10 mm，垂直 4–8 mm，模块内留白 2–3 mm，画布边留白 1–2 mm | 面板水平 5–10 mm、垂直 5–8 mm，刻度约 1–1.5 mm，标记 3–5 pt |

框图优先保证对齐、箭头方向与层级清晰。白底、少量低饱和功能色即可。用线型、标记或箭头形状区分信息流、控制流和反馈流，以灰度查看。轴标题标明量和单位，比较的面板使用可解释的量程、刻度与同一图例语义。任何改动须保留科学含义。

## 多子图与题注

1. 正式交付时，在 Origin 合并图窗或用 MATLAB 的 `tiledlayout` 组合数据面板。框图可在 Visio 或 PowerPoint 中组合，混合图可在 Illustrator 或 Inkscape 里汇合矢量源。Word 无边框表格适合草稿试排和临时比对。期刊若明确要求分供面板，按该要求准备。
2. 按目标宽度安排网格。180 × 130 mm 的 2 × 2 组图在横纵间隙均为 6 mm 时，每个面板外框为 87 × 62 mm。面板宽度包含轴、刻度、标签和图例。如还要留外边距，先从总宽高扣除。字号按最终插入尺寸核算，不能用图题字号替代图内字号。
3. 有共同时间轴的车速、SOC、APU 输出与累计油耗曲线，可按具有解释顺序的纵向布局共用横轴。核对各面板所用时间基准、物理量、单位和工况。
4. 中文图文说明用宋体、英文和数字用 Times New Roman，标题按约定。区分手稿题注和已嵌入的图内文字。在图内按阅读顺序统一 `(a)`、`(b)` 等字母；整图题在 Word 中保留为独立题注并按标签说明各子图。使用原生题注及交叉引用。核对正文所引子图和题注、图内标签一致。

## 图源、手稿与成品检查

- 按图号分组保存可编辑源文件、正式投稿图源及 Word 插入副本。框图或曲线优先评估 PDF/EPS 等矢量格式，Word 可用目标版本兼容的 SVG；照片和含位图的混合稿按期刊要求选择 TIFF/JPEG 等。单独上传整幅组图或按面板上传取决于投稿阶段和系统。[Elsevier 图件格式清单](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-formats-checklist)
- 对位图，用物理尺寸计算有效分辨率。最小像素取上整，公式是毫米 ÷ 25.4 × 目标 dpi。Elsevier 通用参考为照片 300、混合图 500、线稿位图 1000 dpi，具体期刊可另定。核对导出文件的实际像素。增加 DPI 元数据或插值并不能补回细节。[Elsevier 插图尺寸](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing)
- Word 插入整图时常用嵌入型、居中并锁定纵横比。为该稿件设置“不压缩文件中的图像”或选择“高保真”，注意限制作用范围。检查导出或投稿系统合成 PDF 是否替换了矢量、字体或尺寸。[Microsoft 图像压缩](https://support.microsoft.com/en-us/office/graphics-visuals/turn-off-picture-compression) · [Microsoft 高保真设置](https://support.microsoft.com/en-au/office/graphics-visuals/change-the-default-resolution-for-inserting-pictures-in-office)

交付时至少核对最小字号、线宽、图像有效 dpi、颜色和线型、裁切与边界、图题对应关系及源文件的可复用性。
