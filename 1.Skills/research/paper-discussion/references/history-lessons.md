# 案例与历史经验：Discussion

## 自拟案例：行为提升与任务结果分离

构造结果：拒答器在未见噪声上的风险降低，但覆盖率下降；固定覆盖率后优势缩小。可写：`The reduction in accepted errors is partly associated with more conservative selection. At matched coverage, the remaining improvement suggests that the learned score also changes which inputs are accepted. This distinction matters when rejection carries a substantial downstream cost: a lower error rate alone does not establish a better operating point.`

过程：先区分选择策略与排序能力，再解释操作点；如果固定覆盖率对比尚未执行，上述第二句必须删除并改为明确的后续检验。这是自拟示范，不是项目结果。

反例：`Our model fundamentally solves hallucination across domains.` 同时表格显示域外答案准确率下降。修订应报告行为与最终任务分离，解释可能的选择代价，不靠在句尾添加“in reviewed settings”修复过强主张。

## 历史修正链

- 用户在thread `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe` 行807、823、873、897连续指出指定四章文本太防御，要求重想Discussion/Conclusion，去除反复的`reviewed settings`、`singleton-supported calls`。通用经验是用完整的解释代替层层退缩，不是取消必要的证据条件。
- 助手在thread `01a18851-f25f-7533-a231-8c040b182b3d` 行139对特定18页版本指出：行为迁移与最终答案改进不同；平均奖励命题不能推出终局反馈本质不可能；位置分离不等于共享LoRA参数梯度隔离。这是旧稿审查意见，后续必须核对目标稿与实验，不将其作为当前事实。
- 上述段落组织与自拟英文为本轮方法归纳，不能当作用户原话或实测证据。
