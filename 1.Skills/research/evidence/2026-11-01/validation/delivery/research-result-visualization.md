# 结果图制作实际试用

真实输入：当前合稿tables/tab-main-comparison.tex，GRPO clean pool、Ours recorded、Ours proxy三行；提取Clean/30% corruption下Retrieval和Execution的EM。输出agentic-results.csv/.svg/.pdf/.png；原制作脚本build-plots.py不随库分发；仓库重建入口为[render-results.py](../render-results.py)，直接读取保存的CSV转录与合成fixture。原始来源哈希及版本见plot-provenance.json。

数据从TeX行列解析，没有手写改好看的结果，也没有用主稿均值虚构置信区间。纵轴从0起，单位是EM百分数，三方法颜色一致；retrieval 46.53→37.76、45.13→42.08、43.95→40.25；execution 93.89→74.92、93.43→86.67、93.05→84.67。

图注成稿：Exact-match accuracy with clean and corrupted tool returns. Values are transcribed from the specified manuscript table for Qwen3-8B. Recorded and proxy variants improve accuracy over the clean-pool GRPO baseline under 30% corruption while showing lower accuracy on clean returns. Raw run-level uncertainty was not supplied; no error bars are inferred from the table.

迁移试用另以fixtures/runs.csv画synthetic-results.svg/.pdf/.png：逐seed散点和均值短线，不把共享题库的训练seed当独立题目CI。所有输出明确Synthetic。fixed tau与每组恰700接受无法由聚合日志同时证实，图注只报observed coverage。

已真实运行matplotlib并检查两个PNG。首稿线图数值拥挤，修为分组柱图，再将图例移出数据区域。SVG保留text便于修改，PDF为独立矢量产物。这里只核对稿表转图，不宣称原始论文数字已由日志验证。
