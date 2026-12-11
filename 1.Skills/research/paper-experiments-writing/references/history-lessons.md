# 案例与历史经验：实验章节

## 自拟结果段落

构造材料：同一骨干、相同训练标签、70%覆盖率；受扰集阈值基线错误率12%，学习风险分数8%；干净集分别3.0%和3.2%；移除错误标签后受扰错误率11%；未提供种子或置信区间。

可写：`At 70% coverage, the learned risk score reduces error on corrupted inputs from 12% to 8% relative to confidence thresholding. This improvement is accompanied by a small increase in clean-data error, from 3.0% to 3.2%. Removing the error-label objective raises corrupted-input error to 11%, indicating that the targeted supervision contributes beyond the shared representation.`

正文外记录：原始运行数和不确定性未给，不能称statistically significant；如果移除目标同时改变训练预算，上述最后一句还需根据协议收缩。这一练习的数字不是实测结果。

反例：只写“全面提升泛化与准确率”，但迁移表中行为风险下降、最终准确率下降。修复不是把下降放进无关局限性，而是在相应结果段说明指标分离和实际权衡。

## 历史教训

用户要求按设置、问题存在、主结果、组件消融、跨域、失败理解实验，后来又要求逐图解读，并纠正“热图每行和为1”。推广的是问题—证据顺序与读图分母检查，不是每篇必须恰有六节。

指定旧PDF的助手审稿报告过图表冲突和迁移结论过强。这些是该版本的历史判断。后续写作应回查目标稿，不能将旧错误当作现稿已确认缺陷，也不能把文字一致当原始日志支持。

## 来源

- 用户，thread `01a148ed-74db-7b33-a130-a2c168863462`，行10、83、139：六类实验问题、逐图说明、条件归一化纠正。
- 用户，thread `01a14a3c-a535-7a41-8e63-05f05514dde1`，行1173：实验使前文主张更有根据。
- 助手审稿，thread `01a18851-f25f-7533-a231-8c040b182b3d`，行139：特定稿的数据、泛化及公平对照问题。
- 工作方法与图像分类段落为本轮归纳和自拟示范，不代表已执行该研究。
