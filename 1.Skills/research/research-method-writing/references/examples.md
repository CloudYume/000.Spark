# Methods成稿示范

## 自拟方法：预算约束下的检索选择

以下为完整短Methods示范，所有设计均为自拟，未声称实测有效。

### Retrieval selection under a query budget

We consider question answering with an optional retrieval step. Given a question x, the system either answers directly or retrieves evidence once before answering. Retrieval incurs cost c(x). Our objective is to select retrieval requests that improve task utility after accounting for this cost. The selector uses only information available before retrieval.

For each training question, we obtain a paired direct answer and retrieval-augmented answer using a fixed answering policy. Let Y0 and Y1 denote their externally evaluated task scores. We define the training target d=Y1−Y0−λc, where λ controls the relative cost of retrieval. The target summarizes the paired outcomes under this evaluation protocol; it is not treated as a noise-free property of an individual question.

The selector fθ maps the question and its pre-retrieval policy representation to a predicted net gain. We fit θ by minimizing the mean squared error between fθ(x) and d on the training set. The answering policy remains frozen during selector training. A decision threshold τ is selected on a separate validation set and is fixed before final evaluation.

At inference time, the system retrieves if fθ(x)>τ and sufficient budget remains. It otherwise answers directly. When retrieval is selected, the retrieved evidence is provided to the same answering policy used to construct the training targets. Exhausting the budget disables retrieval for subsequent questions. Neither reference answers nor paired outcome scores are inputs to the deployed selector.

对应算法：输入训练集与冻结回答策略；对训练问题分别运行直接/检索分支并评分；计算d并训练选择器；仅在验证集选择τ；部署逐题先计算fθ、检查预算、决定检索并扣减实际成本、生成最终回答。若任务允许重复采样或变更回答策略，需重新说明标签估计与分布变化，不能静默套用此稿。

这一正文交付了问题、信号、优化和推理，未假装给出实验收益。正式论文还需按用户材料补充实际评价器、成本单位、数据构建和必要实现细节，不能直接把本自拟例子充当真实方法。

## 历史修正案例

2026年10月反馈版方法中的q是一次配对无工具结果。坏写法是“q identifies whether the task is impossible without tools”；会将单次操作标签升级为潜在能力结论。更准确的写法是在定义处直接说明q由该配对分支结果构造，后文不必反复追加“not causal necessity”防御句。

同理，γ=0时Ã=A，正文应说明额外匹配项被移除；写成“all response feedback is removed”改变方法。位置分区目标应与实际公式一致，不为顺句子而重复基础优势，也不把共享适配器写成两个独立网络。
