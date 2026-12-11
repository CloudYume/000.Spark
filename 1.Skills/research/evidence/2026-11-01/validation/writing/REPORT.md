# 写作与文献组交付与作者自测

2026-11-01。完成11个独立skills，每项具SKILL.md、agents/openai.yaml和references/history-lessons.md。共69,613字节（初次生成计数），23条历史来源映射见coverage/writing-literature.json。构建源tasks/build-writing-literature.py记录实际编写内容，不是运行依赖。

## 安装检查

`python -X utf8 tasks/test-writing-literature.py`实际执行。11项全部通过官方quick_validate.py，UI YAML解析、short_description长度、$skill-name调用信息、相对链接和控制字符检查，详见installation-checks.json。由于Windows默认GBK，初次不带`-X utf8`调用官方校验器发生UnicodeDecodeError；切换UTF-8后完成，不将首次失败隐去。安装入口为UTF-8，无需修改全局Python环境。

每项技能入口均有独立工作方法、判断分支、实际产物、完成检查，历史例子为其自带相对资源。没有加载旧agentic-ai-project或绝对项目路径作为运行前置；验证产物中的绝对路径仅记录实际只读输入。

## 逐项作者自测

本目录11个以skill命名的.md为实际任务结果。每项同时给合成选择性分类研究迁移产物，以及对真实Agentic AI材料的有界应用：

| Skill | 真实项目产物 |
|---|---|
| paper-storyline | 基于方法与表格的主线、贡献兑现映射和英文关键句 |
| paper-abstract | 标题、完整摘要、关键词，关键差值回到主表 |
| paper-introduction | 后返回响应问题与方法动机的两段实际成稿 |
| paper-related-work | 基于实际RECOMP原文的比较段 |
| paper-experiments-writing | 固定模板control结果段，区别格式与反馈 |
| paper-discussion | 真实迁移与推理边界的两段讨论 |
| paper-conclusion | 有具体下一问题的结论成稿 |
| paper-language-revision | 针对真实proxy/deployment句的技术保真改写 |
| research-literature-mapping | 按已读本地目录重建8类的有界地图与渐进路线 |
| research-paper-reading | Late Chunking v3正文p1–10贯通精读；已渲染并查看p4/8 |
| research-citation-audit | RECOMP一个真实引用键、正文支持与预印本/正式版边界核验 |

真实输入：writing/v1/method.tex和experiments.tex；writing/v2/introduction.tex、related-work.tex、discussion.tex、conclusion.tex、references.bib；literature/thematic-reading/README.md；Late Chunking PDF；RECOMP PDF。项目只读，未修改论文。提取证据保存在late-chunking-source.txt与recomp-evidence.txt，渲染PNG保留。本轮未进行模型训练、实验复现、原始日志全面审计或全网检索。

## 真实发现与限制

- 合成日志均值经实际计算：域内max_softmax/linear/MLP为4.9143/3.8286/3.1143%，域外为6.9714/7.1143/7.4%；输出没有沿用旧稿4.7或“所有域稳健”。
- 每域恰70%接受只能证明observed coverage，不能从计数证实calibration-only阈值流程；seed不是新增测试样本。
- 真实项目固定模板表中gamma=0保留策略反馈，不能写成“无梯度”；行为迁移不等于最终准确率改善。
- Late Chunking正文存在反向个例及无关上下文失效情境，作者自测没有照搬“每项均提升”；span训练也不是每格胜出。
- RECOMP本地v1标题与2024正式bib不同，不能只据旧预印本删除Context或改发表年份。本轮未联网核正式页，不冒称Scholar核验。

这些是作者自测和交叉审查，不能当作盲测或35项全场景通过。跨领域不自动保证学科方法适用；需按新领域材料重新判断。

父组8项的交叉入口审查见上级目录cross-review-writing-to-delivery.md。相邻任务选择亦在该报告中给出具体请求和路由。
