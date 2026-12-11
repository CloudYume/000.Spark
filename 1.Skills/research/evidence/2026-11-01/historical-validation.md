# 安装与实际能力验收

2026-11-01，Asia/Shanghai。35项全部安装，137个技能文件，共298,795字节。独立入口、UI调用信息和自带参考齐全。完整调用目录见[当前技能目录](../../README.md)。

## 按交付目标核对

|目标|实际结果|证据|
|---|---|---|
|35个独立入口|按指定清单逐项创建，名称完全对应，未使用一个总skill代替|当前manifest.json及原本地安装检查记录（旧检查脚本不随库分发）|
|任务方法与案例|各入口有操作/决策/产物/验收；正反案例和带版本历史自带按需读取|各安装目录SKILL.md及references|
|来源复核|88条技能历史映射，182个角色/原始行指针均与导出消息匹配|coverage/history-lessons-all.json、source-evidence.json|
|前史覆盖|54条登记：17主、37子；区分有实质记录、继承、计划、开工和空导出|coverage/history-threads.md/.json|
|逐项真实任务|35项各有同名实际任务产物；27项同时完成合成迁移与真实源应用，交付组8项完成真实源任务|目录每项试用链接|
|相邻任务选择|跨作者区分方法/实验/写作/图示边界；额外独立上下文检查35项描述、选择12个具体任务入口|validation/forward/route-selection.md|
|独立前向执行|未继承作者对话的agent实际调用4项技能，完成摘要、测量/假设及引用审计3项任务|validation/forward/review.md|
|实际文件制作|可编辑PPTX、矢量结果图、完整两页TeX/PDF投稿信副本，实际渲染并修正|validation/delivery、validation/layout|
|旧总skill收缩|仅保留路径/版本/项目事实和只读盘点；9份旧参考先核对完整备份再收缩|backups/project-context-shrink-proof.json|
|项目保护|D:/Code/Agentic AI全程只读，源/PPT/投稿材料未被本任务改写|validation/project-snapshot.json及最终git状态|

## 实际试用产物

选题/Method八项由实验作者交叉执行：问题卡、近邻差距表、可反驳假设、机制贯穿例、设计候选、数学反例、训练推理矩阵与英文Methods正文。[任务与范围](validation/methods/cross-review.md)。数学脚本math-check.py已实际运行，保存source hash及反例结果。

实验八项由方法作者交叉执行：测量定义、实验矩阵、预算公平台账、消融控制、迁移矩阵、失败分类、实际配对统计与来源追踪。[任务与范围](validation/experiments/cross-review.md)。analyze-runs.py实际重算30条合成seed日志，给均值、配对差、探索性区间与精确符号翻转结果，没有把5seed共享题库当5000独立测试样本。

写作/文献十一项是作者实际自测，再由主agent抽查并接受前向摘要测试：英文/中文实际成稿、论证图、文献地图、Late Chunking正文1–10页精读与图页检查、RECOMP实际PDF/bib核对。[作者自测范围](validation/writing/REPORT.md)。自测没有标成盲测；正式版文献元数据未实时访问的部分仍保留待核。

图示/交付八项由主agent实际执行并接受跨作者入口审查及成品复核：语义设计、原生可编辑图、可重建结果图、指定合稿审查、Discussion替换段落、正式投稿信副本、字段台账和实际TeX编译。它们只存在本包隔离目录。

|可打开产物|实际检查|
|---|---|
|[最终方法图PPTX](validation/delivery/agentic-framework-v3.pptx)、[预览](validation/delivery/agentic-framework.png)|18原生shape、11原生connector、0图片；finalizer包/几何/字体/重新导入检查，最终文件重导入后渲染；逐图观察箭头与文字|
|[真实表格转图PDF](validation/delivery/agentic-results.pdf)、[SVG](validation/delivery/agentic-results.svg)|从指定TeX表解析并输出CSV，matplotlib实际运行，查看修正数值拥挤与图例覆盖；无原始不确定性就不添加误差条|
|[合成seed图](validation/delivery/synthetic-results.pdf)|区分seed离散与测试总体不确定性，明确Synthetic，未暗示真实训练|
|[投稿信PDF](validation/layout/output/main.pdf)、[源TeX](validation/layout/main.tex)|Tectonic 0.17.0隔离编译成功，两页逐页渲染/观察；保留五篇比较和发表后开放代码承诺|

制作过程中确有错误并修复：首版PPT箭头端API语义导致反向，视觉检查后改目标端；首张结果线图标签拥挤，改分组柱图并把图例移出数据区。失败候选在私有构建目录保留，不当作最终交付。

## 交叉发现与已经落实的技能修正

1. 同一y及冻结f派生e不自动增加原始人工标签信息。baseline-fairness已改为分别核标签权限、样本数、派生目标、计算和使用方式；不能将监督目标结构等同额外标签预算。
2. 摘要入口原会无条件同时交标题/关键词，前向测试指出范围张力后已改为按本轮请求交付；只要摘要不强制附带其他产物。
3. 历史v1与当前合稿token-loss不同。试用已按精确路径和hash标明，不把不同版本的基础项/决策项关系混为同一方法。
4. 合成日志每组恰700接受仅支持observed coverage；缺tau、分数和阈值选择记录，不能独立证明calibration-only阈值流程。各任务保留该缺口，没有改fixture掩盖。

跨组记录：[方法/实验匿名评议](validation/anonymous-review-methods-experiments.md)、[写作组对交付组入口审查](validation/cross-review-writing-to-delivery.md)、[独立前向检查](validation/forward/review.md)、[成品交叉检查](validation/delivery-cross-review.md)。

## 历史读取的准确范围

原始inventory含整理-v3自身共55项；前史排除其自身为54项。50条读取选定实际导出消息（短消息完整、长消息选段），1条只见共享继承消息，2条完整开工消息，1条空导出只登记元数据。37子线程中32有实质性历史发现/修订记录，1仅计划、1共享继承、2仅开工、1空导出。文件/Git维护主线程在35科研技能范围外，保留映射和排除理由。

这不是复查所有原工具流、所有截图、所有历史编译输出。子线程共享父文本不作为独立科学证据，role=user的子派发不自动当作人类纠正。每条记录可按UUID、角色、原rollout行、原文hash和选段回查。

## 独立性与实际边界

单个skill入口不要求总skill，也不依赖Agentic AI绝对路径；项目符号、单峰、LoRA、页号、配色和信件页数只放在带版本案例中。用于别的学科需要重新判断该学科方法与现有材料。底层PPT/PDF/TeX操作交给已有工具能力，没有新建通用训练/复现系统。

结构检查35/35通过官方quick_validate、YAML/UI、调用prompt、相对链接及控制字符检查。检查脚本源证据角色/行号与当前安装内容，不能证明每条科学论断真实或所有任务成功。作者自测、跨作者试用、独立前向测试、源码核对、真实日志/训练复现分开记录。

本轮未运行真实模型训练或完整实验复现，未核全部原始日志，未做全网最新近邻检索；PPT实际导入和渲染通过，但未在PowerPoint/WPS界面打开或做拖动跟随测试。投稿信仅本地副本，未访问/填写/提交投稿系统，没有新公开或外部发送。

## 最终收尾

重建历史后选择性补充16条独立经验到8项技能，来源为真实assistant子线程审查，已标明历史层级和新任务边界；不把这些当作者背书或新复现。补充材料与新增相对链接通过复核。投稿信的采纳率另加state s=1条件分母，重新编译仍为两页，独立复渲染与交付PNG逐像素一致。最终成品交叉检查没有未处理的视觉或转述待办。

旧skill及完整旧参考见backups/agentic-ai-project-before-split；新库与报告另打包research-skills-20261101.zip，保留独立安装文件和验证产物，不打包运行时依赖。


## 仓库整理说明

以上是2026-11-01原始制作验收的记录，描述的是当时本地只读试用，不代表之后Git发布阶段仍未写入仓库或未上传。当前库的安装、可移植性与发布校验见[仓库验收说明](../../docs/validation.md)。原版旧总skill和失败候选仅在原环境归档，不重复上传；本文中的本机绝对路径与旧备份路径只作历史定位。当前库导航与可打开产物使用相对链接。
