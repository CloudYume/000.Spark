# research-measurement-design 实际试用

2026-11-01独立读取该skill入口并执行。没有加载Agentic AI总skill。输入为`fixtures/controlled-study.md`、`runs.csv`；下半另做真实论文源的只读应用。合成日志不是真实模型训练。

## 已完成的测量协议

目标量是固定分类器和指定域下，按训练所得风险分数与源域校准阈值选择接受样本后的条件错误率。对方法m、训练seed k、域d，定义A=1[risk<=tau]，R=sum(A×error)/sum(A)，C=sum(A)/N。在线error由真实标签定义的量不可见，风险预测g(logits)可见。每个日志单元N=1000、接受700，所以C=70%，R的分母为700；70%不是准确率。热图独立计数不与这批分类运行强行关联。

比较单位为同域、同seed的方法差；训练随机性单位为seed，测试题在五次训练中重复使用。当前只能由聚合计数估计固定测试集条件下的seed变化，不能恢复方法接受集合的重叠、逐题正确翻转或实例抽样方差。日志每方法虽有5000次测试使用，但每域仍只有固定的1000个测试案例。

源域校准集必须先分g拟合部分与阈值选择部分，或事先固定交叉拟合方案。测试域标签只做评价，不调阈值。当前各域恰为70%覆盖是日志事实；若实际用同一个源阈值，需查tau、选择代码与逐题分数，不能据此假定每域按测试分位数重调过阈值，也不能假定未重调。未来运行同时记录tau和实际C；若目标覆盖偏离70%，保留冻结阈值结果，独立目标域验证集上的重校准另列。

下一轮最小记录：instance_id、domain、seed、method、checkpoint/hash、logits、g风险、tau、A、原始类别、y、error、split、训练标签预算、耗时与失败码。零接受时R=NA、C=0；系统失败保留并区分端到端口径。固定70%覆盖下本批日志域内R分别4.9143%、3.8286%、3.1143%，域外6.9714%、7.1143%、7.4000%。计算见`analyze-runs.py`与`computed-results.json`。

## 真实项目应用：代理指标的两个分母

只读源：`D:/Code/Agentic AI/manuscript/source/manuscript/tables/tab-proxy.tex`行30–38及行18；`tables/tab-setup.tex`表注。

代理Prec是预测z=1的调用中真实z=1比例；有效检验总体进一步限于存在记录关系的74.6% consumed calls。Cov是全部consumed calls中代理有返回值的比例，且包括规则不成立时返回的0。两者不能相乘后宣称得到全部调用的真实正确率，因为总体和条件事件不同。已完成指标字典：Prec numerator=eligible∧zhat=1∧z=1、denominator=eligible∧zhat=1；Cov numerator=proxy_defined、denominator=all_consumed。默认值85.03/79.16只属源表数值，本次未取得原始call日志，未验证它们的实际计数。

判定：该skill能独立产出测量协议；测试发现对“恰70%覆盖”的实现来源仍有真实缺口，已记录而未编造。
