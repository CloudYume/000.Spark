# 科研框架图构思：真实方法任务

本项由图示组作者实际应用，非盲测。输入为当前合稿sections/methods.tex的eq:necessity、eq:cell、eq:answer_adv、eq:response_adv、eq:full_loss；哈希见actual-inputs.json。不是writing/v1/method.tex，两个版本的token mask不能混同。

读者主线：工具返回后必须生成adopt/override/re-query；训练用q/z形成分组和局部支持反馈，再以位置分配损失更新同一套适配参数。在线主干不输入gold、q或训练状态s。

|节点|职责与阶段|
|---|---|
|Task/context→Policy|实际在线生成，共享适配器|
|Tool call→Payload|外部环境返回，返回文本不等于策略生成token|
|Response token→Continuation|响应动作与后续生成；re-query受预算约束|
|Paired no-tool q + payload record z→s|仅训练；q为该次失败记录，不是能力不可能性证明|
|s→Answer/Response advantages|对应两种优势，图不声称两套独立模型|
|Both advantage terms→one adapter update|按token位置处理后作用于共享参数|

语义边表已落实在PPT原生连接：主干5条，q/z到s两条，s到两优势两条，两优势到共同更新两条。Answer→Response的依赖以Response框中的“+ answer advantage”表达；主干为一次交互展开，re-query回环以文字明确。完整算法的状态规则和预算分支仍由正文承担。

规格：1280×720横向画布；44px边距；在线蓝灰、训练记录浅赭、响应浅绿、共享更新淡紫，均为本图选择；节点正文21–22px，标题36px。最终preview见agentic-framework.png，原生对象版见agentic-framework-v3.pptx。非既有第五页修订，不动任何项目PPT。

边界路径：q=1,z=0且预算耗尽时不能沿图推出无限re-query；q=1仅说明此次paired失败。源稿代理段只替代z却还计算依赖q的s，故本图不画“proxy恢复全部在线状态”。该未解源问题进入审查，不借绘图编造估计器。
