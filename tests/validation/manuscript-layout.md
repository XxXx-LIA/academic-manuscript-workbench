# 版式案例验收

## 合成任务

准备一份尚无指定模板的 A4 工程类 Word 初投稿，同时制作跨栏科研插图。手稿需要能引用连续行号。图 A 是 180 mm × 130 mm 的四联图，横纵间距均为 6 mm，无外边距。图 B 是 190 mm 宽的独立图源，最小字为 9 pt，曲线为 1.25 pt，以 160 mm 宽插入。比较出版预览时使用 180 mm 版心。

## 按技能得出的排版方案

| 检查 | 结果 |
|---|---|
| 初投稿 | A4 两侧各留 25 mm，单栏正文宽 160 mm。连续行号用于审稿定位。确认目标期刊后，重新核对该阶段和文件类型的要求 |
| 双栏预览 | A4 两侧各留 15 mm，版心 180 mm。5 mm 栏间距时每栏 87.5 mm，若为双栏行号把间距调到 10 mm，每栏变成 85 mm |
| 图 A | 各面板外框为 87 mm × 62 mm。独立题注解释 (a)–(d)。面板含轴标签和图例，不能把 87 mm 全给绘图区 |
| 图 B | 稿内 160 mm 对应源宽的约 84.21%，9 pt 和 1.25 pt 分别变为约 7.58 pt 和 1.05 pt。按缩小效果检查可读性，保留 190 mm 图源 |
| 位图 | 图 A 若以全宽和 1000 dpi 作为线稿位图导出，最小值按上整计算为 7087 × 5119 px。稿内图 B 以 160 mm 和 500 dpi 计算至少为 3150 px 宽 |
| 核对定位 | 用最终提交版 PDF 查看跨栏和跨节的行号连续性，回复信用该版本的行号。图内用子图编号定位 |

计算由布局脚本和 test_layout_calculator.py 核验。此案例验收覆盖规则选择、尺寸和缩放，实际稿件仍须查看导出的页面。

## WPS 导出实测

另有一份实际导出案例，使用单栏标题、双栏正文、通栏四联图和跨页连续行号。Windows WPS Office 12.1.0.26885 首次导出的右栏行号出现首位裁切。约 12 mm 栏间距与约 1.5 mm 的行号距离组合通过复验，两页顺序为 1–21 和 22–40，180 mm 宽的组图与题注同处第 1 页。

[验收 DOCX](../../skills/academic-manuscript-layout/assets/wps-double-column-proof.docx) · [验收 PDF](../../skills/academic-manuscript-layout/assets/wps-double-column-proof.pdf) · [排查步骤](../../skills/academic-manuscript-layout/references/wps-line-number-clipping.md)
