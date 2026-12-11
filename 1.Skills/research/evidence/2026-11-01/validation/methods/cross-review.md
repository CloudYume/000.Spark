# 方法组八项交叉审查与试用记录

审查者为实验组作者，2026-11-01。实际读取八个SKILL.md入口，另抽读method-design/math-audit案例及question-discovery/training-inference来源，按各入口分别完成八项双材料试用。不是完全隔离上下文的盲测，也不是科研训练复现。

## 实际产物

每项同名Markdown均包含一个合成新项目产物和一个只读真实项目产物：

| Skill | 迁移新课题产物 | 真实项目产物 |
| --- | --- | --- |
| research-question-discovery | Q1–Q3问题卡、优先级、资源/停止条件 | 历史tool-drift三个问题筛选与pilot选择 |
| research-novelty-positioning | 本地近邻差距表、最强反驳、定位段 | MED/CoBRA/SKILL0/OTC-PO有界差距表与改题 |
| research-hypothesis-formulation | 变量、H1–H3、竞争解释、最小验证 | 自身能力/非单调/自然频率/课程收益四类命题 |
| research-method-analysis | logits→error target→risk→threshold完整例 | 当前response-credit的q/z/s/A/决策优势贯穿例 |
| research-method-design | 划分、结构、损失、算法、六小时预算 | 在线不依赖q的候选修复与替代路径 |
| research-math-audit | 任意shift覆盖保证反例与识别缺口 | 聚合优势外推反例、q能力误读、共享梯度反例 |
| research-training-inference-design | 逐阶段信息矩阵与在线伪代码 | 当前稿q代理缺口、EMA时序、零调用/预算分支 |
| research-method-writing | 可粘贴英文Methods成稿 | 指定训练信用范围的完整替换片段 |

## 邻接选择实际检查

“列方向论文”归文献地图，但“有限预算先研究什么”由question-discovery完成；“是否首次”由novelty-positioning给差距判断，RW正文另写。解释既有BCE不添加新模块，另在method-design中给700/300划分、标准化和小头方案，明确这些是本轮设计候选。math-audit给满足前提的反例与成立修正，未把它混成方法设计。training-inference单独追踪标签可见性、状态和梯度，method-writing只将已确认机制写成正文，不用未决设计填平缺口。

这些边界在试用中可操作，未出现必须先加载总skill或必须读取Agentic AI绝对路径才能完成合成任务的依赖。

## 发现与处理

1. 新项目中的“固定70%覆盖”有两层：源域校准目标和实际测试覆盖。入口的假设/时序方法能够发现强保证不成立；试用已交付反例与正文修正。建议后续保留此边界为常用迁移试例，无需改变技能通用任务。
2. 当前真实项目q/z在线依赖、gamma0与共享梯度问题都能被入口引导定位，且在Methods成稿中没有凭空补实现。已将论文、候选设计和未核代码分开。
3. 读到的方法组入口未发现阻碍独立执行的内容错误。来源中部分历史结论是助手审查，试用没有升级为本轮已重新核过的原文/实验。
4. 交叉反馈反向发现实验组baseline-fairness案例把由同y/f派生的e笼统称额外标签；实验组已修正文及案例，明确原始信息/人工标签与派生目标/计算的区别。该修复不是方法组缺陷，记录于此以保存交叉审查闭环。

## 已执行验证与限制

math-check.py实际执行三个反例计算和共享参数梯度例，保存JSON和读入源文件SHA256；同名八项输出非空、内部相对文件与试用结果列表可读。全文检索、真实logits训练、真实模型推理均未执行。输入没有逐题预测，所以未声称做案例级bootstrap或验证两方法错误重叠；当前项目只读，没有替换论文或编译PDF。Markdown Methods是文本写作交付，无需以未执行的LaTeX编译背书。

结论限定为八项已完成跨作者实际任务应用并产出对应材料，未发现当前阻断问题；不推断全部科研情境均已验证。
