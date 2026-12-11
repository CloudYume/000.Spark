# 案例与历史经验：引用核验

## 历史案例：不能把辅助核对称作Scholar核验

thread `01a16cc1-0fd9-7553-bff0-ba9e59f34656` 助手行263记录：Scholar经浏览器/直接请求超时，实际阅读了辅助arXiv和venue页；RECOMP正式题名含`Context Compression and Selective Augmentation`；arXiv年份与发表年份需分开；ReAct的OpenReview访问验证受阻。

正确报告应分别说明实际读过来源、核对字段、受阻条目和仍未核的论点支持性。该历史是助手执行记录，不能据此宣称本轮已访问这些站点、所有字段当前正确，或Google Scholar核验已完成。

## 自拟案例：同名不等于支持

稿件句：`Method A eliminates all retrieval errors without additional supervision.` BibTeX存在题为Method A的论文，出版元数据完整。原文仅在一个数据集报告召回率提升，且使用人工相关性标签。

处理过程：拆出“消除全部错误”“无额外监督”两个命题 → 分别定位评价表与训练说明 → 标记不支持与相反 → 将正文改为条件明确的召回提升描述，并保留标签来源；不是只修正年份后认定引用有效。

## 自拟版本冲突

预印本首次2023年，正式会议2024年；稿件按正式会议讨论，BibTeX year却沿用2023且venue字段为2024会议。先核对正式记录再修为对应发表版本；如果正文数字只出现在旧版，检查新版是否仍有该结果，必要时保留旧版引用并明示版本。不同年份本身不是足够的错误证据。

正反示范与分层核验流程为本轮归纳，不是已经执行的外部检索。用户要求补引用的原始记录可见thread `01a14a3c-a535-7a41-8e63-05f05514dde1` 行1351；收集过80余篇（2516）不是引用数量要求。

## ESWA 2026-12-06 实战：OpenAlex + doi.org 批量核验与 APA 7th 预印本清洗

在 ESWA 转投文献审计中，原库 54 条记录仅 5 条含 DOI 且 20 条 `@misc` 预印本同时堆砌 `howpublished`、`archivePrefix`、`eprint` 与 `url`，导致 `cas-model2-names.bst`（APA 7th）渲染重复或丢失预印本标识。通过 OpenAlex API 与 `doi.org` Handle API 逐条核验后，DOI 覆盖率提升至 57/58（余 1 条为代码仓），追踪到 1 条预印本已转为正式 BMVC 会议录用并更新出处，对剩余 arXiv 预印本统一为 `howpublished = {arXiv preprint arXiv:XXXX.XXXXX}` + `doi = {10.48550/arXiv.XXXX.XXXXX}` 并移除冗余字段，消除重复打印。

