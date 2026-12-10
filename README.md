# 学术论文工作台

将五项学术技能安装到 Codex 或 Google Antigravity。首版提供按需并行的匿名审稿、Word 原生公式按号局部替换，以及保留原表数据的三线表格式化。

| 技能 | 功能 |
|---|---|
| academic-research-suite | 匿名初审、复审、编辑建议及原有 ARS 流程 |
| academic-docx-editing | 编辑副本、公式与引用检查、三线表、版式验收 |
| academic-writing-standards | SCI/IMRaD 写作、学术表达、作者回复 |
| academic-citation-management | 引文与参考文献、元数据和格式 |
| academic-literature-search | 文献发现、筛选与来源评价 |

## 本地安装

先用有权访问此私有仓库的 Git 账号克隆，或使用完整本地目录。两个平台共用技能文件。若本机还装有同名独立技能，可在对话中明确选择插件来源的技能。

### Codex

在仓库根目录执行：

    codex plugin marketplace add .
    codex plugin add academic-manuscript-workbench@academic-workbench-local
    codex plugin list

也可重启桌面端后，在插件目录的「学术论文工作台（本地）」来源安装，然后在新对话使用。根 plugin.json 是可移植清单，.codex-plugin/plugin.json 提供兼容。

### Antigravity

在桌面端 Customizations 选择本地插件目录，或在仓库根目录执行：

    agy plugin validate .
    agy plugin install .
    agy plugin list

Antigravity 使用 .antigravity-plugin/plugin.json，校验器会报告根 plugin.json 被专用清单覆盖。也可将完整插件目录放在目标项目的 .agents/plugins/ 下，仅供该项目使用。参见 [Google 本地插件文档](https://antigravity.google/docs/plugins/)。

## 用法

- 「对附件做匿名同行评审。按需独立检查方法、引文、图表和数字，输出编辑部保密意见及作者意见。」
- 「把 Word 稿式（3）的分母改为 2m₀，保留式号和交叉引用，另存修订稿。」
- 「将表 1 按两行表头改为三线表，保留表题、列宽与数据。」

快审可用单代理。完整稿有独立审查方向时，Codex 调用当前客户端可用的原生子代理，Antigravity 可用包内的只读角色。主代理复核证据并合成审稿建议。匿名审稿只读原稿。授权后的文档编辑另存 DOCX。

### Word 本地命令

需要 Python 3.10+ 与 lxml。可在自己的 Python 环境里运行：

    python -m pip install -r requirements.txt

从仓库根目录执行：

    python skills/academic-docx-editing/scripts/docx_workbench.py inspect tests/fixtures/synthetic-word-input.docx
    python skills/academic-docx-editing/scripts/docx_workbench.py replace-equation tests/fixtures/synthetic-word-input.docx formula-edit.docx --number 3 --part denominator --omml-file tests/fixtures/denominator.xml
    python skills/academic-docx-editing/scripts/docx_workbench.py three-line-table formula-edit.docx final-edit.docx --caption 1

公式支持单个原生 OMML 对象。也可用 --mathml-file 传入 Presentation MathML，由本机可信的 Office MML2OMML.XSL 转换。命令拒绝覆盖文件或修改同号歧义对象。检查报告 REF/PAGEREF 书签状态、可疑的 REF 显示缓存和纯文本引用候选。需要重新计算页码时，请在兼容的文字处理程序中刷新对应的域。详情见[公式](skills/academic-docx-editing/references/word-equations.md)和[三线表](skills/academic-docx-editing/references/three-line-tables.md)。

## 验证与来源

运行 python -m unittest discover -s tests -v。另见[合成稿匿名评审试跑](tests/validation/anonymous-review.md)和[平台与文档验收](tests/validation/compatibility.md)。

中文 SCI/IMRaD 框架保存在 ARS 原有相对路径。ARS 使用用户安装的 0.1.8 基线，匿名评审入口由此插件扩展。ARS 归 [Cheng-I Wu 与项目贡献者](https://github.com/Imbad0202/academic-research-skills) 所有。许可证和依赖来源见 [NOTICE](NOTICE.md)。
