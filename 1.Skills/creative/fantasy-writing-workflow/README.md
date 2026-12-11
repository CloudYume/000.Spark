# fantasy-writing-workflow（西幻纯净写作工作流 Skill）

位于 `D:\Repository\Spark Hub\Skills\fantasy-writing-workflow\`，是经过结构化重构的古典西幻（魔戒向）长篇写作工作流 Skill 与可移植新书初始化脚手架。

> **核心理念**：将“可复用的规则、语料、脚本、测试”留在 Skill 本体，将“开新书后才写入的 20 个运行目录与 14 份空白存根”交由 `Code/init_book.py` 一键生成——Skill 目录零空书架、零 `tmp/` 误导名、零 `__pycache__` 污染，同时 100% 保留原有全链路写作门禁与回归测试。

---

## 目录结构（根目录仅 8 项）

```text
fantasy-writing-workflow/
├── SKILL.md                  # 标准 Skill 入口：定位、一键开书命令、6 阶段完整闭环与话术
├── AGENTS.md                 # AI 协作红线、新会话接入与不可绕过的门禁契约
├── README.md                 # 架构总览、模块表、测试与备份说明（本文件）
├── Code/                     # 集中化 Python 引擎（18 模块，仅标准库，统一依赖 paths.py）
├── Rules/                    # 8 份规则、速查卡与备料 Schema（全英文 kebab-case）
├── References/
│   └── tolkien/              # 22 份《魔戒》邓嘉宛译本文风语料（样本、统计、9 切片 + 9 取样）
├── Templates/
│   ├── forms/                # 3 份空白填表模板（章节讨论、角色卡、世界设定）
│   └── workspace-stubs/      # 14 份新书初始空白存根（由 init_book.py 写入新书工作区）
└── Tests/
    └── test_workflow.py      # 端到端合成回归测试（全部写入系统临时目录，零污染）
```

---

## 核心模块一览

### 1. 规则层（`Rules/`，8 份）
| 文件 | 角色 |
|---|---|
| `core-craft-v4.txt` | 五件母规则 #1：西幻核心写作技法（焚诀 v4） |
| `anti-overfit-protocol-v4.txt` | 五件母规则 #2：西幻特化防拟合协议 v4（含附录 C 唯一数值阈值表，供脚本自动读取） |
| `lexicon-v4.txt` | 五件母规则 #3：西幻词表 v4（禁用词 / 限量词 / 材质词） |
| `overfit-handbook-v2.txt` | 五件母规则 #4：过拟合诊断与改写手册 v2 |
| `style-card.md` | 五件母规则 #5：西幻出稿文风卡 |
| `chapter-quick-card-v2.txt` | 备章与审稿速查卡 v2 |
| `overfit-redline-card.txt` | 过拟合红线速查卡 |
| `prep-schema.md` | `State/packs-preparation.json` 备料字段与工具边界技术说明 |

### 2. 自动化引擎（`Code/`，18 个模块）
- **单一路径真源与开书脚手架**：`paths.py`、`init_book.py`
- **任务包与出稿门禁**：`build_packs.py`、`prep_pipeline.py`、`health_check.py`、`draft_entry.py`、`reading_gate.py`
- **文体度量与自查复盘**：`prose_metrics.py`、`run_scan.py`、`overfit_diff.py`、`overfit_summary.py`
- **静态检索与正文读稿**：`glossary.py`、`build_index.py`、`build_character_index.py`、`search_chapters.py`、`read_draft.py`
- **归档与记忆校验**：`archive_chapter.py`、`verify_memory.py`

---

## 快速开始与回归验收

Python 最低要求 **3.12+**（仅标准库，无需 `pip` 安装任何依赖），所有命令统一加 `-B -X utf8`：

```powershell
# 1. 一键初始化独立新书工作区（新书内将自动生成 Chapters/Characters/World/Ledger/Drafts/Packs/Memory/History/Outputs/State/Index）
python -B -X utf8 "D:\Repository\Spark Hub\Skills\fantasy-writing-workflow\Code\init_book.py" "<你的新书目录路径>"

# 2. 在 Skill 目录运行全套回归测试（纯合成数据，全部写操作隔离在系统临时目录）
python -B -X utf8 -m unittest discover -s Tests -v
```

---

## 原始未改母版备份与版权声明

- **原始未改母版备份**：`D:\Repository\提示词\01-写作工作流\西幻-纯净工作流程包\`（73 文件原始 `文件清单-sha256.json` 完整保留未动，仅作历史只读备份）。
- **测试边界**：回归测试通过仅表明任务包、阅读门禁、自查、记忆、归档与初始化脚手架的机械机制正常，不证明文学质量，也不替代作者逐章审批与定稿。
- **版权声明**：`References/` 包含外部《魔戒》原著及邓嘉宛等译本文风样本，版权归相应权利人所有；本 Skill 仅作个人笔法参考，不构成公开再分发授权。
