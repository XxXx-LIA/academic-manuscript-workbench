# Word 原生公式

从技能目录运行本地脚本。输入为工作区中的只读原稿或副本，指定不同的新输出路径。

    python scripts/docx_workbench.py inspect manuscript.docx
    python scripts/docx_workbench.py replace-equation manuscript.docx edited.docx --number 3 --omml-file replacement.xml
    python scripts/docx_workbench.py replace-equation manuscript.docx edited.docx --number 3 --part denominator --mathml-file denominator.xml

载荷是单个带命名空间的 OMML 对象，或单个 Presentation MathML 对象。MathML 转换可用本机 Office 的 MML2OMML.XSL，非标准安装可用 --xsl 指定可信本地路径。如用 LaTeX，可用本地 Pandoc 生成临时 DOCX，再提取并核对单个 m:oMath 对象作为载荷。无法可靠转换时，保留原式并告知用户。

定位支持同段右侧编号与公式布局表同一行的编号单元格，可读取带已计算显示值的 SEQ 域。输入可用 3、（3）、3-1 或章内小数点编号。只修改唯一命中的原生公式。分子或分母模式要求目标式内只有一个分式。文本框、公式图片、MathType/OLE 与修订中的公式需要单独确认处理方式。未标号或重复编号时先确定唯一目标。

脚本比对修改前后的原生式号、Word REF/PAGEREF 域及其书签状态，报告原有的失效引用及可疑的 REF 缓存。形如“式（3）”的正文只是文本候选，需人工核对。PAGEREF 页码刷新与 SEQ 重编号需要 Word 或兼容程序计算。普通检查不会更新域。

交付前检查目标仍是 OMML、原式号与书签有效、分式和上下标清晰、其他公式保持原样。记录实际验证的应用及范围。带修订追踪的公式替换需要另走可验证的 Word 修订流程，保持用户指定的编辑模式。
