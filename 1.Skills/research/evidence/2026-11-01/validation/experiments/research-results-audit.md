# research-results-audit 实际试用

2026-11-01读取独立入口与案例，执行合成日志重聚合和真实源材料冲突核查。所有原项目文件只读。

## 合成输入可追溯链

`runs.csv` SHA256见`computed-results.json`→`analyze-runs.py`按(domain,method,seed)检查唯一键/计数→逐seed errors/accepted→方法均值→`aggregates.csv`与正文；接受率accepted/n_total单独计算。30行全纳入，没有按结果排除seed。旧基线4.7%应改4.9143%（报告4.91%）；旧MLP3.1%按一位小数合法，但应统一为3.11%。域内差−1.8pp，不能写成从4.7到3.1并据此算相对改善。

`heatmap_counts.csv`各行分母100，行条件结果[80%,20%]、[30%,70%]。列分母分别110/90，若列归一会得到另一组量，不可称当前热图每列归一；四个行条件百分数合计200%合法。两行共有200计数，若联合归一则[40%,10%,15%,35%]，两种图的分母与问题不同。

“MLP唯一原因”不属数字错误而是归因不足；“all shifts”与shift_domain方向冲突；“5000 independent samples”混淆五seed重复使用同1000题。已给出准确成稿与统计范围，未声称重训复现。

## 真实项目冲突台账（源级已核）

|位置|可复核证据|判断/修正文案|尚未核查|
|---|---|---|---|
|`sections/experiments.tex:49`对86.10/82.01作两个工具域解释|`tables/tab-main-comparison.tex:45`、`:46`共享Behaviour/Dec acc列，分别为Recorded/Proxy行|应写Recorded/Proxy两变体决策准确率，不是检索/执行两个域|数字本身原始run|
|`sections/experiments.tex:106`称without corroboration提高coverage|`tables/tab-proxy.tex:18`默认79.16，`:20`移除后66.45|实际降低12.71pp；句子方向确定冲突|代理输出/eligible计数|
|`sections/experiments.tex:82`称held-out检索consistent lead|`tables/tab-generalization.tex:15`、`:16`Held32.18 vs32.06，三个目标列较低|只PopQA提高，其余三集下降；不可写一致领先|聚合权重与run|
|`tables/tab-representation.tex:15`never credited|`sections/methods.tex:110`、`:122`的γ=0仍保留A|改为“no extra match increment”可消除过强解读|实际损失实现|
|`sections/experiments.tex:114`把80小时说成overhead|`tables/tab-cost.tex:13`baseline19.32、`:21`per-call总80.64|80.64为总时长；相对GRPO增量61.32h。OursE增量2.58h|成本原始计时|

另核宏平均：(45.13+93.43)/2=69.28与ablation一致；(42.08+86.67)/2=64.375，而表64.37可能来自未舍入真实均值，不能仅凭四舍五入表判错。对s=1 adoption的macro不直接按两个表格百分数均分，需实际eligible权重。

此次到达表达一致性和合成日志重聚合两层；真实项目只到源级一致性，不到原始run重算或训练复现。修正作为独立台账/建议交付，未修改论文。
