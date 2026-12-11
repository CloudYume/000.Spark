# 来源和适用边界

- 用户 `01a125cb-8dcf-71f2-ad58-cd8c63cf4f77` 行193指出Agent RL实际更新LLM，不应额外想象独立Agent大脑。推广为追踪真实参数和梯度，而不是依据图形盒子判断模型架构。
- 用户批准计划 `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe` 行253明确q为配对结果、z为调用事实关系、支持规则为操作性标准，代理z不重建全部支持分数，γ=0不移除基础反馈。推广为标签、代理、规则与基础学习信号分别核查。
- `manuscript/source/manuscript/sections/methods.tex`（2026-11-01源快照）提供位置化目标与当前描述；旧 `agentic-ai-project/references/method-and-evidence.md` 是辅助历史材料，不能替代目标版本和真实代码。
- `research-notes/reviews/theory-and-measurement-review.md` 的助手意见指出干预分支与覆盖续写的历史差异。本轮归纳为计算时间线也是统计条件，不能只看最终动作名称。

技能不预置该项目训练执行系统；真正训练/复现必须根据新项目代码、硬件与运行条件开展。q/z、LoRA、token位置仅是该历史案例。
