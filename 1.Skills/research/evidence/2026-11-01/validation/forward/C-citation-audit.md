# 单句引用及年份审计

核查日期：2026-11-01。实际来源仅为 fixtures/local-literature.md 的编号 1–3、本地测试用简述及其 BibTeX 片段；没有读取论文全文、访问出版网页、Google Scholar 或实时检索。该文件列出的真实出版物元数据被当作本任务的给定输入，不冒充独立验证的原始出版记录。

目标句：`temperature scaling guarantees reliability under any shift`。目标引用键：`guo2018calibration`。指向版本：本地资料所列 ICML 2017 / PMLR 70:1321–1330 版本。

| 条目 | 命题/字段 | 本地实际证据位置 | 判断与处理 |
| --- | --- | --- | --- |
| C1 | Guo 等研究温度缩放与置信度校准 | local-literature.md 编号 2：考察神经网络置信度校准，比较包括温度缩放在内的方法 | 本地简述支持这一收窄的主题陈述；尚未核到原文具体章节或实验。 |
| C2 | 温度缩放 guarantees reliability | 同一编号 2 明确说明它不是保证所有分布下风险不变的定理 | 不支持给定的保证措辞。reliability 本身未操作定义，校准也不能直接等同选择性错误、分类准确率或部署安全保证；删除保证表述。 |
| C3 | under any shift 的全称范围 | 编号 2 的否定边界；编号 3 仅称比较 dataset shift 下不确定性估计 | 本地材料不支持任意偏移的全称命题。不能用 Ovadia 的标题或简述代替读过全文、构造原文级反证或引用其具体数值。 |
| C4 | year={2018} | 编号 2 所列 ICML 2017；文件末段明确准许按已给来源修为 2017 | 将 year 改为 2017；此为本地来源支持的元数据修复，未独立访问 PMLR 页面。 |
| C5 | 键 guo2018calibration 与 2017 不同 | 给定 BibTeX 及末段对键迁移的说明 | 键只是标识，不强制跟年份一致。为避免未知全文调用失效，保留键；未提供完整稿件，不能声称已经检查全稿引用和孤立/重复条目。 |
| C6 | 作者、题目、venue、页码、URL | 编号 2 提供四位作者顺序、标题、ICML、PMLR 70:1321–1330 与 URL | 当前条目已有作者/题目/booktitle 与给定输入一致，未改；额外字段虽在本地给定，但本次只做最小年修复。未知 DOI 不猜填。 |

可支持的英文替换句（仅保证与本地简述相符，正式成稿仍需核原文）：

> Temperature scaling is a method studied for neural-network confidence calibration (Guo et al., 2017); the supplied local summary does not establish reliability guarantees under arbitrary distribution shift.

若要直接用作论文正文而不带审计来源措辞，建议只保留有界事实：

> Guo et al. (2017) study neural-network confidence calibration and evaluate temperature scaling as a calibration method.

这句话不保留未经证实的“任何偏移下可靠”推论。对 shift 的实证或定理陈述仍需读取目标出版版本后另行核查。

## 已交付修复与覆盖

修复条目见 corrected-guo.bib：保留原键、只改 year。通过本地文本检查确认 year=2017 且 key 保持稳定；未进行整稿 LaTeX 编译，因为没有提供稿件和调用图，也不能借语法检查证明真实性。

支持性：对 1 个目标句拆出的 3 个命题完成本地摘要层审计；全文/原始网页层面为 0/3。元数据：1 个年份错误依据给定本地元数据修复；其他现有字段仅与本地输入比对，没有完成独立出版源核验。未解决项是原文具体证据位置、完整版本核验、全稿引用键使用及跨条目重复情况。
