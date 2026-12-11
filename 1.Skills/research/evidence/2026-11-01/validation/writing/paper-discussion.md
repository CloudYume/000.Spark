# paper-discussion：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：Discussion成稿

The domain contrast shows that learning an error score can change the ordering of accepted predictions without preserving that ordering under shift. The MLP's lower in-domain selective error is therefore useful evidence about the tested operating point, but its shifted-domain regression makes universal reliability an unsuitable interpretation. The linear calibrator's intermediate in-domain performance also shows why extra supervision and nonlinear capacity should be evaluated separately.

A practical deployment decision must account for how coverage is controlled. A threshold fixed on calibration data need not retain exactly the same fraction after a distribution change. Risk–coverage curves and acceptance rates under a fixed threshold would distinguish a change in risk ranking from a change in operating point. The existing aggregate logs support a bounded domain comparison; they cannot identify which individual examples change acceptance or which types of errors drive the regression.

## 真实项目：迁移与推理解释段

The transfer results distinguish selective response from final-answer improvement. In the held-out retrieval comparison, recorded training lowers incorrect adoption while the mean task score changes from 32.18 to 32.06. A policy can therefore become more aligned with the recorded response criterion without improving the complete reasoning process on a new dataset. This motivates evaluating response decisions and task outcomes as related but separate objects, especially when the training source and tool component change.

The proxy changes how payload information is acquired during training, rather than supplying every variable needed to reconstruct a training cell at deployment. The policy can emit its learned response without observing gold facts or a paired rollout. Equation proxy-z estimates the payload relation, whereas the paired outcome remains part of training. The practical question is consequently how much useful response learning survives weaker records, not whether the proxy automatically provides a complete online state estimator.

来源：v1 experiments.tex:271–275；method.tex:168–181。第二段针对v2 discussion“proxy connects ... deployment”做具体澄清，避免把缺q重复写成每句防御限定。原始结果真实性不在此作者自测中验证。
