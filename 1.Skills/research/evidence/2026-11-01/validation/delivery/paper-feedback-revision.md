# 反馈落实的实际文本产物

依据：历史用户01a16cbd...原始行253要求四章修订、807/823/873/897纠正过度防御表达；本轮只在验证目录提供片段，不修改项目。指定原片段为当前合稿Discussion的第一和第三小段，源hash见actual-inputs.json。

原问题：第一段将局部反馈称为唯一可识别、因果的主要驱动；第三段称固有提高终局表现且无损工具能力。现有表格支持噪声下改善与干净条件的小幅代价，尚不能隔离全部机制。

## 可直接使用的替换正文

**Learning responses to returned evidence.** Post-return arbitration provides a concrete target for tool-augmented policy learning. The policy emits a response action after each tool return, and the training objective combines trajectory-level feedback with an additional advantage at those decision positions. This formulation links the handling of returned evidence to the policy update rather than leaving the response implicit in the final answer reward.

**Robustness and task performance.** The recorded variant improves exact-match accuracy over clean-pool GRPO under 30% payload corruption in both retrieval and execution. The improvement accompanies lower adoption of corrupted returns, while clean-return accuracy decreases by 1.40 and 0.46 percentage points, respectively. These results identify a useful tradeoff between resistance to unreliable evidence and performance when returns are correct. Supervision- and budget-matched comparisons can further distinguish the contribution of the response objective from the information used to construct its training targets.

## 处理表

|意见/问题|实际变化|状态|
|---|---|---|
|避免防御段落堆叠|以对象、操作和结果直接推进，不重复“we do not claim”|片段已写|
|强化证据关联|对应30%corruption主表，并保留clean代价|源表级核对|
|确认机制归因|给下一对照用途，没有虚构已完成实验|新证据待做|
|不改Methods/Experiments|只输出Discussion替换片段|范围遵守|

这是真实源片段修订任务的产物，不是宣称原项目文件已更新。只请求两个段落故没有擅写整篇新稿。
