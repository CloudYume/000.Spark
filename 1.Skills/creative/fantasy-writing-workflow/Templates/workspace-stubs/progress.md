# 西幻工作流 · 当前进度与执行必读

【当前进度】
- 项目：尚未初始化；作品名称、人物、世界设定均未填写。
- 已归档正文：0章。
- 下一章：第1章，只有空白结构占位，未讨论敲定、未备料、不可出稿。
- 本目录不继承任何原书人物、剧情、记忆、章节或历史。

一、会话分工
1. 初始化：作者提供作品定位与最小设定；AI只登记作者确认内容，未知保留待定。
2. 章纲设计：讨论本章事件、因果、人物选择、信息边界与结尾；作者确认后写入台账。
3. 任务包：按已批准章纲，实际阅读角色／设定／前情与两片文风取样，准备、构建、体检。
4. 出稿：只读就绪任务卡＋Z包及清单源件，输出正文、落盘、自查后停止。
5. 作者修改并提交定稿：不由AI自行认定底稿为定稿。
6. 归档：新会话入库一次、同步事实与记忆、完成收据验收。
7. 角色／设定修改与复盘：按需另开维护会话。
每段一个新会话，交接只认已保存文件；模型由作者选择，底稿记录实际出稿模型。

二、权威与目录
- 作品定位与设定：由作者建立，空白不等于允许AI任意补完。
- `Chapters/`（正文库）：作者确认的归档定稿；只供剧情、事实检索，不作为文体模仿库。
- `Drafts/`（底稿）：AI主底稿；同章唯一。未采用版本经作者确认进入 `Drafts/wip/`。
- `Ledger/chapter-plan.txt`（章节规划）：章次与未写计划唯一源；讨论不等于已经发生。
- `Characters/`（角色卡）、`World/`（设定）：已批准事实与边界；空白填表模板另放 `Templates/forms/`，不冒充有效角色或设定。
- `Packs/`（跑章包）：工具生成的任务卡和Z包；禁止手改。
- `State/packs-preparation.json`（备料配置）：准备配置，不是正典；不可伪造阅读或确认字段。
- `Memory/project/`（项目记忆）：本项目权威记忆，不接续其他项目记忆。
- `History/`（更新历史）：新项目实际授权、提交原文、备份和归档收据。
- 文风：`Rules/` 五件母规则（`style-card.md`、`core-craft-v4.txt`、`anti-overfit-protocol-v4.txt`、`lexicon-v4.txt`、`overfit-handbook-v2.txt`）；`References/samples/` 两片取样只取笔法。

三、初始化
1. 先使用 `python -B -X utf8 Code/init_book.py <新书目录>` 初始化独立工作区，不要直接在 Skill 母版上创作。
2. 使用Python3.12或以上；DSH查询可用运行时，命令示例的python代表该实际解释器。
3. 作者确认定位、最小世界设定和首章人物，填入 `World/`、`Characters/`、`Memory/project/memory.md` 与 `Ledger/chapter-plan.txt`。
4. 角色卡五段：基础与硬事实／行动逻辑与剧情功能／物件与生活接口／关系接口／边界。
5. 维护 `Code/glossary.py` 的 `PERSONS`（规范名→别名列表）和 `Code/build_index.py` 的 `SETTINGS`，登记新项目人物与设定词；不从外部旧库复制。
6. 运行 `Code/build_index.py`、`Code/build_character_index.py` 与 `Code/verify_memory.py --refresh`；无正文时应保持零章，不创建示例正文。
7. 确认首章剧情前不得将details_approved等字段标true，不生成READY产物。

四、章纲设计与任务包
1. 章纲从第1章连续编号，可逐章扩展，无固定总章数；第N章标题行格式沿用占位结构。
2. 本章登场人物必须在“登场：”行列明；只提及且不出场写明“不登场（只提及）”。此类分句会被登场解析跳过；若仍需读取该人物卡，须在本章准备配置cast中显式补入规范名。
3. 作者明确确认细节后，状态行精确写：
   - 状态：细节讨论敲定已落实，进入写文阶段。
   未批准保持待讨论，禁止自动推进。
4. 备料会话批量检索，再定向回读必要原文；先看段目录可用：
   python -B -X utf8 Code/build_packs.py --sections <源文件>
5. 新项目推荐显式设置input_mode="full-read-v1"（构建器缺省为legacy）；准备配置列reading_sources，类别rules／roles／settings／continuity／samples。
   母规则恰好五件；角色须覆盖登场人物；第N章（N>1）前情须包含真实归档第N-1章；首章不伪造前情。
   两片不同魔戒取样必须实际阅读。每项source、sha256、purpose；角色另有name，前情另有chapter。
   有未到揭示时点的源件只列获准lines区间并填写boundary，不越界读未来设定。
   full-read-v1与legacy切片字段不能混用；具体字段以构建器校验为准。
6. details保存作者批准原文；details_draft保存忠实出稿版。人工逐项对照后确认并绑定两版UTF-8哈希，不自动确认。
7. outline_sha256随章纲变化重新绑定，global_rules引文需在源件唯一命中；源变化先回读，不能只换哈希。
8. 首次在无受管产物的副本中独立初始化manifest（不可与--chapter或--require-ready混用）：
   python -B -X utf8 Code/build_packs.py --init-manifest --check
   python -B -X utf8 Code/build_packs.py --init-manifest
   然后完成本章准备配置，依次预检、正式构建：
   python -B -X utf8 Code/build_packs.py --chapter N --check --require-ready
   python -B -X utf8 Code/build_packs.py --chapter N --require-ready
   后续章只走单章预检与构建。已有manifest或手改冲突不得用初始化绕过。字段详见 `Rules/prep-schema.md`。
9. 体检：python -B -X utf8 Code/health_check.py --chapter N
   有ERROR不交出稿；只报告体量，不强行缩减清单。空白模板未READY是正常阻断，不是让AI补剧情。
10. 可选入口：python -B -X utf8 Code/draft_entry.py inspect --chapter N
    已归档或已有主底稿不得重复出稿；作者点名重出时先确认旧稿归入过程稿。
11. 交接：报告本章任务卡和Z包路径、体检结论、下一会话话术；结束，不顺手出稿。

五、出稿会话
1. 先读任务卡与Z；full-read-v1按卡中完整阅读清单，用原生read实际读完真实源件。
2. 阅读门禁：python -B -X utf8 Code/reading_gate.py start --chapter N --session-id <当前会话ID>
   每组read完成后record-batch，全部完成verify；具体receipt取start返回路径，不能造一个已读会话。
   独立源可并行分组，长文件补读截断；只读核准范围，不整读禁止范围或全库。
   record-batch --receipt <回执> --session-id <ID> --entries-json '<JSON数组>' --confirm-read
   每项为{"source":"真实相对路径","start_line":1,"end_line":实际已读末行}。
   verify --receipt <回执> --session-id <ID>；以上 record-batch/verify 均接同一 `Code/reading_gate.py`。
3. 缺项回任务包会话，不在出稿会话临时检索、改卡或补设定。
4. 贴全文前允许一次机械校对，仅禁词、台词内句号、超150字段，不变剧情。
5. 对话贴最终正文，回执另列；用原生write一次写入：
   Drafts/chapter-NNN-draft-标题-实际模型-YYYYMMDD.txt（兼容 第NNN章 开头命名）
   首行“第N章 标题”；正文不混思考、批注、候选标题或回执。
6. 自查一次：python -B -X utf8 Code/run_scan.py <底稿路径> <新的Outputs报告路径> <自查标签>
   读报告前20行汇总；命令失败如实报，不假装通过。成功不等于语义质量合格。
7. 汇总底稿路径和自查结果后停止；自查后不循环改稿重跑，不归档。
8. 叙述引号外单句成段，段首全角两格，普通段间不空行，必要换场空一行；150字硬上限。
   视线与限量雅词暂只记录，不为参考带压词；词表硬禁保留。标题和题记由作者确认。

六、作者修改与归档
1. 作者提交全文或可访问文件，明确“这是第N章定稿，归档”。归档新开会话，不认AI自封定稿。
2. 查唯一主底稿；没有时说明原因，经确认使用--no-draft，不能把定稿复制成底稿冒充。
3. 可先--dry-run预检，入库正式命令只运行一次：
   python -B -X utf8 Code/archive_chapter.py --chapter N --final <提交稿> --title <标题> --user-record <作者原话及出处> --confirm-final --draft <主底稿>
   已有同章正文禁止覆盖；前章未完收据先恢复，不跨章。原文用字不改。
4. 归档工具生成收据。集中同步：时间线、人物与设定、本章事实、项目记忆与当日日志、进度、更新历史、下一章状态。
5. 已用章纲与准备缓存先备份到 `History/`，再移出现行计划；章纲仅留标题、登场、下列归档态及真实档案指针：
   - 状态：已出稿并归档
   - 档案：`History/本章实际退役档案路径`
   删除的是已备份的现行准备项，不删正文、底稿、旧受管包与manifest。
6. 先写完 `State/progress.md`【当前进度】、`Memory/project/memory.md` 和当日日志，再运行 `python -B -X utf8 Code/verify_memory.py --refresh` 刷新 `Memory/manifest.json`。
7. 按收据sync_spec填写检查项，不删减固定项；状态、定稿哈希、note、files哈希和final_evidence均须真实。
   不适用项按收据允许状态说明理由，不伪造“已更新”。证据取本章定稿，不取已删底稿内容。
8. 验收：python -B -X utf8 Code/archive_chapter.py --complete <收据.json>
   缺什么只补什么，最多补验一次，不重跑入库；未过不得宣称归档完成。
9. 完成后不追加修改本次受验文件；只读复核用--verify <收据.json>。
10. 正常节奏：入库一次＋收据集中填写一次＋complete一次；中断以真实收据与文件状态恢复。

七、维护与复盘
- 新角色、别名、设定先经作者确认，改前备份，再更新词表与索引；检查未归档任务包是否过期。
- 全局规则、人物、设定或章纲变化后，须重新核源、构建尚未出稿章；不改写历史已归档包。
- diff为可选：python -B -X utf8 Code/overfit_diff.py N；不作为出稿或归档必跑项。
- 本包不含原机器会话提取器或专属排版技能；找回底稿优先作者提供实际出稿原文，不能假定旧路径存在。
- 所有命令在新项目副本运行。脚本失败先报告诊断，同命令连续失败两次即停止。
