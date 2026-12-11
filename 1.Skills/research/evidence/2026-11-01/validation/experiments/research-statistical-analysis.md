# research-statistical-analysis 实际试用

2026-11-01读取独立skill后，真实执行Python 3.12.10标准库脚本`analyze-runs.py`，产生`aggregates.csv`、`paired-comparisons.csv`和`computed-results.json`。输入为明确合成的30行seed日志，未训练模型。

## 分析与实际计算

层级：每域固定1000个测试实例×5个训练seed×3方法；seed与实例是交叉因素。没有逐题预测/接受ID，无法实例bootstrap、McNemar或恢复方法错误重叠。选择描述均值和按同seed配对差；t区间仅覆盖条件于固定题库的seed波动，需独立seed及近似正态，n=5时视为探索性，不是全部署不确定性。

|域|softmax风险%|线性风险%|MLP风险%|MLP−softmax pp|
|---|---:|---:|---:|---:|
|in_domain|4.9143|3.8286|3.1143|−1.8000|
|shift_domain|6.9714|7.1143|7.4000|+0.4286|

所有覆盖=70%。域内MLP−softmax的逐seed差为[−1.8571,−1.8571,−1.4286,−2.0000,−1.8571]pp；探索性t95%区间[−2.0690,−1.5310]pp。该区间不包含题目采样或接受集合重叠误差。域外差在舍入计数下每seed都等于0.4286pp，脚本明确不输出零宽置信区间：相同记录差不能证明真实不确定性为零。域内MLP−线性也同样触发此处理。

额外枚举32种配对差符号翻转，要求零假设下独立、符号可交换且对称；各对比双侧p=0.0625。6个预列方法×域比较作Holm处理，调整p均0.375。只有5个配对单位时，精确双侧sign-flip最小p本来就是0.0625；不能拿t区间与它机械互相推翻，也不能挑较有利检验宣布“显著”。当前以幅度和方向为主，下一轮预设主要比较并增加独立种子及实例日志。

正文成稿：“Across five paired synthetic seed logs evaluated on the same fixed test sets, the MLP has a mean selective error of 3.11% in-domain and 7.40% under shift, compared with 4.91% and 6.97% for maximum-softmax selection. The in-domain paired difference is −1.80 percentage points. These aggregate logs characterize seed variation conditional on the fixed test sets and do not identify case-level disagreement or test-population uncertainty.”

## 真实项目应用：±含义和成本汇总不可恢复

只读`D:/Code/Agentic AI/manuscript/source/manuscript/sections/experiments.tex`行19、45；`tables/tab-ablation.tex`行47–48；`tables/tab-cost.tex`行32–33。源文说一般均为三seed均值，ablation差值的第二项叫spread，cost却为重复中位数及dispersion。这些术语未明确是SD/SE/CI或中位数离散尺度，不能从±0.34等恢复配对方差。

已交付统计补证清单：每seed每方法的EM、相同题集ID、配对规则、失败运行、训练seed和解码seed分开；成本每次重复原值与设备/计时范围；明确spread函数及是否差值先配对再汇总。现阶段可核点差如64.37−55.48=8.89，但不能据汇总表独立计算有效95%区间或证明稳定性。搜索范围`manuscript/source`未见CSV/JSONL/聚合脚本，不能据此断言整个项目不存在日志。
