# 首版验收

| 验收内容 | 结果 |
|---|---|
| Codex CLI 0.174.0-alpha.17 | 隔离配置中添加本地 Marketplace、安装插件并确认显示为 enabled |
| Antigravity CLI 1.5.28 | 校验专用清单，零错误，隔离配置中实际安装并列出五项技能及三个角色。根清单被覆盖是两个客户端共用仓库时的预期提醒 |
| 匿名评审 | Codex 三个真实子代理分别试审，主代理核对并综合。见[验收记录](anonymous-review.md) |
| 编号公式 | 样稿含两条原生公式。式（3）分母由 m 改为 2m₀，式（2）、SEQ 编号和 Eq3 书签保留。自动化检查覆盖整式、分母、重复编号、已有目标、断链及缓存不符 |
| 交叉引用 | DOCX 中简单 REF 与分段复杂 PAGEREF 域保留。通过本机 WPS 12.1（Word.Application 兼容接口）打开并更新，结果为 3 和 1，两条公式仍由原生 Math 对象识别 |
| 三线表 | 保留表题、文字、数据和列宽，样稿渲染显示顶线、表头分隔线与底线 |

[修改前 DOCX](../fixtures/synthetic-word-input.docx) · [修改后 DOCX](../fixtures/synthetic-word-verified.docx) · [最终渲染](word-render.png)

实际运行覆盖 CLI 本地安装、Codex 审稿协作、DOCX 结构和 WPS 可视验收。桌面界面的操作和 Antigravity 登录后发起审稿没有纳入本次验收。Microsoft Word 桌面打开和计算域也需单独测试。本次只用了合成样稿。
