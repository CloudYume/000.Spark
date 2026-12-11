---
name: live2d-modeling
description: 面向二次元/ACGN 角色的 Live2D / Inochi2D 2D 可动建模全流程技能。覆盖单张立绘高精度语义拆件、遮挡区补绘（Occlusion Inpainting）与去白边抗锯齿、Live2D Cubism / Inochi Creator 兼容的分层 `.psd` 程序化构建、Inochi2D `.inx` 二进制/JSON 网格拓扑、参数绑定（转头视差/眨眼折叠/视线剪贴/口型/呼吸）与 SimplePhysics 物理配置，以及多姿态仿真渲染与对抗式视觉 QA 闭环。
license: MIT
compatibility: Python 3.12+（依赖 numpy / pillow / opencv-python / scipy / psd-tools / pytoshop；产出兼容 Live2D Cubism Editor 5.x 与 Inochi Creator / Inochi Session）
---

# Live2D / Inochi2D 角色 2D 建模工作流

以用户提供的正面二次元立绘（单张完稿或已有分层素材）为基准，交付 **Live2D Cubism & Inochi Creator 双兼容的分层 `.psd`**、**可直接驱动的 Inochi2D `.inx` 绑定人偶**、**全套独立透明部件 PNG + `parts_manifest.json`**，以及**重组对比图与多姿态仿真渲染 QA 证据**。

> **核心铁律**
> 1. **切开 ≠ 能动，遮挡补绘决定上限**：凡是运动中会露出的底层（眼/眉/鼻/嘴下的裸脸、刘海下的额头、下巴后的脖颈、双马尾后的后脑、手臂/飘带后的服装）必须完整补绘，否则一动必破洞。
> 2. **绝不在白底上验收抠图**：白底会掩盖白色光晕（White Halo）；所有部件图必须在棋盘格或深色背景上放大切片检查边缘去边质量。
> 3. **左右永远以角色自身为准**：`_L` = 角色左侧（画面右侧，`+X`）；`_R` = 角色右侧（画面左侧，`-X`）。
> 4. **脚本不报错 ≠ 绑定可用**：必须对 `.psd` 与 `.inx` 执行回读校验，并实际评估 `.inx` 网格参数渲染至少 4 组关键姿态（休止 / 闭眼微笑 / 右转+甩发 / 左转+张嘴+裙摆）看图验收。

---

## 一、执行环境（Windows + Python 3.12+）

- 工作目录：当前角色建模项目根目录（规范文档位于本技能包 `references/` 目录）
- Python 环境：使用项目配置或本机已安装依赖的 Python 3.12+（推荐通过环境变量 `LIVE2D_PYTHON` 或当前激活的 `.venv` 指定，运行脚本一律带 `-B -X utf8`）
- 必需依赖：`numpy`、`pillow`、`opencv-python`、`scipy`、`psd-tools`（推荐 `>=1.27`）、`pytoshop`
- 格式与绑定规范：见本技能包 `references/` 目录（基于 `Inochi2D/example-models` `Aka`/`Midori` 样本与 `zeikar/iki` 实测沉淀）

```powershell
$py = if ($env:LIVE2D_PYTHON) { $env:LIVE2D_PYTHON } else { 'python' }

# 验证依赖与 psd-tools 读写能力
& $py -B -X utf8 -c "import numpy, PIL, cv2, scipy, psd_tools, pytoshop; print('ENV_OK', psd_tools.__version__)"
```

---

## 二、按需路由参考文档

仅在进入对应阶段时加载相应参考文档，保持上下文精炼：

| 阶段 / 任务 | 读取文档 | 关键内容 |
| --- | --- | --- |
| 立绘拆件清单、PSD 分组与 Z 序、遮挡补绘、去白边、`psd-tools` 写入 | [psd-layer-splitting-spec.md](references/psd-layer-splitting-spec.md) | 7 大遮挡区补绘表、颜色反混合去白晕、自底向上分组树 |
| Inochi2D `.inx` 二进制封包、JSON Schema、UV/Z-Sort 公式、校验红线 | [inochi2d-inx-format.md](references/inochi2d-inx-format.md) | `TRNSRTS\0`/`TEX_SECT` 格式、5 种节点、`deform` 增量矩阵、`SimplePhysics` 参数表 |
| 三角网格布线、九轴伪 3D 视差、眨眼/口型折叠、次级物理、多姿态 QA | [live2d-rigging-and-physics.md](references/live2d-rigging-and-physics.md) | Cubism/Iki/Inochi 参数对照、深度视差梯度、4 姿态门禁与 P0 故障排查 |

---

## 三、Live2D / Inochi2D 标准制作流程（6 阶段门禁）

### 阶段 0：参考图审计与分件规划
1. **实际查看立绘**：确认画布分辨率、背景类型（纯白/透明/复杂背景）、角色朝向（正面最适）、双马尾/长发/裙摆/飘带/发饰等独立物理件。
2. **制定部件清单（`parts_manifest.json` 蓝图）**：明确每个部件的规范英文名（`_L`/`_R` 角色左右）、所属 PSD 分组、混合模式（`Normal` / `Multiply` / `LinearDodge`）、绝对 Z 序（后→前）、剪贴基座（如 `Eye_Iris -> Eye_White`）以及物理属性。

### 阶段 1：精准前景抠图与去白边（De-fringe）
1. 准确分离角色与背景，保留封闭空洞（如手臂与腰部之间、双马尾与脖颈之间、双腿之间的背景洞）。
2. 对半透明边缘执行**颜色反混合（Color Decontamination）**，彻底消除白底立绘抠图产生的 1–2 px 白边光晕。
3. **门禁**：输出深色背景与棋盘格对比预览，确认轮廓干爽无白边、无误抠白色衣物（如白衬衫/白蝴蝶结/眼白）。

### 阶段 2：语义分件切图与遮挡区补绘（Occlusion Inpainting）
1. 按自然轮廓与发缝切分部件（严禁横切连续发块），独立导出为紧凑裁切透明 PNG，并在 `parts_manifest.json` 记录精确 `bbox [x0, y0, x1, y1]`、`canvas_size`、锚点（`pivot` / `tie`）与 Z 序。
2. 逐项补绘 7 大遮挡底区：无五官裸脸 `Face_Base`、刘海下额头、下巴后向上延伸的 `Neck`、脸后与双马尾根后的 `Hair_Back`、完整圆弧 `Eye_Iris` 与实心 `Eye_White`、侧发与双马尾无描边延伸根部、以及飘带/手臂后的服装底面。
3. **门禁**：生成「部件平铺 Contact Sheet（棋盘格底）」与「按 Z 序重组图 vs 原立绘对比图（含差值/残差指标）」，人工看图验收零白边、零错层、零漏背景。

### 阶段 3：构建 Cubism & Inochi 兼容 `.psd`
1. 使用 `psd-tools 1.27.0` 创建 8-bit RGBA 标准 PSD（`ver=1`），严格按**自底向上（后→前）**顺序建立分组：`BackHair` → `Body/(Legs, Arms, Outfit)` → `Head/(Face, Mouth, Eyes, Hair)`。
2. 写入每个部件的紧凑 RGBA 图层、精确 `(left, top)` 偏移、混合模式、不透明度与剪贴标记。
3. **门禁**：用 `psd-tools` 回读保存后的 `.psd`，核验全部组名、图层名、非空 Alpha 与合成结果一致。

### 阶段 4：构建 Inochi2D `.inx` 网格、参数绑定与物理
1. **网格剖分**：刚体/小件用 2×2 四顶点，脸/眼/嘴/刘海用中密度网格（6×6~10×10），双马尾/长裙/飘带用高纵密网格（如 5×12）；顶点坐标以贴图中心为原点（`+X` 右、`+Y` 下），严格满足 `u = (vx + W/2)/W`、`v = (vy + H/2)/H`。
2. **节点树与相对 Z-Sort**：建立 `Root -> Body -> Torso -> Head -> Face/Eyes/Brows/Mouth/Bangs/Drills/Bow/Ahoge`、`Arms`、`Skirt -> Petticoat/Strap`、`Legs` 层次；后发挂在 `Head` 下并通过正值相对 `zsort` 推至身体后方；眼部虹膜/高光设 `masks` 指向 `Eye_White`。
3. **参数绑定**：配置 `Head:: Yaw-Pitch`（分层视差：鼻 > 眼嘴 > 脸 > 刘海 > 后发反向）、`Head:: Roll`（弧度）、`Eye:: Blink`（眼白压扁 + 上睫毛下折盖缝）、`Eye:: Look`（虹膜平移）、`Mouth:: Open`、`Body:: Breath` 及各部位物理参数。
4. **物理配置**：为双马尾、呆毛、头饰蝴蝶结、前刘海、裙摆、悬垂飘带挂载 `SimplePhysics`（`SpringPendulum`），使用异相摆长（`100 / 220 / 450 / 750 px`）与二次递增 `deform` 曲线（根部第 0 行偏移严格为 `0`）。
5. 打包为 `TRNSRTS\0` + UTF-8 JSON + `TEX_SECT`（`encoding=0` 无损 RGBA PNG）。

### 阶段 5：自动化结构校验与多姿态仿真渲染
1. **结构回读校验**：验证 `.inx` 魔数、精确字节消耗、全贴图 PIL 解码、UUID 唯一性与闭合引用、网格索引越界与零面积检查、`deform` 维度匹配。
2. **多姿态仿真渲染**：直接解析 `.inx` 自身数据（节点变换 + 网格 `deform` 插值 + `masks` 剪贴 + 累加 `zsort` 排序）渲染 4 姿态审阅表：
   - Panel 1：Neutral（休止正面）
   - Panel 2：Blink + Smile（闭眼微笑）
   - Panel 3：Head Turn Right + Look Right + Hair/Drill Sway
   - Panel 4：Head Turn Left + Mouth Open + Skirt/Strap Sway

### 阶段 6：对抗式视觉 QA 与闭环修缮
1. 对照原立绘放大审查 Contact Sheet、关键部件 PNG（脸底/双马尾/刘海/虹膜/裙摆）、重组对比图及 4 姿态仿真图。
2. 凡发现 **P0 缺陷**（白边光晕、闭眼露白缝、转头露黑洞/裂痕、发根脱节、嘴部重影、PSD/INX 校验失败），必须退回对应切图或绑定阶段彻底修复并重验，直至全部 P0 清零方可签收交付。
