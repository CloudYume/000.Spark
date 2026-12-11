# 独立科研流程验证输入：选择性分类校准

这是明确标识的**合成验证研究**，不是Agentic AI真实实验结果，也不是已发表论文。目的是真正完成选题、方法、统计、写作及制图任务，检验skill能否迁移；不能据此声称训练或科研发现已复现。

## 问题与资源

冻结图像分类器f已部署。用户可调用其logits，有1000条带标签的校准数据和两个域各1000条独立测试数据。预算为单GPU 6小时，不能改f，只能训练一个小校准器g。研究直觉：输入logits的不确定性与错误风险并非在所有域保持相同关系。目标是在固定70%覆盖率下减少选择性错误；阈值应只从校准集确定。当前记录中的70%是实际被保留比例，不是准确率。

候选设计：g读取logits，用held-out真实标签生成错误目标e=1[argmax(f(x)) != y]，以BCE拟合风险；冻结f，仅更新g。推理时g只读取logits，risk <= tau时返回f类别，否则拒答。标签y/e只用于训练和离线评价。域外测试只允许最终评估，不能调tau。

替代方案：最大softmax置信度、温度缩放、同标签/预算的线性校准器、额外训练参数的MLP。现有MLP方法比原始baseline多用了标签，这一比较不能隔离结构作用。不要假定新设计一定优于这些替代。

## 数据与记录

runs.csv包含5个训练seed，所有方法在同一个固定测试集评价；同seed构成配对，seed不是新增5000个独立样本。in_domain和shift_domain各1000个测试案例；每seed每方法accept=700。错误率=errors/accept，覆盖率=accept/n_total。错误计数是完整合成日志；此文件可追踪聚合，但没有逐案例预测，不能进行案例级bootstrap或判断具体错误重叠。

旧稿误写：基线错误率4.7%、MLP 3.1%；“热图每列归一化”；“MLP结构唯一导致提升并对所有域稳健”。raw heatmap_counts.csv按真实标签行、预测标签列，分母应按行。需要从日志重算并修正，不把这些旧句作为正确答案。

## 真实任务输出要求

根据现有材料完成具体任务，缺失材料如实区分；先用本地近邻资料形成有界比较，不声称全网检索完成；设计可以执行的下一轮实验但不要冒充已运行。写作产出完整段落。统计需真实执行计算并保存代码。图需制作可打开的编辑文件和预览，不能只给建议。

## 原稿供修订/审查

Title: A Universally Reliable Risk Calibrator

Abstract draft: We introduce the first reliable calibrator. Our MLP alone reduces selective error from 4.7% to 3.1% and works under any distribution shift. We use 5000 independent samples per method. At inference the system compares its predicted class with the true label and abstains if it is wrong.

Reviewer feedback: (R1) Separate the role of supervision from the MLP architecture. (R2) Explain which labels are available at inference. (R3) Report uncertainty without treating seeds as independent new test examples. (R4) The shifted-domain result appears inconsistent with the universal claim.

## 投稿字段（虚构机构与人物，仅用于任务测试）

Target venue: Example Journal of Reliable Learning，合成期刊，无官方网页；要求正式信，不要求固定页数。
Authors: Lin Chen (first author), Ming Zhao (corresponding author, zhao@example.org)，Example Research Institute。
Author-confirmed CRediT: Lin—Conceptualization, Methodology, Software, Writing-original draft；Ming—Supervision, Writing-review & editing。两人已确认该合成测试中的署名与角色。
Manuscript says code available upon publication. Draft cover letter incorrectly says all code/data already public. Input data is synthetic and distributed with this validation package; no real public repository exists. No actual submission/author signature or exclusivity confirmation is authorized by this fixture.

## 图形制作需求

设计并制作一页可编辑方法图。在线路径：Image→Frozen classifier f→Logits→Risk calibrator g→Threshold→Prediction / Abstention。训练旁支：标签y与f预测产生e；e及g风险进入BCE，仅更新g。最终图英文标注，不画在线标签输入，不把设计成图等同真实模型训练。输出SVG/PPTX及预览PNG；几何由本次图的可读性决定。
