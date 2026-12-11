# 历史来源与边界

- 用户 `01a125cb-8dcf-71f2-ad58-cd8c63cf4f77` 行193：指出两种能力可同时改善，它们影响增量价值的方向不同；质疑“可能非单调”到“单峰”的跳跃，并要求解释条件和理论预测的含义。推广为分开构念、量词、模型条件和可证伪预测。
- 同聊天行242：从具体问题进入创新形式化。推广为形式化应服务可回答问题，而不是先选择复杂公式。
- `research-notes/tool-value-drift-problem-formulation-and-validation.md` 及 `research-notes/reviews/theory-and-measurement-review.md`：记录反例、分解与识别争论。反例是模型内逻辑结果；pilot参数是方案。本技能中的假设更新和最小验证是本轮提炼的通用流程。
- `research-notes/reviews/theory-and-measurement-second-review.md`：助手审查局部条件与全局单峰的缺口。不能把这份内部审查直接写成外部理论已发表的事实。

在其他学科中，变量的可操作性、反事实意义、最小有意义效应与停止规则须重新确认，不能继承工具任务的变量或toy概率。

- `2026-12-06~07`（对话 `BS-1` / `BS-2` / `BS-3`，关联笔记 `iso-grpo-plan.md`、`hybrid-backtracking-killswitch-results.md`）：`Iso-GRPO` 暴露出表面顺滑的叙事往往掩盖两行公式即可拆穿的异质偏置项；混合架构回溯探针暴露出“只推演故障组件、忽略并行全注意力通道兜底”以及“忽略隐状态混装进度信息”的系统盲区。本轮将其推广为假设形成阶段的 **Steelman 失败公式强制项** 与 **并行兜底检查（Backup-Path Check）**。适用边界：上述案例属于大模型 RLVR 与混合架构推理，迁移到其他系统时需按对应架构的并行路径与状态耦合关系重新列式。
