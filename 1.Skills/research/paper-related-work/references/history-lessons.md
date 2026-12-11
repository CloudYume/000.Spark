# 案例与历史经验：RW

## 自拟比较例子

假设已有三类选择性分类方法：A校准置信度；B在固定覆盖率下学习拒答；C使用额外扰动标签学习风险。本文也用扰动标签，但主要区别是冻结骨干、单独学习风险分数并比较相同标签预算。此处A/B/C是教学占位，不得作为真实文献引用。

可写的比较逻辑：首先解释校准与选择的不同目标；其次讨论直接优化选择风险的路线；最后正面比较额外标签方法，说明标签与机制的关系。本文若没有匹配标签对照，就不能写“改进完全来自新机制”。

自拟段落：`Calibration adjusts the interpretation of confidence, whereas selective prediction directly determines which outputs are retained. Methods that learn a rejection rule therefore address a decision that post-hoc calibration alone does not explicitly optimize. Our formulation learns this decision on a frozen representation and evaluates it against alternatives using the same error labels and coverage targets.` 仅当这些设定均属实且有对应真实引用时可进入论文。

反例：每篇写一句“提出某模块，效果好”，最后统一说“都忽略了本文问题”。读者看不到各路线的关系，且可能抹去近邻已完成的能力。修复要回到比较轴和原文，不只是增加however。

## 历史经验

用户曾要求分析CoBRA的RW写法，重点是层层递进并回扣自己的研究。可借鉴的是组织功能，不是照抄小标题或将本文与它的理论对象视为相同。

历史收集过八十余篇文献，用户希望尽量引用；后来特定四章库按实际引用整理。这说明“充分使用”与“为数量引用”不同。项目中关于此前完全没有返回后判断的宣言还被审查指出与Self-RAG等相关工作冲突；这是承认近邻具体能力的案例，不是所有新研究都有同一缺口。

## 来源

- 用户，thread `01a14a3c-a535-7a41-8e63-05f05514dde1`，行864、928、1173、1351、2516：递进比较、回扣后文、补引用、充分利用文献。
- 用户，thread `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe`，行807、823、897、1344：反防御措辞与行内标题问题；格式偏好属于该版模板。
- 助手审稿，thread `01a18851-f25f-7533-a231-8c040b182b3d`，行139：前作能力和创新定位风险。此处引用的是历史判断，不冒充本轮新读所有前作。
- 分类与英文段落为本轮自拟例子，真实引用和贡献需按具体论文确认。
