# 实际试用：训练推理闭环

执行日期2026-11-01，使用research-training-inference-design；按论文/fixture给协议，不声称存在已跑通代码。

## 合成项目：信息与更新矩阵

| 阶段 | 可见输入/来源 | 输出/使用者 | 梯度/状态 |
| --- | --- | --- | --- |
| 离线构建 | 校准x,y，冻结f | logits l、e=1[pred!=y] | f无梯度，缓存不含测试标签 |
| 风险头训练 | 拟合集l,e | r及BCE | 只更新g；标签detach |
| 内部选择 | 拟合子集的独立fold | 轮数/学习率 | 不看阈值集/测试 |
| 阈值选择 | 保留校准集risk | tau及并列规则 | 无梯度，g冻结 |
| 在线推理 | x,l,r,tau | pred或abstain | y/e不可见，所有参数冻结 |
| 事后评价 | 原输出与测试y | errors、accept、风险/覆盖 | 不回流训练/tau |

伪代码：

```text
split calibration -> fit_pool, threshold_pool
cache frozen f logits and gold-derived e for both calibration parts
choose g training settings within fit_pool, fit final g
tau = empirical risk quantile on threshold_pool, freeze
for x in each test domain:
    l = f(x); r = g(l)
    if invalid(l,r): record system_failure; abstain
    else if accept(r,tau,tie_rule): emit argmax(l)
    else: abstain
after all outputs are frozen: join y for evaluation
```

零接受记风险NA；测试错误标签不进入动作。若线上未来有用户反馈，仍需另定义延迟更新，本试用不暗添在线学习。accept700来自给定合成汇总，缺逐题score和tau日志，故只确认上述设计闭合，不能确认CSV由该协议生成。

## 真实项目：现稿闭合检查及最小修复

实际读取methods.tex lines66–93、99–136、141–162。

| 信号/对象 | 训练来源 | 在线可得性 | 核查结论 |
| --- | --- | --- | --- |
| y*, v* | 数据gold/功能槽参考 | 一般不可得 | 用于奖励/标签，不可直接喂在线动作 |
| q | paired no-tool输出与y*比较 | 无gold无法确认正确性 | 代理z不解决q；若s只用于训练则无需在线q |
| z | payload val与v*比较 | 原稿提出z-hat | 一致性/互证是代理，不是真实正确性证明 |
| s,m | q,z及支持规则 | 取决于是否线上真需要 | 当前文字把代入s说为无需paired branches，缺口未闭合 |
| A, A-tilde | 终局奖励与batch统计 | 推理不应需计算 | 只构造训练梯度 |
| psi | 两类token共同目标 | 在线冻结参数 | 不同位置不等于独立参数 |

算法时间线修复候选：先保存batch前m均值→rollout→gold评分q/z/R→算A/m和全batch决策优势→更新psi→更新batch EMA。原文公式逐episode更新与算法batch更新不同，应选定真实实现后统一。无调用episode不得除nu=0；若研究严格限制至少一次调用，应明确适用范围而不假装覆盖zero-call部署。预算耗尽时屏蔽re-query并规定支持集合，当前缺失不能自行视作已实现。

在线候选优先采用“s/m只训练，策略直接见context/payload发动作”的路线；若真实代码需要online s，须另设计q估计器或限制为oracle评估。proxy内部候选应在看payload前生成；多源互证需要既有返回，不能使用未来调用结果；记录NLI/额外采样成本和失败回退。

本轮已确认的是稿件级信息依赖和缺口，未核代码、未运行最小训练或真实推理。因此交付为可执行修复协议及实现查验入口，不盖“已部署”章。


## 指定版本

本项响应信用方法的唯一指定稿为`D:/Code/Agentic AI/manuscript/source/manuscript/sections/methods.tex`，2026-11-01只读快照，其SHA256记录在math-check.json。该稿的位置分区损失与其他论文目录可能不同，以上公式判断仅适用于此文件。旧工具漂移理论反例另以文中标明的research-notes审查文件为源。
