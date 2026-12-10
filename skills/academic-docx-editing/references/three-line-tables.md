# 三线表

    python scripts/docx_workbench.py inspect manuscript.docx
    python scripts/docx_workbench.py three-line-table manuscript.docx edited.docx --caption 1 --header-rows 2
    python scripts/docx_workbench.py three-line-table manuscript.docx edited.docx --index 1

--caption 1 匹配紧接在“表 1 …”或“Table 1 …”之后的表。--index 是正文顶层表格在文档中的一基顺序。先定位目标，公式布局表也可能占用顺序号。

默认顶线、底线为 1.5 pt，表头分隔线为 0.75 pt。按期刊模板可用 --outer 和 --inner 覆盖，数字以 1/8 pt 为单位。规范表格和单元格边框，移除竖线、表体网格和斜线，同时重复显示表头行。保留原表的合并、文字、数字、域、表题和列宽。纵向合并跨越表头与表体时先确认布局。

新建数据表时先创建原生 Word 表格，表头写清单位，列宽按内容分配，同类数字保留可比精度，说明放在表下。现有表格只在授权范围内调整对齐、底色、表头和宽度。实看三条横线的连续性，重点检查合并表头、跨页表和模板底色。
