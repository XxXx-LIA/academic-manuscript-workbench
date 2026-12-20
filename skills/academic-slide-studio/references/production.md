# 制作与验收协议

在单独工作目录操作，只用可信、无宏、无外部依赖的 PPTX 母稿。脚本只排版已创作的原生对象，不从论文自动猜测数据。优先使用演示文稿技能制作母稿，随后用以下命令生成选版包。Python 3.10+、lxml；全量预览需 Windows 桌面版 PowerPoint 和允许执行本地脚本的 PowerShell。脚本路径相对本技能根目录，输出目录须不存在。

1. 采用 1280 × 720 px 画布。母稿中标题命名 Title、Subtitle、Panel heading，导航命名“章节导航 章节名”或 Nav:章节名。保留可跳转链接。正文为原生矩形，同一个对象内写文字；使用无合并的单表头 PowerPoint 表格，表字黑色。解组参与排版的对象，显式写出位置和尺寸。备注正文第一段为 Notes，之后每段一个讲解要点，空两段后写 Sources 和逐条来源。标题加粗，要点与来源用原生项目符号。
2. 执行 `python scripts/picker.py master.pptx` 取得各页形状 ID。为每页设计三种可读布局。编写 UTF-8 JSON，例中第 2、3 号为一页上的两个说明形状，A 沿用母稿左对齐，B、C 改位置。实际制作时依照对象 ID 和内容替换，不能照搬数字。

```json
{
  "title":"示例报告","scene":"conference",
  "presets":{"proposal":"A","midterm":"B","final":"A","conference":"C"},
  "pages":[{"title":"研究问题","layouts":[
    {"title":"问题在左"},
    {"title":"证据在左","objects":{"2":{"box":[660,120,560,280]},"3":{"box":[40,120,560,280]}}},
    {"title":"上下对照","objects":{"2":{"box":[40,120,1200,210]},"3":{"box":[40,350,1200,210]}}}
  ]}]
}
```

3. 按放映顺序填写 pages。每个布局独立从母稿开始，不继承前一个布局。box 为 [左,上,宽,高]，单位 96 dpi 像素；图片等比缩放。文字可加 align（l、ctr、r）。表格可设 `"cols":[320,260,220],"rows":[46,43,69]`，尺寸按列宽与行高合计，长文字明确指定足够行高。每种布局可设 `"directions":{"左图":"右图","右表":"左表"}`，仅匹配备注中完整的文字片段，避免互相替换。每个预设每页一位 A/B/C，分别挑选，不改变事实。
4. 生成推荐稿与 HTML：`python scripts/picker.py master.pptx --plan plan.json --out review --render`。对每个候选稿在 PowerPoint 中只读渲染、测量文字边界，越界则修复后用新目录重试。核对 review/selected.pptx、review/picker.html；其他文件留作构建过程文件。另存母稿与 plan.json 以备复现。仅重建编号时：`python scripts/picker.py master.pptx --plan plan.json --out replay --code C`，多页请改为完整编号。无 --render 只输出 PPTX。
5. 逐页检查原图四边、字号、标题导航无线、正文边线、页码、表值、讲稿方向。离线打开 HTML，试切预设、逐页混选、撤销、刷新、编号输入和下载。比较下载与同编号重建稿的每个压缩包成员内容，不比较 ZIP 时间戳。在 PowerPoint 复开，检查章节跳转、备注来源，复制后改表格首尾单元格和一个正文形状，保存再打开确认。HTML 不回读导出后的修改。
