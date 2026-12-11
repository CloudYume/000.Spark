# paper-language-revision：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：摘要语言与事实同步修正

原稿位置：controlled-study.md Abstract draft。替换稿：

We examine a risk calibrator that predicts error from the logits of a frozen classifier. In the supplied five-seed records, the MLP configuration reduces mean in-domain selective error from 4.91% to 3.11% at 70% observed coverage, but increases shifted-domain error from 6.97% to 7.40%. The seeds share a fixed test set of 1,000 examples per domain. At inference, the calibrator uses logits alone and rejects predictions whose estimated risk exceeds the calibration-set threshold.

修改依据：移除first/universal/MLP alone；按日志改4.7；删除5000独立样本；离线真值比较不再放进在线路径。稿外保留阈值协议需核，不能把润色当作实现验证。

## 真实项目：从v2 Discussion局部精修

来源句位置：writing/v2/discussion.tex中段标题The proxy connects the training construction to deployment，第三句以下；原句将proxy结果称作从记录训练信号到推理响应的路径。

修订段：

Replacing the payload record with a consistency-and-corroboration proxy preserves part of the reported gain while changing the balance between incorrect and correct adoption. This result examines how response learning depends on the quality of its training records. At inference, the trained policy emits a response without gold labels or paired rollouts; the proxy estimates the payload relation during training and does not supply the withheld-episode outcome needed to reconstruct a full training cell online.

语义核验：依据v1 method.tex:168–181明确训练proxy与在线policy；保留“部分收益”而不引入数字；避免把“连接部署”扩大为全状态在线可得。此变动包含技术澄清，已明确说明，不伪称只是词汇润色。
