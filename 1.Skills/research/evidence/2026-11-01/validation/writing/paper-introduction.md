# paper-introduction：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：Introduction成稿

Selective classifiers must decide not only which label to predict but also when to withhold that prediction. This decision is naturally expressed through coverage and selective risk: accepting fewer predictions can lower error without improving the ranking of risky inputs. Comparisons therefore need a common operating point and a clearly specified threshold protocol.

Maximum softmax confidence provides a simple selection score, but the relationship between confidence and error may change across domains. Calibration methods address aspects of predictive confidence, while work on dataset shift highlights the need to evaluate uncertainty outside the training distribution. These lines of work motivate studying whether a learned logit-based error score offers a useful alternative when the classifier itself must remain frozen.

We consider a small calibrator trained on offline error labels. It reads classifier logits and predicts risk; inference accepts the classifier's label when that risk is below a threshold selected on calibration data. The true label is not an inference input. A label-matched linear calibrator is needed to separate the use of supervision from the choice of a nonlinear architecture.

The supplied synthetic records reveal a consequential tension. At 70% observed coverage, the MLP improves in-domain selective error but performs worse than maximum softmax confidence on the shifted domain. The resulting study concerns when risk calibration transfers, rather than establishing a universally reliable selector. We organize the evaluation around operating-point control, supervision-matched alternatives, and domain-dependent failure.

引用范围：本地文献简述足以安排问题脉络，不足以支持具体前作实验或全网缺口；正式稿须插入已核引用。

## 真实项目：目标引言段落成稿

An agent's interaction with a tool continues after the call returns. The agent may adopt the returned value, retain an internal alternative, or spend its remaining budget on another query. Final-answer correctness evaluates the resulting episode, but it need not identify whether a particular response to a returned value was appropriate: later reasoning can repair an erroneous adoption or spoil a sound response.

We study an operational source of response feedback. A controlled training environment records whether a returned value agrees with an available gold fact and samples a same-instance episode with the corresponding component withheld. The first observation is local to a call; the second describes a sampled episode outcome. We combine them into a prespecified response-support rule, retain the terminal correctness-and-call-cost objective, and add feedback where the response is emitted. The resulting construction can be examined through fixed-template controls, component ablations, and separate measurements of adoption and final task performance.

来源：v1 method.tex:8–27、40–108、110–139；experiments.tex:198–219。此为Introduction核心问题/方法两段的有界成稿，不冒充完整引言；具体文献定位留给RW与近邻原文，不声称无人研究返回证据判断。
