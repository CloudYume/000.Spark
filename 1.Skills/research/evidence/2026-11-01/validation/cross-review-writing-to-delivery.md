# 写作/文献组对图示与交付组的交叉审查

2026-11-01，独立于父组编写者的入口审查；非完整盲测。实际读取8个SKILL.md：research-framework-design、research-editable-figure、research-result-visualization、paper-adversarial-review、paper-feedback-revision、paper-cover-letter、paper-submission-consistency、paper-production-layout；另读editable-figure/cover-letter历史、feedback-revision/production-layout工作案例。本次没有实际调用绘图与排版工具，因此不报告文件制作通过。

8项入口未发现阻断独立执行的缺失，也未发现把历史页号、配色、固定论文尺寸、作者姓名或投稿信页数泛化为新任务默认。具体判断如下。

| Skill | 已检查的关键决策 | 审查结果 |
|---|---|---|
| research-framework-design | 区分训练标签、在线输入、数据流与更新；构思后继续已授权制作 | 入口足以独立给节点/边/几何规格；不是只指向总skill |
| research-editable-figure | 保护对象、真实页序、连接端点、候选渲染及同文件交付 | 保留历史纠正链且没有永久保护第五页；不把“讨论第五页”自动当写入许可 |
| research-result-visualization | 分母、统计单元、汇总输入边界、可重建代码与实际观察 | 适用于结果图，不会误路由到结构图；明确无原始记录也可有界作图 |
| paper-adversarial-review | 最小反例、实现闭环、公平控制、位置/依据/修复 | 审查输出不冒充改稿；明确改稿授权后继续；不以多agent票数决定事实 |
| paper-feedback-revision | 先取原意见/批注，拆原子问题，落实正文和回复 | 真实范围和后续指令优先，不把审校记录直接拼正文 |
| paper-cover-letter | 期刊要求、正式表达、真实声明、来源/资产状态 | 不固定页数、五篇近邻或比较表；未确认作者批准不代填 |
| paper-submission-consistency | 字段权威来源、已确认CRediT更新、upon publication区分 | 不永久保留已解的待定状态，不自动提交或签署 |
| paper-production-layout | 主源/生成器、真实构建、渲染和包内依赖 | 不从CCF推出唯一模板；编译与视觉分别验收 |

## 相邻任务选择试验

- “先想整体方法怎么画，不用做PPT”：framework-design交付构图；editable-figure不抢先写文件。
- “按这个算法做可编辑PPT，并给预览”：framework-design可作内部设计，editable-figure承担成品并调用既有文件工具；不能止于节点清单。
- “把五seed结果画出来，误差条怎么给”：result-visualization先确定独立单元与误差定义，不能将方法流程图当结果。
- “评价这份稿，不改”：adversarial-review交付审查；“按这四条意见改四章”：feedback-revision落实限定章节。
- “摘要语言顺一点”：paper-language-revision；“作者/公开状态与投稿信不同”：submission-consistency；“只写一封信”：cover-letter成稿，不改论文。
- “这段结论机制讲错”：先核方法，discussion/conclusion或feedback完成语义修订；production-layout只负责最终版面，不以排版修事实。

## 可增强项与实际边界

无必须修改的阻断项。建议实际图示/排版试用报告分别保留“包可解析、应用可打开、视觉观察、编辑性”结果，避免生成器成功被汇总成实际PowerPoint打开通过。入口已有这一原则，本建议针对最终验收措辞，不要求新增冗余流程。

投稿信对于虚构期刊不能验证官方scope；应根据明确fixture写测试信并标注指南未核。科学图如果只有预聚合均值，不能新增误差；本包有五seed可画跨seed离散，但共享测试集不支持独立样本CI。这些是试用条件，不是8项技能的缺陷。
