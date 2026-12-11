# paper-conclusion：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：Conclusion成稿

This study examines logit-based risk calibration for a frozen classifier under a coverage constraint. The supplied records show an in-domain advantage for the MLP configuration and a shifted-domain regression, demonstrating that better local calibration does not ensure transferable selection. A next evaluation should hold supervision and training budget fixed while comparing risk–coverage curves and calibration-set thresholds across domains. This would clarify whether the observed benefit reflects a more useful risk ordering, a different operating point, or both.

## 真实项目：Conclusion成稿

We studied response-level training for agents that receive tool values. The construction combines a call-level payload record with a same-instance withheld-component outcome, retains terminal correctness and call cost, and adds feedback at emitted response positions. The reported retrieval and execution results show lower incorrect adoption and higher task scores under corrupted returns, with a smaller reduction in clean performance. Fixed-template controls connect the response behavior to the added match feedback, while uneven transfer shows that improved adoption alone does not ensure better answers on new tasks. Extending the evaluation to longer interaction chains would help determine when an episode-level paired reference remains informative for individual responses.

来源：v1 method.tex:8–108、141–166、181后objective；experiments.tex:84–95、198–219、271–275。后续问题由多调用共享q与迁移分离推导，不引入新实验或将下一步当已完成。此为验证目录替换稿，未覆盖writing/v2/conclusion.tex。
