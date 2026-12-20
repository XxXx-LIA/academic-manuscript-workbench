# 学术论文工作台

在 Codex 或 Google Antigravity 里，用自然语言完成从选题、写稿到审稿、修回与学术汇报的工作。工作台包含 **9 个技能**。不需要按顺序执行全部技能，也不需要手动运行脚本才能提问。

[安装与更新](#本地安装) · [按任务选技能](#按任务选技能) · [版式样稿](#版式样稿) · [答辩与会议汇报](#答辩与会议汇报) · [投稿与修回](#投稿与修回) · [本地脚本](#本地脚本)

## 第一次使用

安装后新开对话，附上文件或给出本地路径。说明**你的角色、要检查的范围、能否修改、希望交付什么**。有期刊模板时一起附上。若存在同名独立技能，请在指令中写明“使用学术论文工作台中的……”。

没有现成论文也可以试：打开[双栏 Word 样稿](skills/academic-manuscript-layout/assets/wps-double-column-proof.docx)和[对应 PDF](skills/academic-manuscript-layout/assets/wps-double-column-proof.pdf)，将两份文件一起交给工作台：

> 用学术论文工作台检查这份 Word 与导出的 PDF。先审不改。请分别列出标题、正文、题注、表格和行号的字体，指出是否有替换、裁切、跳号或图题分离。不能检查的项目单独列出。

预期得到逐项对照，能定位到页面和对象。想要改稿时再说：

> 根据上次清单只修正版式，保留原文、公式、引用和修订。另存 Word 副本，若本机能导出就附 PDF，并说明使用了哪个程序、哪些项目仍需复核。

## 按任务选技能

| 你要做什么 | 提供的材料与示例指令 | 预期结果 |
|---|---|---|
| [科研副导师](skills/supervisor-research-mentor/SKILL.md) | 研究问题、现有数据、资源和期限。“评估这个想法的可行性，给出能否定核心假设的最小实验。” | 关键假设、风险、验证优先级；也可指定技术论文或 Benchmark 构思 |
| [找文献](skills/academic-literature-search/SKILL.md) | 主题、年份、范围。“找支持和反驳这一结论的研究，说明检索范围。” | 检索策略、候选文献及筛选理由 |
| [核引文](skills/academic-citation-management/SKILL.md) | 带引文的段落、文末列表、可用原文。“核对编号和 DOI，把存在性与是否支撑观点分列。” | 错配、遗漏、元数据问题及未核实项；仅有题名时不能证明观点 |
| [写作与润色](skills/academic-writing-standards/SKILL.md) | 草稿、证据、目标语言。“按我的中文 SCI 框架重排引言，保留证据边界。” | 修改稿与关键改动理由；也支持投稿附信、审稿回复 |
| [作者自查](skills/paper-draft-audit/SKILL.md) | 初稿、图表或上次报告。“按十五项先审不改，先列影响结论的问题。” | [编号清单](skills/paper-draft-audit/references/personal-standards.md)和[报告格式](skills/paper-draft-audit/assets/audit-report-template.md)；修后可按原编号复核 |
| [匿名外审与复审](skills/academic-research-suite/references/anonymous-review.md) | 允许使用的稿件、评审表、必要补充材料。“分别给出编辑保密意见和作者可见意见。” | 以原文为依据的主要、次要意见和推荐理由；原稿只读 |
| [Word 编辑](skills/academic-docx-editing/SKILL.md) | DOCX、式号或表号、想改的内容。“只替换式（3）的分母，表 1 改三线表，另存。” | 可编辑副本、引用与结构检查结果 |
| [版式验收](skills/academic-manuscript-layout/SKILL.md) | 模板、DOCX、实际导出 PDF、可选图源。“按双栏检查行号、图题、字体和插入后的字号。” | 页面定位、实测差异和修正建议；要改稿请明示 |
| [答辩与会议 PPT](skills/academic-slide-studio/SKILL.md) | 论文、任务书或阶段材料，加上用途、听众和时长。“把这份论文做成 8 分钟会议报告。” | 可编辑 PPTX、离线选版页、逐页演讲备注 |

导师自查侧重构思与投稿策略，十五项自查用于作者逐项复核，受邀外审则以期刊表单为准。使用保密材料前先确认期刊和机构允许所用工具与协作方式；不允许时请勿提交稿件或审稿意见，可用公开或合成材料练习。外审默认只读；在允许的环境下可按需分工核查方法、引文和数字，也可明确要求单代理。

### 还没有明确创新点？

> 用科研副导师的[创新点四问](skills/supervisor-research-mentor/references/innovation-discovery.md)，从我的失败工况和两篇近作的分歧中找方向。先用一句话说清被忽略的洞见，再说明它带来什么差异、为什么可能更好、实现时难在哪里。若看似容易，反查价值、漏检和隐藏缺陷。提出一个能推翻猜想的低成本对照，区分已知事实和待验证解释。

这个入口用于找方向。已有具体方案、数据和时间预算时，再问“是否值得立项”，转入可行性评估。

## 答辩与会议汇报

**先试一份公开论文样稿：** [离线交互选版 HTML](examples/slides/phev-layout-picker.html) · [会议版 PPTX](examples/slides/phev-conference.pptx) · [样稿来源与验收记录](tests/validation/slide-studio.md)

在 GitHub 上请下载文件后打开，仓库预览不会运行选版脚本。试着把第 3 页切换为 B（左表右图），观察备注里的图表指向，再导出 PPTX。输入 `BBCABAAC` 可恢复会议推荐版。两个文件也包含在 v0.6.0 安装包的 `examples/slides/` 目录中。

在新对话里附上材料，指定“使用学术论文工作台的 **academic-slide-studio**”，再选一句：

| 场景 | 可以直接复制的指令 |
|---|---|
| 开题 | 用课题书准备 10 分钟开题。先讲现有方法在哪些条件下失效，再讲研究假设、技术路线、对照实验和进度计划。区分预期结果与已有依据。 |
| 中期 | 对照任务书和实验记录做 12 分钟中期汇报。用三线表列计划、实际与偏差，放大关键曲线，说明如何补齐进度。 |
| 结题答辩 | 用论文和验收指标做 15 分钟结题答辩。逐项对应目标、本人贡献和证据，列出局限，把敏感性分析放到备答页。 |
| 学术会议 | 把论文做成面向同行的 8 分钟会议报告。保留原图、重建数据表，讲清基准、增益与边界。每页给三种版式和演讲备注。 |

**怎么选版？** 先看推荐 PPTX，或用 Edge / Chrome 打开随稿的离线 HTML。选择全稿预设，再点某页的 A/B/C 缩略图混选。左右键翻页，数字 1/2/3 换版，点击大图放大，支持撤销。浏览器允许时自动记住选择。保留选版编号，可在同一份 HTML 输入编号复现，再点“导出 PPTX”。**场景预设只换布局**；要把会议稿改成开题稿，请让工作台按开题目标重新组织材料。

**怎么编辑？** 默认白底、深蓝、微软雅黑加粗、右下页码。标题和引导栏无外框。正文直接写在形状里，选中后用“设置形状格式”改线条、填充或内边距。紧凑三线表可逐格改数值；论文原图保留为图片。讲稿和出处在 PowerPoint 备注区。导出的修改不会回写到 HTML，建议先选版再精修。

生成离线选版页需要 Python、lxml、Windows PowerShell 和桌面版 PowerPoint，查看已有选版页无需安装这些工具。HTML 包含原始素材、备注和备选页，按原稿保密要求保存。参见[四类汇报的内容区别](skills/academic-slide-studio/references/scenes.md)和[制作与复现步骤](skills/academic-slide-studio/references/production.md)。

## 版式样稿

[Word](skills/academic-manuscript-layout/assets/wps-double-column-proof.docx) · [WPS 导出 PDF](skills/academic-manuscript-layout/assets/wps-double-column-proof.pdf) · [复现和验收](tests/validation/manuscript-layout.md) · [右栏行号裁切排查](skills/academic-manuscript-layout/references/wps-line-number-clipping.md)

- **先选版式。** 默认 A4，单栏、双栏上/下/左/右均为 1.2 cm。单栏或跨栏宽 186 mm；双栏借用 [Elsevier 3p 栏距](https://mirrors.ctan.org/macros/latex/contrib/elsarticle/elsarticle.dtx)约 8.44 mm，每栏约 88.78 mm。仅为工作台看图预设，投稿时以具体期刊模板为准。
- **第 1 页看图。** 图片段落应用“图表定位”，居中、零缩进；原生表格还要在表格属性里设居中。图 1 宽 186 mm，若整体缩成一栏，9 pt 刻度只剩约 4.30 pt，建议拆图或保留跨栏。第 1 页行号 1–29，第 2 页 30–56。
- **第 2 页看公式和十种快捷样式。** 正文五号 10.5 pt，题名 16 pt，一至三级标题 14/12/11 pt，题注和表内文字 9 pt。中文正文宋体、标题默认黑体可换，英文与数字 Times New Roman，数学符号保留数学字体。
- **动手插入公式。** 单栏或跨栏选“公式定位（通栏）”，左右栏内选“公式定位（双栏内）”。按 Tab → 插入原生公式 → 退出公式 → 按 Tab → 添加带括号的式号。公式对准当前栏中心，编号对齐右边。分栏变化后切换样式，非默认宽度按[实际栏宽重算制表位](skills/academic-manuscript-layout/references/manuscript-and-line-numbers.md)。
- **看图源和印刷尺寸。** 图内文字不会随 Word 正文字体变动。[学术绘图工作室](https://github.com/XxXx-LIA/academic-figure-studio)为独立可选插件；未安装时仍能检查可见图文与插入尺寸。只提供 PDF 无法证明原图可编辑或达到规定分辨率。

## 投稿与修回

1. **初投**：提供论文、目标期刊及已确认声明。可说：“写英文 Cover Letter，信息放左上角，不加校徽，突出有证据的贡献，未确认声明留空。” [Word 模板](skills/academic-docx-editing/assets/cover-letter-template.docx) · [PDF 预览](skills/academic-docx-editing/assets/cover-letter-template.pdf)
2. **修回**：提供编辑与审稿人原意见、修订稿及最终带行号 PDF。可说：“按原顺序起草 Response Letter，对照修订稿逐条核实改动与行号；没做的不要写成已完成。” [Word 模板](skills/academic-docx-editing/assets/response-letter-template.docx) · [PDF 预览](skills/academic-docx-editing/assets/response-letter-template.pdf)
3. **复核**：把上次的问题清单和新版本一起提供。对自己稿件使用作者自查；受邀复审按[结构化审稿清单](skills/academic-research-suite/references/structured-review-guidance.md)区分原创研究与综述，逐条说明已解决、部分解决和仍缺证据的内容。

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

### 安装后怎么确认

- Codex：在终端运行 `codex plugin list --marketplace academic-workbench-local --json`，检查插件名、版本、installed 与 enabled。新对话中请工作台列出可用技能，核对上表；不要以同名独立技能的存在作为插件已启用的证据。
- 若仍是旧版，确认安装源指向更新后的插件根目录，而非旧解压目录。不要直接改缓存。仅修改源码不会自动证明桌面端已切换版本。
- 只需阅读规则和写作建议时不用安装下列 Python 依赖。实际导出需要兼容的排版程序和字体；没有渲染器时只能做结构检查。

## 本地脚本

以下命令在插件根目录执行。版式计算器只做尺寸换算，不修改文档，也不判断是否符合某本期刊。

```bash
python skills/academic-manuscript-layout/scripts/layout_calculator.py columns --page 210 --left 12 --right 12 --gap 8.44
python skills/academic-manuscript-layout/scripts/layout_calculator.py grid --width 180 --height 130 --gap-x 6 --gap-y 6
python skills/academic-manuscript-layout/scripts/layout_calculator.py artwork --source-width 190 --placed-width 186 --font 9 --dpi 500
```

上述结果分别为每栏 88.78 mm、面板外框 87 × 62 mm、缩放后字号约 8.81 pt。第二个是独立计算示例，不是样稿图的高度。

### Word 本地命令

需要 Python 3.10+ 与 lxml。可在自己的 Python 环境里运行：

    python -m pip install -r requirements.txt

从仓库根目录执行：

    python skills/academic-docx-editing/scripts/docx_workbench.py inspect tests/fixtures/synthetic-word-input.docx
    python skills/academic-docx-editing/scripts/docx_workbench.py replace-equation tests/fixtures/synthetic-word-input.docx formula-edit.docx --number 3 --part denominator --omml-file tests/fixtures/denominator.xml
    python skills/academic-docx-editing/scripts/docx_workbench.py three-line-table formula-edit.docx final-edit.docx --caption 1

公式支持单个原生 OMML 对象。也可用 --mathml-file 传入 Presentation MathML，由本机可信的 Office MML2OMML.XSL 转换。命令拒绝覆盖文件或修改同号歧义对象。检查报告 REF/PAGEREF 书签状态、可疑的 REF 显示缓存和纯文本引用候选。需要重新计算页码时，请在兼容的文字处理程序中刷新对应的域。详情见[公式](skills/academic-docx-editing/references/word-equations.md)和[三线表](skills/academic-docx-editing/references/three-line-tables.md)。

## 验证与来源

导师技能收录的上游材料含 CC BY-NC-SA 4.0 等许可和非商业限制，详见[来源记录](skills/supervisor-research-mentor/SOURCE.md)。

运行 python -m unittest discover -s tests -v。另见[合成稿匿名评审试跑](tests/validation/anonymous-review.md)、[平台与文档验收](tests/validation/compatibility.md)和[版式案例验收](tests/validation/manuscript-layout.md)。

中文 SCI/IMRaD 框架保存在 ARS 原有相对路径。ARS 使用用户安装的 0.1.8 基线，匿名评审入口由此插件扩展。ARS 归 [Cheng-I Wu 与项目贡献者](https://github.com/Imbad0202/academic-research-skills) 所有。许可证和依赖来源见 [NOTICE](NOTICE.md)。
