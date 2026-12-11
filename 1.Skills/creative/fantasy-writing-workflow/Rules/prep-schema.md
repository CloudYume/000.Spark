# 西幻工作流：准备清单 Schema 与工具边界

一、运行环境
Python 3.12 或更新版本；仅标准库，无需 pip 包。推荐 python -X utf8 -B。
所有主脚本从自身位置推导项目根目录，无机器绝对路径依赖。
不要在 Skill 母版上直接创作；请先运行 `python -B -X utf8 Code/init_book.py <目标目录>` 初始化独立新书工作区，并在新书工作区根目录运行命令。

二、首次启用
1. 先完善新项目的章纲、角色卡、设定。章纲文件固定为 Ledger/chapter-plan.txt。
2. 章纲从第1章连续编号，不限总章数，每章唯一标题、登场行与状态行。
   第1章 暂定标题：待定
   - 登场：角色规范名（须与角色卡文件基本名一致）
   - 状态：预设已落实；细节待备章，未出稿。
   主人讨论批准后，状态必须精确变为：
   - 状态：细节讨论敲定已落实，进入写文阶段。
3. 人物别名检索：编辑 Code/glossary.py 的 PERSONS，键为规范名，值为别名列表。
   设定关键词索引：编辑 Code/build_index.py 的 SETTINGS 列表。
   不填写这些词表仍可做任意关键词检索，但静态人物/设定索引不会自动猜词。
4. 在无受管产物的新项目中执行一次：
   python -X utf8 -B Code/build_packs.py --init-manifest
   本包不预置manifest，不复制旧项目manifest。已有manifest不得重置。
5. State/packs-preparation.json 的 chapters 初始为空；global_rules只引用章纲中的通用禁则。
   未填实际角色、批准细节与来源时，不会通过出稿门禁，这是正常保护。

三、顶层结构
{
  "version": 2,
  "scope": "clean-workflow-v1",
  "global_rules": [{"source": "Ledger/chapter-plan.txt", "quote": "源文件中唯一出现的精确禁则原文"}],
  "chapters": {"1": {"本章字段": "见下文"}}
}
版本、scope必须匹配；章键为正整数字符串，不得带前导零。global_rules最多8条且非空。
引用source必须为项目内正斜杠相对路径，无盘符、无..。
quote须非空、至多2400字，且在当前源件唯一出现，不使用相似转述。

四、推荐 full-read-v1 的逐章字段
input_mode: "full-read-v1"
details_approved: 布尔值；主人确实批准后才能true。
details: 非空批准原文全文。
details_draft: 非空出稿版细节，不自动回退details。
details_draft_confirmed: 布尔值；人工对照两版后才能true。
details_draft_source_sha256: details字符串按UTF-8编码后的SHA256（非JSON文件哈希）。
details_draft_sha256: details_draft字符串按UTF-8编码后的SHA256。
outline_sha256: 当前章纲文件实际字节SHA256。
cast: 可选，补充人物规范名字符串数组；必须存在对应角色卡。
settings_required: 通常true；确实不需设定时经人工确认显式false。
reading_confirmed: 清单与用途确实核定后true；不代表出稿会话已经读过。
reading_sources: 非空数组，每个来源路径唯一，每项结构如下：
  category: rules / roles / settings / continuity / samples
  source: 实际源文件相对路径
  sha256: 源文件实际字节SHA256，64位小写十六进制
  purpose: 非空用途，最多120字
  roles另填name: 与角色卡基本名一致的规范名
  continuity另填chapter: 本章以前的真实归档章号整数
  roles/settings可选lines: [起行,止行] 或 [[起行,止行],...]，闭区间、从1开始
  填lines时必须填boundary: 非空不读其余部分的理由，最多120字
规则必须完整包含固定5件（`Rules/`）：`Rules/core-craft-v4.txt`、`Rules/anti-overfit-protocol-v4.txt`、`Rules/lexicon-v4.txt`、`Rules/overfit-handbook-v2.txt`、`Rules/style-card.md`。
角色须完整覆盖本章章纲登场行及cast；不可多塞无关人物。
设定source仅可为 `World/` 下的 `.md`/`.txt`。
前情仅可引用 `Chapters/` 真实归档章节，并覆盖n-1；第1章无前情。
样本必须恰好2片不同的 References/samples/ 下非00开头.txt。
完整模式不得混入role_fields、samples、sample_hashes、samples_confirmed、settings、continuity、continuity_confirmed、cast_confirmed。
角色卡含幕后/秘密/隐藏/未来计划等未登记敏感段时须人工限定范围，不能整卡注入。

五、legacy兼容模式
保留成熟切片机制；缺省input_mode为legacy，不建议新项目混用。
逐章仍需批准原文/出稿版、两种细节哈希与outline_sha256。
cast_confirmed=true；role_fields={规范名:[{source,quote,section,kind}]}。
kind须人工分类fact/appearance/mixed；后两者默认过滤，选用时加include_appearance=true与非空purpose。
每人过滤后须1–6条。section仅允许：当前起点、阶段设计、基础与硬事实、行动逻辑与剧情功能、物件与生活接口、关系接口、边界。
samples=[两片文件名]、sample_hashes={文件名:实际SHA256}、samples_confirmed=true。
settings=[{name,source,quote}]最多8条；有设定时settings_required=true，无需时显式false。
continuity=[{chapter,source,quote}]最多8条，总引文不超6500字；n>1需覆盖n-1与continuity_confirmed=true。
所有true均为实际人工确认结果，脚本不会代读或代批。

六、构建顺序
可从备料会话调用 Code/prep_pipeline.py 中的 verify_and_inject(N, cfg)。
默认check_only=True只读预检；必须显式check_only=False才备份缓存、写新配置、构建与体检。
该模板不会初始化manifest。也可在已核定清单后手动依次执行：
  python -X utf8 -B Code/build_packs.py --chapter N --check --require-ready
  python -X utf8 -B Code/build_packs.py --chapter N --require-ready
  python -X utf8 -B Code/health_check.py --chapter N
初始空白章未就绪应被阻断，不要为了测试篡改批准或哈希。
full-read出稿另走阅读门禁，start创建空回执，实际原生read后record-batch，最后verify。
不能脚本自动读取清单然后直接标记人已阅读。

七、归档与可选复盘
Code/archive_chapter.py 的 --dry-run 只预检；真正入库保留提交原文字节、正文分段与唯一底稿。
机械入库后仍须人工语义同步收据，不等于归档全部完成。
退役章纲须保留标题、登场、已归档状态与真实更新历史档案指针，并先备份再移出该章准备缓存。
收据sync每项须status=已更新或核对无变化、basis_final_sha256、非空note、files映射、final_evidence真实定稿原句；不得删改sync_spec关卡。
同步结束刷新记忆清单，集中填收据，--complete验收；已完成收据用--verify只读核验。
Code/overfit_diff.py 及 Code/overfit_summary.py为可选独立复盘，不是出稿/归档关卡，不携带旧作品统计。

八、测试
python -X utf8 -B -m unittest discover -s Tests -v
测试仅用全新合成角色和正文，在系统临时目录副本中操作；不复制原项目测试固件。
当前覆盖14项，包括full-read和legacy就绪、范围与哈希/手改门禁、默认备料只读、阅读回执、记忆校验、自查不覆盖与归档入库→complete→verify。
自动通过仅表明对应机械机制正常，不证明文学质量、人工阅读理解或设定无矛盾。
