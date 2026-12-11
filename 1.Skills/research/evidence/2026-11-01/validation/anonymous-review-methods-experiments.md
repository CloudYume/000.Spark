# 方法与实验试用产物的匿名化评议

2026-11-01。评议者未参与这16项技能的编写，不按作者身份打分。以“组A=methods目录、组B=experiments目录”指代产物来源。评议并非双盲实验：路径与研究案例仍可见；也不将多人重复阅读同一稿件当独立科学证据。

## 实际读取与复核

组A：8个research-*.md及其所指的`D:/Code/Agentic AI/manuscript/source/manuscript/sections/methods.tex`（本轮完整读取核心约165行）。组B：8个research-*.md、analyze-runs.py、aggregates.csv、paired-comparisons.csv；另回查真实项目tab-generalization.tex与tab-proxy.tex。已用写作组独立计算脚本重算同一合成runs.csv的六个风险均值，结果一致。未重训任何模型，未回溯真实项目原始run，未对近邻全文进行新颖性重新检索。

## 总体判断

16项产物实际完成了相应工作，而非只有“应该如何做”的目录：问题候选与停止条件、近邻差距、量词/假设卡、机制与接口、数学反例、训练推理表、Methods片段、测量协议、实验矩阵、公平账本、消融诊断、迁移矩阵、失败补采、统计计算及结果冲突台账。合成例与真实项目没有冒充已执行训练。已有一项跨组版本歧义需要在最终汇总中消除。

## 需修正：同名“当前方法”对应不同实存版本

位置：组A research-method-analysis.md标题“当前response-credit方法”；research-method-writing.md标题“当前信用分配正文”等“现稿”措辞。所读实际是：

- A源：`D:/Code/Agentic AI/manuscript/source/manuscript/sections/methods.tex`；SHA256 `a4492983f6cde5bceca3d2fba848992881b1a4db19ebe45548d6412e7a6762e2`。基础项在M\D，决策项在D，两位置集合互斥。
- 写作组另用B源：`D:/Code/Agentic AI/writing/v1/method.tex`；SHA256 `2045233d8b422330205ea68261d6dbbc1971c70749f523e48f9e2a369fcd96df`。基础项在M，另加决策项，明确存在决策位置双项。

两者文本与公式不同，组A对A源的分析没有因此失效；但若总报告把两组结果共同标为“当前方法已一致验证”，就会把互斥与重叠两个不同目标混为一谈。最低修正：每个真实应用标题标指定路径/版本，在总报告给版本映射；涉及gamma=0时保留共同结论“匹配增量去除而非全部梯度去除”，不把A源的“不重复基础项”推广到B源。没有必要擅自统一或改写论文。

## 逐项实用性评议

| 产物 | 实际完成与关键检查 | 限制/判定 |
|---|---|---|
| A question-discovery | 候选排序、6小时资源与pilot/停止；旧漂移路线与response分开 | 可用；旧近邻来自历史审查而非当前检索，已标明 |
| A novelty-positioning | 本地三项近邻反驳first，旧MED/CoBRA/SKILL0覆盖收窄 | 有界可用，不是全网创新认证 |
| A hypothesis-formulation | 区分普遍/存在/频率/干预；不伪称预注册 | 可用；效应门槛声明本轮规划，未倒签 |
| A method-analysis | 两阶段输入、数值例、gamma=0与q歧义 | 可用；需上文版本标识修正 |
| A method-design | 维度、参数量、BCE、划分、搜索与6小时停止 | 可执行候选；没有真实logits所以未执行 |
| A math-audit | 任意shift覆盖反例、奖励全概率与学习外推分离、共享梯度反例 | 反例针对明确源稿成立；未替代原文所有数学检查 |
| A training-inference | 信息时间表、zero-call/预算、EMA顺序及在线q | 方案闭环及缺项明确，没有把proxy-z当全状态 |
| A method-writing | 合成完整Methods与真实源有界替换段 | 真正成稿，缺实现细节放稿外；需版本标识 |
| B measurement | 分母700、seed/案例分开、proxy Prec/Cov总体分离 | 可用；未把74.6%覆盖外推全体准确率 |
| B experiment-design | 主张矩阵、matched arms、实际预算削减与记录规范 | 可执行计划，不冒称现有日志来自该协议 |
| B baseline-fairness | 管线效应vs结构效应、派生标签vs新增独立信息、episode/time两账 | 可用；成本差已回算，原始耗时未核 |
| B ablation | 额外标签、先验、阈值与目标替代解释；gamma控制 | 有区分性的下一轮设计，不把急性屏蔽当重训消融 |
| B generalization | 均值差、冻结与重校准分开，真实负迁移 | 源表支持，配置层冻结承诺仍待核 |
| B failure-analysis | 聚合失败与未知原因分开，不编造三题伤害集合 | 完成有界失败分类和补采方案；不能声称案例诊断已完成 |
| B statistics | 实际标准库计算、5配对seed、32符号翻转、Holm、零宽区间限制 | 与独立均值一致；独立seed/对称性是条件，非从CSV证明 |
| B results-audit | 原日志链、热图分母、真实5项源级冲突 | 实际核对且分层；不将舍入差64.375/64.37误判造假 |

## 固定tau与70%覆盖：保留证据缺口

fixture只给700/1000接受计数和“源校准tau冻结”的目标，没有逐题分数、tau或执行代码。这既不能证明发生目标域调阈值，也不能证明没有。各组产物正确区分observed coverage与冻结阈值协议。最终验收应把此项保留为实现来源待核；不能修改fixture使记录看似自然满足协议，也不能直接据恰70%就定性为泄漏。

可核最小补证是每域、每seed的tau来源/数值、score、accept与选择代码。如果固定tau真的给出700接受，记录该事实；如果测试取分位选700，主结果改称固定覆盖诊断，冻结部署结果另运行并报告实际覆盖。聚合数字自洽并不解决这一程序问题。

## 完成边界

本评议确认产物实际存在、主要推理和合成描述计算可复核；不确认真研究日志、模型性能或全文近邻覆盖。源稿版本明确后，16项可作为作者试用与同行交叉审查证据；不应汇总为双盲用户测试或全学科适用认证。
