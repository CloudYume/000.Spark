# paper-abstract：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：标题、摘要与关键词成稿

Title: Learning Logit-Based Risk Scores for Selective Classification Across Domains

Selective classification requires identifying which predictions to accept under a coverage constraint. We examine a lightweight risk calibrator that reads the logits of a frozen classifier and is trained with offline error labels. Across five synthetic training-seed records on fixed test sets, the MLP reduces mean in-domain selective error from 4.91% to 3.11% at 70% observed coverage. Under distribution shift, however, its error rises from the confidence baseline's 6.97% to 7.40%. A label-matched linear calibrator yields 3.83% and 7.11%, respectively, motivating further controls for architecture and training budget. These records support an in-domain benefit of the tested configuration while showing that the learned risk mapping does not preserve its advantage across domains. Deployment uses logits alone; true labels are restricted to training and offline evaluation.

Keywords: selective classification; risk calibration; distribution shift; frozen classifiers.

稿外：合成日志不是训练成果；未证明校准集固定阈值与每域恰70%覆盖协议一致；无需虚构词数要求。

## 真实项目：有来源的摘要草稿

Title: Learning Post-Return Responses with Payload Records and Paired Outcomes

Tool-using agents must decide how to respond to a returned value, even when final-answer reward does not identify the quality of that local response. We study a response-level training construction that combines a call-level payload record with the outcome of a same-instance episode in which the tool component is withheld. The construction retains the terminal correctness-and-call-cost reward and adds feedback at emitted response positions. In the manuscript's primary evaluation at 70% payload correctness, recorded training improves retrieval and execution scores over clean-pool GRPO by 4.32 and 11.75 percentage points, while reducing incorrect-return adoption by 55.09 and 50.29 points. Clean-return accuracy decreases by 1.40 and 0.46 points. A fixed-template control links response agreement to the additional match feedback, while held-out transfer shows that behavioral improvements need not improve answer accuracy. These findings motivate treating post-return response as a measurable training target with explicit supervision and computation costs.

Keywords: tool-using agents; response-level feedback; reinforcement learning; selective evidence use.

来源：v1 experiments.tex:111/121 main行相减；198–219固定模板；273–275迁移；method.tex:183后目标及181推理。这里只是论文内证据支持的摘要草稿，原始日志及近邻全文未核，不写first/universal。
