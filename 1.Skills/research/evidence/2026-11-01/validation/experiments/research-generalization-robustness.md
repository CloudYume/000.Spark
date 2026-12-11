# research-generalization-robustness 实际试用

读取独立skill后，根据实际重聚合形成如下范围判断与下一轮迁移矩阵。

## 合成日志判定

在每个日志单元700/1000接受的条件下，域内MLP风险3.1143% vs softmax 4.9143%（−1.8000pp）；shift_domain为7.4000% vs 6.9714%（+0.4286pp）。线性域外为7.1143%。因此“对所有域稳健”已被当前构造域反例否定；仅支持指定源域pipeline的条件风险改善。风险差的跨域变化为+2.2286pp，不能直接称由某个机制造成。

矩阵：源→源独立测试、源→shift冻结f/g/tau、源→未见扰动冻结、源→shift无标签适配、源→shift独立标签校准。后三项尚无记录；前两项需补tau来源确认，不能因两个域覆盖都70%就预设已在目标域调过，也不能宣称从未调过。目标标签只能计分。若冻结tau引起覆盖偏移，主结果呈现实际R/C；匹配覆盖需要独立目标验证标签则单列其预算与适配状态。

压力轴优先：logit温度/尺度变化、类别先验变化、图像扰动造成的排序失真；每轴先确认标签仍有效。预算有限先测一个与失败最相关的留出扰动，不做全乘积。各单元保存配置、tau、实际覆盖与逐题输出，报告平均和预定义最差组，不用事后最优阈值替代冻结失败。

## 真实项目应用：行为迁移不能代替任务迁移

只读`D:/Code/Agentic AI/manuscript/source/manuscript/tables/tab-generalization.tex`行15–17、24–26、35–39；`sections/experiments.tex`行82–87。

检索训练的OursE在四个held-out检索集的Held EM为32.06，GRPO32.18（−0.12pp）；其中PopQA +4.66、MuSiQue −1.34、2Wiki −2.59、Bamboogle −1.19。故“consistent lead”与逐列结果不一致，不能仅凭adoption改善概括稳定准确率迁移。跨族GSM8K47.02 vs55.38（−8.36），MATH37.65 vs44.36（−6.71），确有明确的源表负结果。

已完成范围重写：“Frozen retrieval-trained checkpoints substantially reduce s=1 adoption on held-out retrieval sets, while their held-out exact-match average is similar to the baseline and cross-family execution accuracy is lower.” 该句准确到表结构层，未宣称原始训练日志复现。表注承诺不更新、不调阈值、不选checkpoint，是待配置/日志核验的协议，不是本次独立验证的运行事实。
