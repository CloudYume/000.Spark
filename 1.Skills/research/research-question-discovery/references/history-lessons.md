# 历史来源与可推广经验

- 原用户 `01a125cb-8dcf-71f2-ad58-cd8c63cf4f77`，原始rollout行242：明确描述“了解领域/读论文→定位具体问题并讨论值不值得→思考并形式化创新”的过程。推广为先形成问题卡，再决定方法；不是要求所有学科照搬AI/ML实验。
- 同聊天行146：要求贯通核心问题、机制分解、窗口及可操作规则。推广为选题输出要连接研究问题与可执行验证。窗口只是当时问题，不能成为每个课题的目标。
- 同聊天行193：用户逐项质疑能力、增量价值、单峰和理论预测的混淆。推广为用反例检验强前提，区分现象存在与普遍性。
- 同聊天行258、669：允许多agent对抗推进，但反对以冗长冒充完整。本技能仅在任务已授权时使用协作；选题的完整性来自决策链，不来自文档长度。
- 旧项目材料 `research-notes/tool-value-drift-problem-formulation-and-validation.md` 与 `research-notes/reviews/literature-second-review-and-manuscript-revision-notes.md`：前者记录问题、反例与pilot，后者含助手对近邻的挑战。本轮归纳为“近邻碰撞必须改变问题或证据要求”。这些是研究过程材料，不能当作文献结论已独立核实或实验已完成。

来源定位采用聊天UUID与原始rollout行，可向用户已有历史导出追溯；运行本技能无需加载该项目或这些文件。项目例子仅作为2026年10月的过程案例。学科特有的研究伦理、测量方法与评价标准应依据新课题重新确认。

- `2026-12-04~07`（对话 `BS-1` / `BS-2` / `BS-3`，关联笔记 `second-round-ledger.md`、`iso-grpo-plan.md`、`hybrid-backtracking-killswitch-results.md`）：连续十余个 1-hop 微扰动、稀疏语料现象与“理论推演先造病”方案均在严格证伪门控下淘汰。本轮提炼为 **Failure-First（先看真实失败现场）**、**真痛点前置律（No Invented Disease）**、**四问死刑线（Prevalence / Steelman / Power-SNR / Decision）**，并提示不要在单次 Gate 跨零时误杀带有强反常信号（如 SVAMP +9.17 pp）的机制线索。适用边界：具体模型规模、算力卡型与 RLVR/基模指标仅属当时探索背景，迁移至其他学科或方向时需重新定义患病率与可观测信号。
