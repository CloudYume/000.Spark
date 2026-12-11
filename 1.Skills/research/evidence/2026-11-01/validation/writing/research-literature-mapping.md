# research-literature-mapping：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：小规模文献地图与阅读顺序

| 问题分支 | 实际入口 | 阅读产出 | 边界 |
|---|---|---|---|
| 选择性决策 | Geifman & El-Yaniv, 2017 | 定义覆盖与选择风险 | 只有local-literature简述，未读全文 |
| 置信度校准 | Guo et al., 2017, ICML/PMLR70 | 区分概率校准与风险排序，认识温度缩放对照 | 不能推出所有域可靠 |
| 域变化评价 | Ovadia et al., 2019 | 形成in-domain/shift两维比较 | 具体数字待原文 |

路线：先用选择性分类定义验明分母 → 再读校准，列其评价与选择风险区别 → 最后读域变化评价，构造固定阈值与固定覆盖两种问题。不用这三项局部资料宣称领域完整或创新空白。可核公开入口：https://proceedings.mlr.press/v70/guo17a.html ，本次未访问。

## 真实项目：从本地目录形成研究路线

来源：D:/Code/Agentic AI/literature/thematic-reading/README.md（8类、27PDF、14notes的目录陈述已读取，但文件计数不当作全文阅读量）；实际全文阅读范围仅下列Late Chunking正文与RECOMP p1–4。

技术地图：

- 文档与索引：边界/粒度 → Dense X；上下文化块向量 → Late Chunking；层级摘要索引 → RAPTOR；查询输入 → Query Rewriting。
- 返回后处理：上下文压缩 → RECOMP、LongLLMLingua；检索与生成迭代 → IRCoT、Self-RAG、Adaptive-RAG。
- 策略学习：调用形成 → Toolformer；调用成本与路由 → Acting Less、CoBRA；反馈与信用 → Search-R1、DeepSeekMath、Stratified GRPO。
- 评估：Ragas、Evaluation of RAG Survey；不能用自动指标替代任务与行为结果。

小步路线：先读本地RAG Survey建立分类并核对是否缺chunking；随后Late Chunking看上下文如何进入块表示；再RECOMP看返回内容如何压缩与选择；最后选Self-RAG理解可学习反思，再与本项目响应目标逐项对比。前两篇已实际读本轮指定范围，其他仅依据目录与现稿描述安排，未冒称已重新精读。

下一研究问题：将“什么时候调用”“返回什么内容”“返回后做什么响应”区分后，比较这些监督对象可否共用评价。先核Self-RAG/近邻原文，不把单位不同直接宣布为首创。
