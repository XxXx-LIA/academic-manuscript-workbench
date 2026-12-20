# v0.6.0 交互选版样稿验收

样稿：[离线选版 HTML](../../examples/slides/phev-layout-picker.html) · [可编辑 PPTX](../../examples/slides/phev-conference.pptx)

以 [Shi 等，Processes 2022, 10(9), 1831](https://doi.org/10.3390/pr10091831) 为材料。图表依据 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，改编说明见 [NOTICE](../../NOTICE.md)。第 8 页是延伸验证建议，并非论文已完成的实验。

## 在本机复查

1. 下载 HTML 后用 Edge 或 Chrome 打开，无需联网。切换右上角的全稿预设：开题 `AABBAACA`、中期 `CBABBBAB`、结题答辩 `BACACABC`、学术会议 `BBCABAAC`。四种预设只重排这一份样稿，制作新汇报时需按[听众与阶段](../../skills/academic-slide-studio/references/scenes.md)重新编写内容。
2. 第 3 页依次尝试 A、B、C。B 的表在左侧、图在右侧，讲稿指向也应变化。试用撤销、刷新和输入编号 `ABCABCAB`，导出混选稿。
3. 输入 `BBCABAAC`，导出会议推荐版。与仓库中的 PPTX 比较时按 ZIP 成员内容比对，容器时间戳与压缩方式可以不同。
4. 用 PowerPoint 打开副本，检查标题和导航无外框、正文为带边框的原生形状。编辑第 2 页正文及第 3、5、8 页三线表的首尾单元格，另存并重开。原论文图为嵌入图片，不能像原生表格那样直接改数值。

## 实测范围

- Windows 本地 Codex 安装目录运行新技能脚本。PowerPoint 后台渲染 8 页 × 3 种布局，检查文字及单元格边界，未检出越界。
- 离线 Chromium 验证逐页选版、放大、撤销、刷新、编号复现与下载。四个预设和一个混选稿的 82 个包成员分别与同编号脚本输出一致。
- 在 PowerPoint 中复开会议稿及混选稿。两份各有 5 个分节（含封面）、28 个章节导航链接、6 张论文图片、3 张原生表格和 8 页演讲备注。标题或导航等 54 个文字形状无边框，正文等 42 个文字形状有边框。正文和表格编辑后保存、重开、回读通过。
- 未验证 WPS、Keynote 或网页版 PowerPoint 的渲染。HTML 为自包含示例，不需要上传材料。
