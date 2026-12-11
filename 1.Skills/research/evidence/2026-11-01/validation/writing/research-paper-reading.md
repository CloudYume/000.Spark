# research-paper-reading：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 真实任务：Late Chunking独立有界精读

实际来源：D:/Code/Agentic AI/literature/thematic-reading/retrieval-and-indexing/Late-Chunking-Contextual-Chunk-Embeddings-Using-Long-Context-Embedding-Models.pdf；首页arXiv:2409.04701v3，2025-07-07。实际提取全14页文本；本次精读范围正文p1–10，p11–14文献/附录未系统解读。实际渲染并查看p4 Figure2、p8 Table2/Figure3/Figure4；其他图表按提取文字理解，未声称逐页视觉验收。

### 从困难到机制

论文p1–2指出短块检索和长距离语义依赖之间的张力。原文Berlin例子中，后句的“its”“the city”需借前句才能确定对象；先分块再各自编码可能丢掉该上下文。Table1中后两句对Berlin的余弦相似度由0.7084到0.8249、0.7535到0.8498。它们是示例相似度，不是检索准确率，也不是机制因果证明。

Late Chunking把长文先送入embedding模型的Transformer部分，得到每个token的上下文化向量，再按块边界做mean pooling。p4 Figure2左边是每块独立进编码器并池化；右边先一次文档编码，再对各块向量池化，虚线表示上下文关系。这不会把每个chunk改成全文文本，也不同于ColBERT在检索时保留全部token并做late interaction。

### 符号与执行闭环

p5 Algorithm1：T是原文，S是分块策略，c1…cn是文本块，tau1…taum是token，oi用于把字符块映射到token边界，theta_i为上下文化token向量。块i的边界为[a_i,b_i]，e_i=sum(theta_j,j=a_i…b_i)/(b_i-a_i+1)。这里是对已编码的局部token池化，不是对独立块重新编码。

自拟例：两句“Berlin is a city. Its population grows.”被分成两个块。整个token序列先编码，所以第二块的Its向量可利用第一句；池化仍只包含第二块对应token。若token边界跨字符边界，要用offset映射而非假定每字符一个token。特殊CLS/SEP/instruction的归属在p7说明，复现时应按模型处理。

p5 Algorithm2针对超出窗口的文档，划分有重叠的macro-chunk，分别长文编码，并在拼接token表示时去除重复区。它在窗口内保留更多上下文，并非让有限窗口看到任意长全文。原文p4提到内存“exponentially”增长，该表达不应当作一般Transformer复杂度定理照搬；常规全注意力的注意力矩阵开销是长度平方阶，具体实现另查。

### 可选训练与公式

p6 Section3.2需要(q,d,<start,end>)，query正常编码，document先长上下文编码，仅对标注span池化得到正例向量。InfoNCE为负log[exp(s(x_i,y_i)/tau)/sum_j exp(s(x_i,y_j)/tau)]按批求和，其他文档作批内负例；再加交换query/document方向的损失L_pairs=L_NCE(B)+L_NCE(B†)。tau是温度，不是token。基础late chunking不要求新增训练，这一span训练是可选强化，两者不能混成“必须标注才能用”。

### 实验与图表

p6–8 Section4.1先取chunk近邻，再把重复document只保留首次出现，最后计算文档级nDCG@10。Table2比较3模型×4数据集，固定token、句子、语义三类边界。固定256-token边界平均52.2→54.0；但SciFact/Nomic为70.7→70.6，不能写每项均提升。句子边界均值52.4→54.3是表面1.9个百分点，不是1.9%相对提升；文本报告更精细相对改善来自未四舍五入数据，不能反推精确数。

p8 Figure3横轴chunk size，纵轴nDCG@10百分数；蓝naive绿late。NFCorpus和若干自然长文任务小块有优势；Needle/Passkey的大块区间late更差，与正文“无关上下文可能无益”相符。图柱未提供具体标签，不能报目测精确数。Figure4为不再截断的long late chunking，不能把其与截断实验的所有差异只归因于新训练。

p9 Table3检验span pooling训练，通常小幅改善但不是严格逐格占优；例如J3/TriviaQA/SciFact的72.28低于mean的72.56。p10 Table4为虚构金融文本上的小规模与LLM contextual embedding比较，不是全面成本—效果基准。总体上机制利用长上下文更新局部表示，适合跨块语义依赖；无关上下文、多窗口截断、模型和检索评价口径会影响效果。未执行代码或训练复现。

## 合成迁移读图练习

把上述分母检查迁移到fixture：70%是coverage，MLP域内3.1143%是accepted错误率；五seed共用测试集，不能成为5000独立案例。这个练习有助于检查阅读方法迁移，不替代真实论文精读。
