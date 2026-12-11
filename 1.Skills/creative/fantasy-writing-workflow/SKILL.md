---
name: fantasy-writing-workflow
description: 古典西幻（魔戒向）长篇小说分阶段门禁写作工作流 Skill：内含五件写作母规则、魔戒邓嘉宛译本文风参考语料、填表模板与全套 Python 自动化门禁/自查/归档引擎，支持一键初始化独立新书工作区。
---

# 西幻纯净写作工作流（fantasy-writing-workflow）

本目录位于 `D:\Repository\Spark Hub\Skills\fantasy-writing-workflow\`，是一套**空白西幻长篇写作流水线 Skill 与新书脚手架**，不是任何原作品的续写副本。

- **保留**：五件母规则（`Rules/`）、两张速查卡与备料 Schema、`References/` 魔戒文风样本/切片/取样、填表模板（`Templates/forms/`）、空白新书存根（`Templates/workspace-stubs/`），以及任务包构建、阅读门禁、检索索引、出稿入口、自查、归档、可选 diff 与回归测试引擎（`Code/`、`Tests/`）。
- **不包含**：任何原作品正文、AI 底稿、剧情讨论、人物卡、世界设定、私人记忆、历史收据、旧任务包、旧报告或机器绝对路径。
- **使用红线**：严禁直接在 `Spark Hub` 母版目录上开写正文！必须先用 `Code/init_book.py` 初始化独立新书工作区，每本新书使用各自独立副本。

---

## 一、一键初始化独立新书工作区

环境要求：**Python 3.12+**（仅用标准库，无需安装第三方包）；所有命令统一加 `-B -X utf8`，路径含空格（如 `Spark Hub`）一律双引号包裹。

```powershell
# 初始化一本全新作品的独立工作区（自动复制 Code/Rules/References/Templates/forms + 生成全部空白运行槽、初始索引与记忆清单）
python -B -X utf8 "D:\Repository\Spark Hub\Skills\fantasy-writing-workflow\Code\init_book.py" "<你的新书目录路径>"
```

初始化完成后，将 `<你的新书目录路径>` 设为 AI 工作区目录，并在该新书根目录运行后续全部命令（AI 执行细则见 [AGENTS.md](AGENTS.md) 与新书内的 `State/progress.md`）。

---

## 二、第一轮：初始化新作品内容（每本书只做一次）

在新书工作区中新建 AI 会话，替换方括号后发送：

```text
接入当前工作区。这是一个全新的作品，不是任何旧书的续写。
先按 AGENTS.md 读取接入入口。请帮我初始化项目，只做定位、最小设定、人物卡和空白章纲，不写正文、不生成就绪任务包。
作品暂名：[书名]
题材和基调：[古典西幻／冒险／群像等]
主角：[姓名、身份、年龄或待定]
我已确定的世界设定：[填几条即可]
我想保留的写法：[使用 Rules/ 焚诀及魔戒向文风，或说明调整要求]
我明确不想写的内容：[填写]
不确定的地方逐项问我，不要替我定设定，也不要读取其他项目来补空白。
```

若暂时只有一个灵感，可先说：
> “先和我讨论作品定位，每轮只提几个关键问题。没有确认的内容都写成待定，不自行定稿。”

确认设定后再落盘：
> “以上这些确认。把已确认内容落盘到 `World/`、`Characters/`、`Memory/project/memory.md` 和 `Ledger/chapter-plan.txt`，未定项保留待定；同步 `Code/glossary.py`、`Code/build_index.py` 的词表并刷新索引与记忆清单。完成后告诉我下一轮该说什么，不写正文。”

> **提醒**：模板中的“第 1 章 待定”只是结构占位，不等于已批准第 1 章内容；未批准前不得把 `details_approved` 标为 `true`，不得生成 READY 任务包。

---

## 三、每章标准 5 步闭环（每步新开会话，落盘交接）

> **最短记忆版**：初始化只做一次；每章按 **「讨论章纲 → 制作任务包 → 出正文底稿 → 作者修改定稿 → 归档验收」** 循环，每个主要环节新开会话，切勿把全部步骤挤进同一长会话。

### 第 1 步：讨论章纲（新开会话）

```text
接入当前工作区，本轮只讨论第[N]章章纲，不写正文、不建任务包。
我的想法是：[填写本章想发生的事情]
请依据当前项目已确认设定（World/、Characters/）和真实归档前情（Chapters/），和我敲定本章事件、场景顺序、人物选择、因果、知情边界及章末落点。
不要把未来计划当成已发生事实，未定问题先问我。
```

讨论认可后确认落盘：
> “本章细节按刚才确认版敲定。请把完整确认内容写回 `Ledger/chapter-plan.txt` 的第[N]章，状态推进为 `- 状态：细节讨论敲定已落实，进入写文阶段。` 未确认的不要加。只落地章纲，不出稿。”

### 第 2 步：制作任务包（新开会话）

```text
接入当前工作区。请依据已敲定的第[N]章章纲，制作 full-read-v1 出稿任务包。
本轮只备料、构建、体检，不写正文。
请实际核对本章角色、设定、前情与两片 References/samples/ 魔戒取样，列完整阅读清单并绑定真实源件哈希；有揭示边界的只列已核准范围。
批准原文与出稿版细节要忠实对应，不增删剧情或情绪分量；不能自动替我确认未批准内容。
首次无 State/packs-manifest.json 时按流程初始化；已有 manifest 不得重置绕过冲突。运行 Code/health_check.py 无 ERROR 后，给我任务卡、Z 包路径和下一轮出稿话术。
```

- 第 1 章无前章正文，不允许伪造前情；第 2 章起须承接 `Chapters/` 中真实归档的第 N-1 章。
- **禁改生成件**：不要手改 `Packs/chapter-NNN-pack.txt` 或 `Packs/z-common-rules.txt`；修改源章纲/角色/设定后重跑 `Code/build_packs.py`。

### 第 3 步：出正文底稿（新开会话）

```text
接入当前工作区，请按已就绪的第[N]章任务卡出稿，我授权本章开写。
任务卡：[填 Packs/chapter-NNN-pack.txt 真实路径]
Z包：[填 Packs/z-common-rules.txt 真实路径]
本轮只出稿，不做归档，也不临时检索补料。
按 full-read-v1 清单用原生 read 实际读完源件，受限源只读已核准范围；用 Code/reading_gate.py 按当前会话留阅读回执，verify 通过再写。
贴全文前仅作一次允许的机械校对；然后给我完整正文、用原生 write 落盘一次到 Drafts/、运行一次 Code/run_scan.py 输出报告到 Outputs/、汇总后停止。不要在自查后循环改稿。
```

### 第 4 步：作者人工修改并确认定稿

- 作者复制 `Drafts/` 中的主底稿自行修改（可另存待提交文件或直接在新会话贴全文），不要覆盖 `Chapters/` 已有章节，不要把底稿与定稿混为一个来源。
- 仅需审稿意见时：*“这章只做审稿，指出具体问题和位置，不改文件、不归档，最终由我决定。”*
- 仅按清单定点修改时：*“仅修改我列出的三点：[列出]。其他情节和用字不动。保留原稿，不自行归档。”*

### 第 5 步：提交定稿并归档（新开会话）

```text
接入当前工作区。下面这个文件是我已确认的第[N]章最终定稿，请归档。
定稿文件：[真实相对路径（或直接贴完整正文）]
最终标题：[标题]
AI主底稿：[Drafts/ 下真实路径；若不知道请核对，严禁伪造]
请保持我的用字不变，按 Code/archive_chapter.py 入库一次，完成 Index/、Ledger/、Characters/、World/、已用预设退役、State/progress.md 和 Memory/project/ 的同步，刷新 Memory/manifest.json，集中填收据并执行 --complete 验收。
只同步定稿实际发生的事实，底稿里被我删除的内容不要补回。没有验收通过不能说归档完成。归档后不继续写下一章。
```

---

## 四、常用维护短话术

1. **只接入不执行**：*“接入当前工作区，只读接入三件，报当前进度后停，等我指令。”*
2. **更新角色卡或设定**：*“本轮只更新[人物／设定]：[具体内容]。先核对正文是否冲突，冲突先问我；备份原件，更新索引和记忆，并检查未归档任务包是否失效。不写正文。”*
3. **源件变更重建任务包**：*“第[N]章源件已变，请重新核对并按正常流程更新 `State/packs-preparation.json`、构建和体检。不要手改任务卡，不重置 manifest，不重建已归档章。”*
4. **归档中断恢复**：*“上一轮归档中断。请先读取 `History/receipts/` 现有收据和文件，列出已完成与未完成项，按真实证据恢复。不要再次入库，不覆盖正文，不跨到下一章。”*
5. **只读复核归档**：*“请对这份已完成收据执行只读 `--verify` 复核：[收据路径]。不重跑入库或 `--complete`，不改历史哈希。”*
6. **可选文风复盘**：*“本轮只用 `Code/overfit_diff.py` 对比第[N]章 AI 底稿与我的定稿，区分拆段、标点和真实语义改动，给出问题与候选规则。不要自动改协议，不追改历史正文。”*
7. **脚本连续失败止损**：*“先停止重复执行。告诉我失败在哪一步、已改动什么、哪些文件仍安全，以及下一步最小修复方案。”*

---

## 五、核心命令速查（新书工作区根目录运行）

```powershell
# 索引与记忆
python -B -X utf8 Code/build_index.py
python -B -X utf8 Code/build_character_index.py
python -B -X utf8 Code/verify_memory.py --refresh

# 任务包首次初始化与单章构建/体检
python -B -X utf8 Code/build_packs.py --init-manifest --check
python -B -X utf8 Code/build_packs.py --init-manifest
python -B -X utf8 Code/build_packs.py --chapter 1 --check --require-ready
python -B -X utf8 Code/build_packs.py --chapter 1 --require-ready
python -B -X utf8 Code/health_check.py --chapter 1
python -B -X utf8 Code/draft_entry.py inspect --chapter 1

# 出稿阅读门禁与自查
python -B -X utf8 Code/reading_gate.py start --chapter 1 --session-id "<会话ID>"
python -B -X utf8 Code/reading_gate.py record-batch --receipt "<回执路径>" --session-id "<会话ID>" --entries-json '<JSON数组>' --confirm-read
python -B -X utf8 Code/reading_gate.py verify --receipt "<回执路径>" --session-id "<会话ID>"
python -B -X utf8 Code/run_scan.py "<底稿路径>" "<Outputs报告路径>" "<标签>"

# 归档入库、验收与可选复盘
python -B -X utf8 Code/archive_chapter.py --chapter 1 --final "<提交稿>" --title "<标题>" --user-record "<作者原话>" --confirm-final --draft "<主底稿>"
python -B -X utf8 Code/archive_chapter.py --complete "<收据路径>"
python -B -X utf8 Code/archive_chapter.py --verify "<收据路径>"
python -B -X utf8 Code/overfit_diff.py 1
```

---

## 六、不要做的事（作者与 AI 共守边界）

- 不必手填哈希、阅读回执、manifest 与归档收据：交给能操作文件的 AI 按真实证据执行，但 AI 绝不能替作者确认剧情。
- 不要把“聊完觉得可以”当成已落盘，每轮结束必须核对落盘文件路径。
- 不要为了通过体检编造前情、补人物、伪造阅读回执或自动批准。
- 不要手动编辑 `Packs/` 下的受管任务卡；修改源件后走正常重建。
- 不要删除主底稿、已归档正文、收据或历史记录，也不要覆盖已有自查报告。
- 机械检查 PASS 只代表规则门禁与统计机制通过，不代表文学质量与逻辑无误，定稿裁决权始终归作者。
- `References/` 为外部原著/译文参考，权利属于相应权利人，本 Skill 保留参考不构成公开再分发授权。
