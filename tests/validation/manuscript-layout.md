# 版式案例验收

## 独立尺寸计算练习（不是下方样稿的实际尺寸）

A4 四边各 12 mm，版心 186 × 273 mm。双栏间距取 8.44 mm 时每栏 88.78 mm。独立尺寸练习沿用 180 × 130 mm 四联图，横纵间隙各 6 mm，无外边距，则面板外框为 87 × 62 mm。190 mm 图源缩至 186 mm 时，9 pt 文字约为 8.81 pt。运行 README 的计算器命令可复核。

## WPS 导出实测

在 Windows WPS Office 12.1.0.26885 后台导出后逐页检查。案例使用合成信号，无真实稿件。未测试 Microsoft Word 的渲染或快捷样式栏界面。以下范围用于本次回归，重新排版后以实际输出为准。

| 项目 | 已核对的结果 |
|---|---|
| 页面与分栏 | A4 四边 12 mm，版心宽 186 mm，双栏间隙 478 twip（约 8.44 mm），每栏约 88.78 mm，行号距正文 36 twip |
| 行号 | 第 1 页 1–29，右栏 9–13、21–26；第 2 页 30–56，右栏 38–41、48–50。已查看两位数字，不推断三位以上。5p 窄间距试排曾裁切行号 |
| Word 样式 | 十项快捷候选，含图表定位和两种公式定位。正文 10.5 pt，题注和表内文字 9 pt；题名及三级标题 16/14/12/11 pt |
| 公式 | 原生 OMML 两处，SEQ 式号和书签、REF 可定位。检查两对制表位（5273/10546 和 2517/5034 twip）。PDF 第 2 页距纸张左边的公式中心约 105 和 56.39 mm，式号右边缘约 198 和 100.78 mm |
| PDF 字体 | 字体子集已嵌入。标题中文 SimHei；正文、题注及表格中文 SimSun；英文、数字、行号和页码 Times New Roman，公式内部 Cambria Math。未发现原先混入的 MS Gothic、Calibri 或微软雅黑 |
| 图 1 | 186 × 122 mm，图题在图下，源图按 Times New Roman Bold 绘制，轴标题与面板编号 10 pt、刻度 9 pt。DOCX 中的 PNG 为 8787 × 5764 px、1200 dpi、24 位 RGB；WPS 导出后为 4394 × 2882 px，约 600 dpi。PDF 用于看版，不能代替正式图源 |
| 表 1 | 可编辑，表题在表上，表头及十行数据；图表保留 SEQ、书签与 REF 域 |

[验收 DOCX](../../skills/academic-manuscript-layout/assets/wps-double-column-proof.docx) · [验收 PDF](../../skills/academic-manuscript-layout/assets/wps-double-column-proof.pdf) · [排查步骤](../../skills/academic-manuscript-layout/references/wps-line-number-clipping.md)

## 复现与排查

在插件根目录执行。示例脚本依赖 Python 3.10+、python-docx、Pillow 和 lxml。Windows 需要宋体、黑体和 Times New Roman（含 timesbd.ttf）。输出路径须为两个未占用的新文件，脚本不调用桌面程序。

```bash
python -m pip install -r requirements.txt python-docx Pillow pdfplumber pypdf
python skills/academic-manuscript-layout/scripts/build_layout_proof.py sample.docx sample.png
python -m unittest discover -s tests -p test_layout_proof.py -v
```

生成时可加 `--heading-font 宋体` 单独改标题中文。测试默认核对**仓库已收录的样稿与导出件**，不验证新生成的 sample.docx；缺 PDF 库会跳过 PDF 项。自行导出新稿时，先核实所需字体已安装，再对照表中项目看实页，重点检查右栏首位、换栏与图表边缘。不能仅凭文字可提取判定无裁切。

旧样稿的标题同时包含显式字体和 `asciiTheme`、`eastAsiaTheme` 等主题设置；只改字体名称未能阻止混排。本例清除相关样式中的冲突并检查导出字体。图内标签为像素，不属于 PDF 可检索字体。
