# 案例与历史经验：摘要

## 自拟摘要练习

假设构造材料：受扰图像分类；固定骨干；学习错误风险分数；匹配70%覆盖率时，错误率从12%降到8%；清晰集错误率从3.0%变为3.2%；单次推理增加1ms；只测试两个数据集。所有数字仅用于说明写法。

可写：

`Image classifiers can retain confidently incorrect predictions under distribution shift. We study selective prediction by learning a risk score on top of a frozen feature backbone. The score is trained to distinguish errors and determines whether a prediction is retained at inference. At 70% coverage on two corrupted-image benchmarks, this approach reduces the error rate from 12% to 8% relative to a confidence-threshold baseline, while increasing clean-data error from 3.0% to 3.2% and adding 1 ms per prediction. These results show that targeted risk learning can improve selection under corruption with a small clean-data and runtime cost.`

标题候选：`Learning Risk Scores for Selective Image Classification under Corruption`。关键词可以为`selective classification; risk estimation; distribution shift; image classification`，数量依目标系统调整。

反例：将12%到8%写为“准确率提高33%”，或声称“零成本地解决任意域偏移”。前者混淆错误率的相对下降与准确率变化，后者超出两个数据集和实测成本。修复是先恢复指标与条件，再压缩文字。

## 从历史提炼的检查点

2026-10-29指定PDF的助手审查指出：摘要中的图表映射、全面泛化、精确因果与无真值部署表述强于材料。它是历史审稿判断，不是所有论文的既定问题。可推广的动作是把摘要每句映射回当前定义、结果与运行流程。

用户的反防御写作偏好意味着用直接语言讲真实结果，不要求每个句子附上“仅在评估设置中”等套语；它并不将计划、条件性结果和不闭合部署变成已证明事实。具体数值、符号与措辞只属于该版项目。

## 来源

- 助手历史审稿，thread `01a18851-f25f-7533-a231-8c040b182b3d`，行139：指定18页PDF的摘要与核心主张风险；不是本轮重新核验的原始实验。
- 用户原话，thread `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe`，行823、873、897：撤回反复防御性表达，要求参考反馈风格重新组织。
- 本skill的事实卡、逐句核验与自拟例子是上述经验的通用化方法，不代表历史中已有相同摘要或实验。
