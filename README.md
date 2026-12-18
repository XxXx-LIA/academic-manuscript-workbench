# 学术论文工作台

将八项学术技能安装到 Codex 或 Google Antigravity。工作台提供匿名审稿、科研导师式指导、Word 原生公式替换、三线表，以及工程类论文的投稿排版和科研插图检查。

| 技能 | 功能 |
|---|---|
| paper-draft-audit | 个人十五项写作自检、初稿审核与修改后复核，按图号联动学术绘图工作室 |
| academic-research-suite | 匿名初审、复审、编辑建议及原有 ARS 流程 |
| academic-docx-editing | 编辑副本、公式与引用检查、三线表、版式验收 |
| academic-writing-standards | SCI/IMRaD 写作、学术表达、作者回复 |
| academic-citation-management | 引文与参考文献、元数据和格式 |
| academic-literature-search | 文献发现、筛选与来源评价 |
| academic-manuscript-layout | 单栏审稿与双栏出版预览、连续行号、框图、曲线图、多子图与图源交付 |
| supervisor-research-mentor | 基于 Supervisor-Skills 的选题评估、研究设计、写作和投稿前自查，按需调用 |

导师技能收录的上游材料采用 CC BY-NC-SA 4.0 等许可，含非商业限制；来源、改动及独立许可详见[来源记录](skills/supervisor-research-mentor/SOURCE.md)。它与原有文献、写作、审稿功能部分重叠，以按需路由互补，不替换原有技能。

## 个人初稿审核

输入「用 $paper-draft-audit 按十五项标准审核初稿，先审不改」。查看[十五项标准](skills/paper-draft-audit/references/personal-standards.md)和[报告模板](skills/paper-draft-audit/assets/audit-report-template.md)。图件专项由另行安装的[学术绘图工作室](https://github.com/XxXx-LIA/academic-figure-studio)提供统一标准。未安装时仍可审核正文及可见图文关系。

## 本地安装

克隆此公开仓库，或从 [GitHub Releases](https://github.com/XxXx-LIA/academic-manuscript-workbench/releases) 下载并解压插件 ZIP。两个平台共用技能文件。若本机还装有同名独立技能，可在对话中明确选择插件来源的技能。

### Codex

在仓库根目录执行：

    codex plugin marketplace add .
    codex plugin add academic-manuscript-workbench@academic-workbench-local
    codex plugin list

已安装旧版时，更新本地目录后再次运行 `codex plugin add`，并在新对话中确认发现新增技能。

也可重启桌面端后，在插件目录的「学术论文工作台（本地）」来源安装，然后在新对话使用。根 plugin.json 是可移植清单，.codex-plugin/plugin.json 提供兼容。

### Antigravity

在桌面端 Customizations 选择本地插件目录，或在仓库根目录执行：

    agy plugin validate .
    agy plugin install .
    agy plugin list

已安装旧版时，用新版目录重新运行 `agy plugin install`。

Antigravity 使用 .antigravity-plugin/plugin.json，校验器会报告根 plugin.json 被专用清单覆盖。也可将完整插件目录放在目标项目的 .agents/plugins/ 下，仅供该项目使用。参见 [Google 本地插件文档](https://antigravity.google/docs/plugins/)。

## 用法

- 「对附件做匿名同行评审。按需独立检查方法、引文、图表和数字，输出编辑部保密意见及作者意见。」
- 「把 Word 稿式（3）的分母改为 2m₀，保留式号和交叉引用，另存修订稿。」
- 「将表 1 按两行表头改为三线表，保留表题、列宽与数据。」
- 「用 academic-manuscript-layout 检查单栏审稿稿和跨双栏 2 × 2 组图，给出插入宽度、小字号和行号的核对结果。」
- 「用科研副导师评估这个想法，指出价值、风险与可行的下一步。」

快审可用单代理。完整稿有独立审查方向时，Codex 调用当前客户端可用的原生子代理，Antigravity 可用包内的只读角色。主代理复核证据并合成审稿建议。匿名审稿只读原稿。授权后的文档编辑另存 DOCX。

版式技能把目标期刊的要求、审稿稿版心及出版图源尺寸分别处理。示例：

    python skills/academic-manuscript-layout/scripts/layout_calculator.py columns --page 210 --left 15 --right 15 --gap 5
    python skills/academic-manuscript-layout/scripts/layout_calculator.py grid --width 180 --height 130 --gap-x 6 --gap-y 6
    python skills/academic-manuscript-layout/scripts/layout_calculator.py artwork --source-width 190 --placed-width 160 --font 9 --dpi 500

WPS 导出的右栏行号被裁切时，可参考[实测排查与修复步骤](skills/academic-manuscript-layout/references/wps-line-number-clipping.md)，并打开[已验证的 DOCX](skills/academic-manuscript-layout/assets/wps-double-column-proof.docx)与[两页导出 PDF](skills/academic-manuscript-layout/assets/wps-double-column-proof.pdf)对照。

### Word 本地命令

需要 Python 3.10+ 与 lxml。可在自己的 Python 环境里运行：

    python -m pip install -r requirements.txt

从仓库根目录执行：

    python skills/academic-docx-editing/scripts/docx_workbench.py inspect tests/fixtures/synthetic-word-input.docx
    python skills/academic-docx-editing/scripts/docx_workbench.py replace-equation tests/fixtures/synthetic-word-input.docx formula-edit.docx --number 3 --part denominator --omml-file tests/fixtures/denominator.xml
    python skills/academic-docx-editing/scripts/docx_workbench.py three-line-table formula-edit.docx final-edit.docx --caption 1

公式支持单个原生 OMML 对象。也可用 --mathml-file 传入 Presentation MathML，由本机可信的 Office MML2OMML.XSL 转换。命令拒绝覆盖文件或修改同号歧义对象。检查报告 REF/PAGEREF 书签状态、可疑的 REF 显示缓存和纯文本引用候选。需要重新计算页码时，请在兼容的文字处理程序中刷新对应的域。详情见[公式](skills/academic-docx-editing/references/word-equations.md)和[三线表](skills/academic-docx-editing/references/three-line-tables.md)。

## 验证与来源

运行 python -m unittest discover -s tests -v。另见[合成稿匿名评审试跑](tests/validation/anonymous-review.md)、[平台与文档验收](tests/validation/compatibility.md)和[版式案例验收](tests/validation/manuscript-layout.md)。

中文 SCI/IMRaD 框架保存在 ARS 原有相对路径。ARS 使用用户安装的 0.1.8 基线，匿名评审入口由此插件扩展。ARS 归 [Cheng-I Wu 与项目贡献者](https://github.com/Imbad0202/academic-research-skills) 所有。许可证和依赖来源见 [NOTICE](NOTICE.md)。
