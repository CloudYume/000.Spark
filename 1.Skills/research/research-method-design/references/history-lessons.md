# 历史来源与设计经验

- 用户 `01a125cb-8dcf-71f2-ad58-cd8c63cf4f77` 行146要求从机制走到可操作规则和实现；行193反对虚构独立Agent大脑，指出返回整合能力不等同最终成功率。推广为模块必须有真实接口、信息来源和目标，设计语义不能由名字替代。
- 用户批准的 `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe` 行253明确操作性支持规则不是最优动作oracle；z代理不自动重建q+2z。推广为设计启发式与理论保证分开，在线缺失输入不能被代理命名掩盖。
- 当前 `manuscript/source/manuscript/sections/methods.tex`（2026-11-01读取快照）与旧 `agentic-ai-project/references/method-and-evidence.md` 对照显示目标位置和共享参数可能被图示误解。本技能重新提炼接口/梯度/目标检查，不依赖旧skill运行。
- 旧 `research-notes/reviews/narrative-and-experiment-design-second-adversarial-review.md` 的助手意见促使每项机制连接相应证据。内部审查不是该方法已通过实测的证明。

示例检索方案是本轮自拟。它展示设计取舍，不预设新课题采用检索、强化学习、LoRA或特定训练框架。
