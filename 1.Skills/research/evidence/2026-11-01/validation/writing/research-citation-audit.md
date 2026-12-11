# research-citation-audit：实际任务产物

作者自测，2026-11-01。每项均按对应独立SKILL.md完成一次合成迁移任务及一次真实项目只读应用；不是盲测，不代表实验复现或整体科学正确性证明。

合成输入为本包fixtures/controlled-study.md、runs.csv、local-literature.md。统计描述从runs.csv实际计算，脚本与descriptive-results.json保留；未进行案例级不确定性推断。校准集阈值协议与每域恰70%接受的日志不能自动证明一致，需检查实际阈值记录。

真实项目输入为D:/Code/Agentic AI/writing/v1/method.tex（定义、support、目标与推理边界）、experiments.tex（main表、response表、transfer段），并参照writing/v2四章。本文示范只放在验证目录，不写回项目。真实实验数字仅据指定稿件表格核对，不声称回溯到原始训练日志。

## 合成任务：真实执行的本地书目与支持核对

BibTeX year=2018与local-literature.md给出的2017冲突；据给定PMLR70:1321–1330条目修为2017。保留guo2018calibration键以避免未检查全稿时破坏调用；键含2018不构成出版年份事实。只使用本地资料，未访问PMLR网页，不能报告“官网实时核验完成”。

```bibtex
@inproceedings{guo2018calibration,
  title={On Calibration of Modern Neural Networks},
  author={Guo, Chuan and Pleiss, Geoff and Sun, Yu and Weinberger, Kilian Q.},
  year={2017},
  booktitle={International Conference on Machine Learning},
  volume={70}, pages={1321--1330},
  url={https://proceedings.mlr.press/v70/guo17a.html}
}
```

命题“温度缩放保证所有偏移下风险不变”：不支持；简述只能支持其研究校准并比较温度缩放。改为“Temperature scaling is a calibration baseline”，具体性质待原文。

## 真实任务：RECOMP正文支持与版本检查

实际输入：writing/v2/related-work.tex的Selective evidence段；writing/v2/references.bib:362–368；本地RECOMP-Improving-Retrieval-Augmented-LMs-with-Compression-and-Selective-Augmentation.pdf，arXiv2310.04408v1，2023-10-06，读取p1–4并保存recomp-evidence.txt。

| 对象 | 实际证据 | 结论/处理 |
|---|---|---|
| 键arxiv231004408 | bib存在对应条目 | 键可解析，不需改名 |
| 压缩与选择进入上下文 | 本地p1 abstract给extractive/abstractive compressors，允许empty string | 支持RW句中“compresses context and selects what to include” |
| 前作只处理检索时机 | RECOMP已在返回后压缩并选择内容 | 不能用该引用支持“一切前作只做调用前决策” |
| 本地标题/日期 | Compression and Selective Augmentation；2023 arXivv1 | 本地预印本元数据可确认 |
| bib正式条目 | Context Compression and Selective Augmentation；ICLR2024；官方链接 | 是不同版本的记录；本次未访问官方，不仅据本地v1删Context或改2024为2023 |

可用于明确引用本地所读版本的独立候选条目如下；只有作者决定引用该版本并同步正文时才替换，不覆盖现有正式条目：

```bibtex
@misc{xu2023recompv1,
  title={RECOMP: Improving Retrieval-Augmented LMs with Compression and Selective Augmentation},
  author={Xu, Fangyuan and Shi, Weijia and Choi, Eunsol},
  year={2023}, eprint={2310.04408}, archivePrefix={arXiv},
  url={https://arxiv.org/abs/2310.04408v1}
}
```

核查范围：1个真实引用键、1段正文支持关系及1个本地版本；不是全库审计。未访问Scholar、正式ICLR页、DOI或作者页；正式版本细节待核。项目文件均未修改。
