# paper-related-work：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：Related Work成稿

Selective classification studies how prediction quality changes when a model is allowed to reject inputs. Geifman and El-Yaniv's work provides a direct starting point for describing the coverage–risk trade-off, so a learned risk score should be positioned within this setting rather than presented as the introduction of selective prediction itself. Confidence calibration addresses a related but distinct object. Guo et al. examine calibration in modern neural networks and methods including temperature scaling; calibration quality does not, by itself, establish robustness of selective risk under every distribution shift.

Evaluation under dataset shift provides the second axis of comparison. Ovadia et al. study predictive uncertainty beyond the training distribution, motivating an explicit separation between in-domain improvement and shifted-domain behavior. Our bounded study compares logit-based selection scores with a frozen classifier, including a supervision-matched linear alternative. Its question is whether the learned error ranking remains useful across domains, not whether uncertainty estimation or abstention is new.

来源：local-literature.md三项测试用简述；未读三篇全文，因此不增添机制细节或具体数字，不标为全网文献比较完成。

## 真实项目：核对RECOMP原文后的比较段

Selective evidence processing can act before a language model integrates retrieved content. RECOMP trains extractive and abstractive compressors to produce concise, task-useful summaries and permits an empty summary when retrieved material is unhelpful. This design controls what enters the language model's context. Our response construction instead attaches additional feedback to the response emitted after a tool return, using a call-level payload record and a shared withheld-episode outcome. The distinction concerns the supervised decision and its recorded context; it does not imply that prior evidence selection lacks learnable feedback.

实际来源：本地RECOMP arXiv2310.04408v1，p1 abstract/introduction、p2 Figure1说明；v1 method.tex:40–108及183后目标。正式稿引用键arxiv231004408指向2024 ICLR条目（v2 references.bib:362–368），该正式版本标题/支持性尚未与当前本地预印本逐项核对，故本段比较明确依据本地v1，不自动宣称完成正式版审计。
