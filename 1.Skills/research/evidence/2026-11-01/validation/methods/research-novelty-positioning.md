# 实际试用：创新核查与定位

执行日期：2026-11-01。使用research-novelty-positioning入口；本次只做本地资料有界定位，没有完成实时检索或近邻全文复核。

## 合成项目：直接比较与定位

实际来源fixtures/local-literature.md，提供真实出版物元数据及测试用简述。其支持范围限于简述，不用来断言原文未覆盖某技术细节。

| 主张/近邻 | 已知覆盖 | 本项目可比较差异 | 需要的证据与判断 |
| --- | --- | --- | --- |
| “首次可靠拒答” / Geifman & El-Yaniv 2017 | 选择性分类与风险–覆盖权衡 | 当前为冻结分类器上由错误标签学习logits风险头 | 任务本身已有；删首次主张，需读全文判断结构差异 |
| “神经校准全新” / Guo et al. 2017 | 现代网络校准，包含温度缩放 | 学习错误概率与温度缩放的目标不同 | 需同数据预算比较选择风险，不能把目标不同等同优越 |
| “任意shift稳健” / Ovadia et al. 2019 | 分布偏移下不确定性评估 | 本项目仅两个域且shift结果退化 | 删除普遍主张；定位为特定偏移经验边界 |
| “MLP结构带来提升” / 同标签线性头 | fixture已有等监督替代 | 非线性 vs 线性映射 | 核配置、预算与同seed差异；与maxsoftmax对比不能隔离结构 |

最强重合反驳：“你做的就是选择性分类中一个有监督风险评分器。”现有资料不足以反驳其结构新颖性覆盖，必须接受任务与基本机制不是新概念；剩余可研究的是有限预算下等监督结构作用及迁移边界，尚不是新颖性结论。

收窄后的可用定位段：

> We study supervised risk calibration for a frozen classifier under a limited calibration budget. Our analysis compares a nonlinear risk head with a linear head using the same error labels and evaluates the transfer of source-selected thresholds to a shifted domain. The aim is to separate the value of supervision from model capacity and to identify the conditions under which calibration improves selective prediction.

该段是研究目的，不声称已证明MLP优越。后续原文检索应覆盖selective prediction、failure prediction、confidence scoring、post-hoc risk estimation，先核直接同输入/目标的方法；找到完整重合时转向诊断研究或停止结构创新路线。

## 真实项目：工具漂移候选贡献收窄表

实际读取research-notes/reviews/literature-second-review-and-manuscript-revision-notes.md §1–4，该文件给出2026-10-10助手核查的版本/位置；本轮没有重新下载原文。

| 近邻（报告中的版本） | 历史核查已记录的覆盖 | 尚可提出的区别 | 定位变化 |
| --- | --- | --- | --- |
| MED 2602.01334v2，§3.1–3.3 | 同checkpoint tool-free/tool-available收益漂移与Mass×Policy×Quality分解 | fixed forced intervention与完整净成本 | 删“首个研究训练期工具价值漂移”；区别仍需新增预测或决策价值 |
| CoBRA 2609.00967v1 | 在线counterfactual margins与工具边界 | 重开决策或条件形状理论 | 不再把其描述为永久静态必要性标签；闭环比较需强基线 |
| SKILL0 2604.02268v2 | 动态helpfulness与课程、经验rise-then-fall | 固定工具/成本条件下可检查的解析条件 | 不把所有动态课程都归为单调撤除；理论与经验范围分别表述 |
| OTC-PO 2504.14870v2 | 调用效率与惩罚 | 允许重开的训练课程 | 递增惩罚不等于永久关闭；对照需按实际算法定义 |

保留的候选定位：在已有动态工具价值研究之上，研究固定干预的成本交叉条件以及可逆课程是否在计入probe费用后产生新增收益。其理论与实验尚须完成；“发现动态、配对分解”本身不足为创新。本表仅适用于历史tool-value-drift路线，不借该表宣称当前response-credit全部近邻已核。

## 试用判断

完成差距表、最强反驳、删改主张与可用定位段。技能未诱导“没搜到即首创”。当前缺文献全文，结论按本地证据收窄，不能当成最终新颖性认证。


## 指定版本

本项真实项目产物使用`D:/Code/Agentic AI/research-notes/reviews/`下的`literature-second-review-and-manuscript-revision-notes.md §1–4`，均为2026-10-10历史研究路线材料。这里没有把旧工具价值漂移选题与其他目录的响应信用稿混为同一当前版本；本轮读取源的SHA256记录在math-check.json。
