# research-baseline-fairness 实际试用

2026-11-01读取独立入口与工作案例，完成下列比较账本。输入`fixtures/controlled-study.md`和`runs.csv`。

## 合成任务的公平性判定

|臂|实际权限/预算|可回答问题|未确定项|
|---|---|---|---|
|max_softmax|冻结f，阈值需校准|现有简单选择器表现|使用了多少带标签校准、调参次数|
|temperature scaling|同f，拟合温度和阈值|低复杂度校准是否已足够|本批没有该臂日志，不能补分数|
|linear_matched|fixture指定为同标签/预算简单校准器|与MLP的函数族差异|需配置确认实际样本ID、步数、调参权限|
|mlp_extra_labels|比原始baseline多用标签|当前完整pipeline的比较|额外标签数量和来源未给，不能估成本|

因此MLP vs softmax域内−1.8000pp是管线差，不能孤立归因MLP结构；同标签线性与MLP域内差−0.7143pp、目标域反而+0.2857pp。只有fixture所称标签/预算匹配在实际配置中确认后，后一对比才支持结构层面的解释。错误目标e若由同一y和冻结f确定计算，并没有新增独立人工标签；应计入转换计算和监督结构，不能自动称“额外标签信息”。fixture额外标签是给定具体事实，数量缺失另记。

下一轮预算对齐：以相同校准样本ID、相同源域调参集和次数、相同冻结logits为第一张机制表；另一张实用表在总GPU时间/标签预算约束内允许各法推荐设置。原始softmax可不需要g训练，允许在总预算内合理校准，但不能接触目标测试y。GPU训练、生成logits、调参、阈值选择和在线时延分开计账。目标域coverage=70%目前无法确认如何达成，需冻结tau记录。

## 真实项目应用：episode匹配不等于所有费用匹配

只读`D:/Code/Agentic AI/manuscript/source/manuscript/tables/tab-cost.tex`行13–23、29–33；`sections/experiments.tex`行15。GRPO和OursE均列512 episodes/update且配对计入该总数，这是采样预算的一项对齐；OursE还有配对流程，OursP还有额外scorer passes，墙钟分别19.32/21.90/23.25h。由表重算OursE相对GRPO多2.58h（13.35%），OursP多3.93h（20.34%），不应写成完全同计算成本。

已完成基线账本缺口：每episode长度/token、额外z标签/金标权限、scorer pass成本、超参搜索次数、有效辅助rollout长度、失败重试。本表列数字尚未追到原始运行。下一步最小控制是在同标签和相同总时间两种口径各对比强简单支持规则监督，不能用相同512直接推断纯信用结构效应。

交叉审查反馈：实验skill作者已收到“派生错误目标不自动增加独立标签信息”的具体修正建议。
