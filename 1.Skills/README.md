# 000.Spark / 1.Skills — 跨项目显式调用技能总库（45 项）

本目录集中管理 `D:\Repository` 全部 **45 项可复用 AI Skills**，按业务域划分为 `research/`、`creative/`、`general/` 三槽。

> [!IMPORTANT]
> **按需自动调用铁律（`on-task-auto-load`）**：严禁将本库批量同步到全局 `~/.codex/skills/` 等用户目录，也严禁在无关任务中预先全量读取所有 `SKILL.md` 浪费上下文。仅在用户显式点名、或当前任务高度匹配某项 Skill 时，由 Agent 自动按需读取最匹配的 1–2 项 `SKILL.md` 及 `000.Spark` 配套参考/模板资产投入执行（无需额外确认）。

---

## 三槽总览

| 分槽 | 路径 | 数量 | 结构特征与校验方式 | 典型使用方 |
| --- | --- | ---: | --- | --- |
| **科研与论文套件** | [`research/`](research/README.md) | 37 | 自包含强校验套件（`manifest.json` + `scripts/validate.py` + `docs/` + `evidence/` 101 实证） | `201.SACDNet`、`202.CreditAssign`、`203.VideoGeneration`、`204.Try` |
| **创作专项技能** | [`creative/`](#creative) | 6 | 项目域专用 `SKILL.md` + 配套脚本/规则 | `103.PV`、`104.文稿`、`105.Novel`、`106.Modeling`、`107.Synthesizer` |
| **跨界通用技能** | [`general/`](#general) | 2 | 跨科研与创作通用视觉/图形工程 SOP | 全域按需调用 |

---

## <a id="research"></a>1. 科研与论文全流程套件（`research/` · 37 项）

完整目录、7 大分类路由与设计文档见 [`research/README.md`](research/README.md) 与 [`research/manifest.json`](research/manifest.json)。

- **6 大逻辑板块（物理目录保持扁平，零断链）**：`idea` (3) · `experiment` (8) · `writing` (16，含文献调研 3 / 方法机制 5 / 正文写作 8) · `figures` (3) · `submission` (5) · `rebuttal` (2)。
- **配套资产联动**：`writing` 联动 `3.References/1021-paper-writing-guide.pptx`；`figures` 联动 `3.References/academic-figure-spec.md` 与 `general/bitmap-to-svg`；`submission` 联动 `4.Kits/templates/`（Elsevier CAS / elsarticle / CVPR）。
- **离线自检命令**：
  ```powershell
  python -B -X utf8 "D:\Repository\000.Spark\1.Skills\research\scripts\validate.py"
  ```

---

## <a id="creative"></a>2. 创作专项技能（`creative/` · 6 项）

| Skill ID | 入口 | 主要使用项目 | 说明 |
| --- | --- | --- | --- |
| `acgn-character-modeling` | [`creative/acgn-character-modeling/SKILL.md`](creative/acgn-character-modeling/SKILL.md) | `106.Modeling` | Blender 5.3 ACGN 角色建模规范与 14 个无头 QA/Rig 脚本 |
| `live2d-modeling` | [`creative/live2d-modeling/SKILL.md`](creative/live2d-modeling/SKILL.md) | `106.Modeling` | Live2D / Inochi2D 分层绘制、绑定与离线 WebGL2 交付规范 |
| `cn-fiction-writing` | [`creative/cn-fiction-writing/SKILL.md`](creative/cn-fiction-writing/SKILL.md) | `105.Novel`、`104.文稿` | 通用中文防 AI 味、文风、对话、单源设定与交稿前自查手册（7 文件） |
| `fantasy-writing-workflow` | [`creative/fantasy-writing-workflow/SKILL.md`](creative/fantasy-writing-workflow/SKILL.md) | `105.Novel` | 西幻长篇写作全流程工程 Skill（8 份规则、22 份魔戒参考、18 个集中脚本含 `Code/init_book.py` 与 17 项回归测试） |
| `music-arrangement-sv2` | [`creative/music-arrangement-sv2/SKILL.md`](creative/music-arrangement-sv2/SKILL.md) | `107.Synthesizer` | 编曲配器、歌词韵律对齐、Synthesizer V Studio 2 Pro 声乐调教与 `.svp`（v203）工程自动化规范 |
| `motion-harness` | [`creative/motion-harness/SKILL.md`](creative/motion-harness/SKILL.md) | `103.PV` | MotionHarness（帧驭）代码驱动动画/视频编排、Studio 审片打标与导出 Skill（含 `style-guide.md`、`standard/`、`pro/`） |

---

## <a id="general"></a>3. 跨界通用技能（`general/` · 2 项）

| Skill ID | 入口 | 适用范围 | 说明 |
| --- | --- | --- | --- |
| `bitmap-to-svg` | [`general/bitmap-to-svg/SKILL.md`](general/bitmap-to-svg/SKILL.md) | 科研论文矢量重建 / 创作按需 | 位图转单文件 HTML+SVG 重建工程 SOP 与逐像素数值验收契约 |
| `photoreal-render` | [`general/photoreal-render/SKILL.md`](general/photoreal-render/SKILL.md) | 跨项目按需 | 照片级离线路径追踪渲染（UE5 / Cycles / GPU）图形工程师提示词 |
