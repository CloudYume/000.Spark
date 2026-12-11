# paper-experiments-writing：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：设置与结果成稿

We compare maximum softmax confidence, a label-matched linear calibrator, and an MLP configuration using additional error supervision. The classifier is frozen. Each method is evaluated across five training seeds on the same 1,000 examples in each domain; the seeds do not create 5,000 independent test examples. The logs retain 700 predictions per run, giving 70% observed coverage. Selective error is the number of incorrect accepted predictions divided by 700.

In-domain mean selective error is 4.91% for maximum softmax confidence, 3.83% for the linear calibrator, and 3.11% for the MLP. Under shift, the corresponding values are 6.97%, 7.11%, and 7.40%. Thus, the MLP's 1.80-percentage-point in-domain improvement over confidence selection is accompanied by a 0.43-point shifted-domain increase. The comparison does not establish that the MLP architecture alone causes the in-domain improvement because supervision and budget must also be matched.

Protocol issue outside the manuscript text: verify how the threshold selected solely on calibration data produced exactly 70% acceptance in both domains. The logs establish observed coverage, not the threshold-selection procedure. No case-level predictions are available for paired test-example intervals.

## 真实项目：固定模板控制的结果段

Holding the response template fixed isolates a difference beyond emitting a decision token. In Table response, compliance changes only from 98.45% to 98.94% when the match increment is removed, while agreement with the singleton support rule falls from 86.10% to 59.86%. Incorrect adoption in cell s=1 rises from 22.84% to 58.89%. Because the control retains policy feedback at the response positions, these results support a contribution from the additional match signal rather than from requiring the response format alone.

来源：v1 experiments.tex:198–219，尤其210–211；method.tex:183后objective明确gamma=0保留额外任务项。此处不与main表按家族的23.53/21.47混成同一分母，不使用“统计显著”措辞。仅据表格写成，不声称核对了原始训练日志。
