# 西幻纯净写作工作流 · AI 接入与门禁契约（AGENTS.md）

本文件适用于 `Spark Hub/Skills/fantasy-writing-workflow` 母版及由 `Code/init_book.py` 初始化出的每一本独立新书工作区。

> **母版红线**：如果当前目录位于 `Spark Hub/Skills/fantasy-writing-workflow`（无 `State/progress.md` 与 `Chapters/`），本目录为**只读 Skill 母版**，严禁原地写书、建任务包或创建项目记忆！须先运行 `python -B -X utf8 Code/init_book.py "<目标新书目录>"` 生成独立工作区。不得从其他工作区、云记忆、旧会话或任何原项目补人物、正文、剧情、设定和章次。

---

## 一、新书工作区新会话接入（必读三件）

进入已初始化的新书工作区后，按顺序原生 read：
1. `State/progress.md` 前 40 行（当前进度与执行细则）。
2. `Memory/project/memory.md`（本项目权威长期记忆）。
3. `Index/chapters.md` 前 30 行（真实归档章节速览；短文件读到末尾即可）。

纯接入会话只报当前状态并停止；用户给出明确任务时按所属阶段执行。若当前工具不支持本地文件读写或命令行执行，必须如实说明，严禁假装已读、已落盘或已验收。

---

## 二、标准分阶段流程

`初始化（Code/init_book.py + 设定/角色/章纲） → 章纲设计 → 任务包 → 出稿 → 作者修改并提交定稿 → 归档`

每个主要阶段另开新会话，交接只认已落盘文件。详细执行规则见 `State/progress.md`，备料字段约束见 `Rules/prep-schema.md`，可复制用户话术见 [SKILL.md](SKILL.md)。

---

## 三、不可绕过的硬门禁

1. **定稿主权**：定稿只能由作者明确确认提交；计划、AI 底稿、摘要均不自动成为正典。
2. **空白占位阻断**：`Ledger/chapter-plan.txt` 中的空白第 1 章占位不是批准章纲，严禁据此直接建立 READY 任务包或出稿。
3. **阅读门禁（`full-read-v1`）**：必须用原生 read 完整阅读任务卡清单中的真实源件（含 `Rules/` 五件母规则、相关 `Characters/`、`World/`、前情 `Chapters/` 与两片 `References/samples/`）；受限源只读已核准行范围。原生 read 后方可用 `python -B -X utf8 Code/reading_gate.py` 记录阅读回执（`start` → `record-batch` → `verify`），哈希不等于阅读。可并行分组 read、批量 `record-batch`，最后 `verify` 一次。
4. **出稿边界**：只取就绪任务卡（`Packs/chapter-NNN-pack.txt`）+ Z 包（`Packs/z-common-rules.txt`）及声明的完整阅读源，不在出稿会话临时检索补料。输出完整正文 → 原生 write 落盘一次到 `Drafts/` → 运行 `python -B -X utf8 Code/run_scan.py` 自查一次输出报告到 `Outputs/` → 汇总即停。**自查后不循环改稿重跑。**
5. **任务包完整链**：`Code/build_packs.py` 先 `--check` 预检，再正式生成，再跑 `Code/health_check.py` 体检；严禁手改任务卡、Z 包或 `State/packs-manifest.json` 绕过门禁。
6. **归档唯一入口**：统一使用 `python -B -X utf8 Code/archive_chapter.py`：入库一次、集中同步事实/索引/记忆并刷新 `Code/verify_memory.py --refresh`、集中填写收据后执行 `--complete` 验收；失败只补缺项，严禁假写完成状态，严禁跨过前章未完成收据。已完成收据仅用 `--verify` 只读复核。
7. **只增不毁**：`Chapters/` 正文、`Drafts/` 主底稿、`History/` 历史与收据均不删不覆盖；同章只有一个主底稿，未采用版本经作者确认移入 `Drafts/wip/`。
8. **正文纯净**：不自动输出内部推演、思考标签或将其混入正文；普通进度说明简短，创作结果完整。
9. **止损红线**：同一命令连续失败两次立刻停止并报告原因；严禁未经作者许可擅自修改 `Rules/` 协议或脚本门禁。

---

## 四、可移植路径与运行规范

- 所有脚本集中于 `Code/`，统一通过 `Code/paths.py` 相对当前工作区根动态寻址，严禁硬编码机器绝对路径。
- 运行环境为 Python 3.12+（仅标准库），所有命令强制携带 **`-B -X utf8`**（防止生成 `__pycache__` 与编码错误）；路径含空格时一律双引号包裹。
- 模型由作者选择，底稿署名按实际出稿模型如实记录。`Rules/` 五件母规则与 `References/` 随母版提供，其余项目内容从零建立。
