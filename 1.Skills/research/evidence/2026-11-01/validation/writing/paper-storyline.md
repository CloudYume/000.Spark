# paper-storyline：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：可执行论证提纲

主线：冻结分类器的最大置信度未必在域变化下保持同一风险排序 → 用已有错误标签拟合logits风险的轻量校准器 → 在相同接受比例下检查风险而非只看拒答数量 → 用同监督线性模型区分额外标签与非线性结构 → 域内有利而域外退化将研究收窄为校准迁移问题。

| 段落/节 | 要建立的判断 | 可用依据及缺口 |
|---|---|---|
| Introduction问题 | 选择性决策需兼顾覆盖与错误 | 选择风险定义与现有文献，不称首次 |
| Method | 冻结f，g只读logits且离线错误标签训练 | fixture候选闭环；未声称已训练 |
| Setup | 阈值不使用测试标签 | 需核每域恰700接受如何产生 |
| Results | 域内改善不能推出迁移稳健 | 日志均值max_softmax 4.9143%→MLP 3.1143%；域外6.9714%→7.4% |
| Diagnostics | 架构效应需同监督控制 | 线性域内3.8286%，域外7.1143%；MLP与线性训练预算仍需核 |
| Discussion | 关键问题是风险映射转移 | 要做固定阈值及风险—覆盖曲线诊断 |

## 真实项目：针对四章衔接的主线

实际定位：v1 method.tex:8–27给出最终答案、返回值与响应；74–108定义操作性支持；168–181分开代理标签和推理。experiments.tex:84–147分别报告任务准确率、单元格采纳与总体支持一致率；268–275显示迁移可能退化。

建议主线：工具调用带来一个需要回应的值 → 终局结果不足以直接标注某次响应，但仍是任务目标 → 用call-level z与episode-level q构成可操作训练支持 → 保留任务奖励并在响应位置增加反馈 → 同模板控制检验反馈而非格式 → 结合真实任务、正确/错误采纳及迁移检验收益和边界。

引言关键句：`We study how to train an agent's response after a tool value arrives, while preserving final-answer correctness and call cost as the episode objective.`

Discussion关键句：`The transfer results separate response alignment from answer accuracy: reducing incorrect adoption does not by itself establish a better policy on a new dataset.`

回扣表：后返回决策→support规则→response表；任务目标→终局奖励→main表；成对参考的价值→q定义→pairing-withdrawn消融及cost表；迁移主张→固定source checkpoint→transfer表。直接近邻首创性仍需读原文；不沿用v2引言“none”句作已证缺口。
