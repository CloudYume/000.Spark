# 案例与历史经验：语言精修

## 自拟正反例

原文：`The method can significantly and comprehensively improve reliability because fewer incorrect predictions are accepted in our experiment.` 材料只给一个测试集的错误接受数，无统计检验。

修订：`The method accepts fewer incorrect predictions on the evaluated test set, indicating improved selection reliability under this protocol.` 若覆盖率不同，进一步改为直接描述观察，并在相邻句解释覆盖率权衡。不能用significantly代替明显，也不能由拒答增多推断同覆盖率选择能力提升。

原文：`Although our method only works in the reviewed settings, it may possibly provide some limited benefits in these settings.` 修订必须先读取结果，若实际有明确对照，则直接写对照发现；不要只是删only、limited后变成无条件有效。

技术反例：将“necessary condition”润色成“sufficient criterion”，或把“training-only label”改成“deployment signal”，虽然句子顺滑但含义错误。需恢复术语并核对上下文。

## 历史教训

- thread `01a12b42-9ef3-7f83-99e2-e27a634b900a` 用户行10要求高质量、没有AI感的Introduction/RW。推广为具体语言与结构修订，不推广成检测器规避承诺。
- thread `01a16cbd-4166-7622-a8bd-7ff7fa6a5fbe` 用户行807、823、873、897反复纠正防御语气；行1247要求润色与缩进；行1344讨论`\paragraph`换行。保留有效语气反馈，排版细节按当时模板理解，不形成普遍换行规则。
- 课程笔记thread `01a1102f-b413-7923-806e-620eacec295d` 用户行596、964要求逻辑连贯、避免大段、照顾初学者。这支持按受众组织过渡，不是所有论文都采用课堂讲解口吻。
- 示例和四层精修法是本轮归纳，自拟英文不是历史成稿。
