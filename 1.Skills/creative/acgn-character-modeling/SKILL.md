---
name: acgn-character-modeling
description: 面向 ACGN（二次元/动漫/游戏/VTuber/手办）角色的 Blender 5.3 3D 建模全流程技能。整合参考图与多视图配准、二次元比例与拓扑、脸部五官与发束精修、三渲二（NPR 卡通着色/自定义法线修脸影/背面法描边/天使环高光）、服装分层、骨骼绑定与 ARKit/二次元表情形态键、以及无头 bpy 自动化构建与视觉/几何 QA 闭环。
license: MIT
compatibility: Blender 5.2+（已适配本机 Blender 5.3.0，支持无头 CLI bpy 与交互式工程交付）
---

# ACGN 角色 3D 建模工作流（Blender 5.3）

以用户提供的角色设定图和目标用途（静态展示/插画还原、手办打印、游戏实时角色、VTuber/VRM 动画）为准，交付**可继续编辑的 `.blend` 工程**、**可复现建模脚本**以及**多视角渲染与几何质检证据**。

> **核心铁律**
> 1. **脚本运行成功 ≠ 造型还原成功**：每轮关键改动后必须渲染灰模与彩色多视角并实际看图验收。
> 2. **先形体后材质，先大轮廓后细节**：脸部未达标时不用头发、描边或原图贴图掩盖几何问题；至少保留一组隐藏头发的灰模观察。
> 3. **用途决定拓扑与管线**：静态展示、实时游戏/VRM、3D 打印的拓扑、法线、透明发片和水密要求不同，动工前先明确用途。

---

## 一、本机执行环境（Windows + Blender 5.3.0）

- 工作目录：当前角色建模项目根目录（技能脚本位于本技能包 `scripts/` 目录，推荐通过项目内 `manifest.json` 中的 `hub-root` 动态解析定位）
- Blender 可执行文件：`D:\SteamLibrary\steamapps\common\Blender\blender.exe`（或通过环境变量 `BLENDER_EXE` 指定）
- 统一使用 `--background --factory-startup --python-exit-code 1` 运行建模与检查脚本，避免异常时返回码为 0 导致后续继续渲染旧文件。

```powershell
$blender = 'D:\SteamLibrary\steamapps\common\Blender\blender.exe'
$scripts = '<Spark Hub>\Skills\acgn-character-modeling\scripts'  # 相对于项目 manifest.json 中的 hub-root 解析（路径含空格务必加引号）

# 1. 环境与 GPU 检测
& $blender -b --factory-startup --python-exit-code 1 -P "$scripts\env-report.py"

# 2. 几何与资源质检（建模/修形后必跑）
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\qa-check.py" -- --objects Head Body Hair --profile game

# 3. 多视角审阅图（random 查分件浮空，wire 查布线，solid 查体积）
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\review-shots.py" -- --objects Head Body Hair --mode solid --out '.\preview_solid.png'
```

> 也可直接使用 `python -B -X utf8 "$scripts\run-in-blender.py" --blend char.blend "$scripts\qa-check.py" -- --objects Head` 仅输出干净的 JSON 结果。

---

## 二、按需路由参考文档

仅在进入对应阶段时加载相应文档，保持上下文精炼：

| 阶段 / 任务 | 读取文档 | 配套脚本（`scripts/`） |
| --- | --- | --- |
| 角色比例（萌系/少年/御姐/Q版）、身体分件与脸部/关节布线 | [acgn-proportions-and-anatomy.md](references/acgn-proportions-and-anatomy.md) | `qa-check.py`, `review-shots.py` |
| 脸部精修（眼/眉/鼻/唇/下颌/耳）、发束分层与防穿模、腮红/肤色/插画质感诊断 | [acgn-face-hair-and-finish.md](references/acgn-face-hair-and-finish.md) | `review-shots.py`, `turntable.py` |
| 三渲二卡通着色、自定义法线修脸阴影、SDF 脸影、背面法描边/Line Art、引擎导出 | [acgn-npr-cel-and-outlines.md](references/acgn-npr-cel-and-outlines.md) | `toon-setup.py`, `export-asset.py` |
| 服装提取/偏移/权重传递、Rigify 骨骼绑定、极限姿势变形测试、ARKit/二次元表情形态键 | [acgn-rigging-and-expressions.md](references/acgn-rigging-and-expressions.md) | `garment.py`, `rigify-build.py`, `bind-mesh.py`, `stress-poses.py`, `rig-check.py`, `shapekeys.py` |
| Blender 5.3 `bpy` API 变更、无头渲染防错、自动取景、像素射线遮挡定位 | [blender-53-bpy-reliability.md](references/blender-53-bpy-reliability.md) | `env-report.py`, `run-in-blender.py` |

---

## 三、ACGN 角色标准制作流程（6 阶段门禁）

### 阶段 0：需求与参考审计
1. **实际查看原图**：记录角色风格（日系赛璐璐 / 伪厚涂 / 三渲二手游 / Q版 Chibi）、可见部件、主参考图与隐藏推断区域。
2. **明确范围与用途**：只做头像/半身还是全身？静态摆拍、游戏/VRM 可动还是打印？未确认前不擅自删减原图可见部件。
3. **多视图参考准备**：
   - 若仅有单张设定图且环境具备图像生成能力，优先补齐多视角参考（至少正面 0°、侧面 90°、背面 180°、左右 45° 斜侧面；高精度角色可扩展至水平 8 向 + 正顶视九视图），统一白底、同尺度、角色朝向一致（角色自身左侧鼻尖朝画面右）。
   - 多视图存在透视/绘制冲突时，**以原图为主基准**，侧后隐藏结构标明为设计补全。

### 阶段 1：坐标基准与比例粗模（Blockout）
- **统一坐标系**：1 单位 = 1 米，角色**面向 `-Y`**，脚底落地 **`Z = 0`**，左右关于 **`X = 0`** 对称；所有物体在进入细分/绑定/描边前必须 `transform_apply(rotation=True, scale=True)`。
- **先锁定头身比与大剪影**：在低面数下先确认头颅体积、下颌收口、肩宽、腰臀比、四肢长度与头身比，再细化局部。
- **门禁**：输出正面、侧面、45° 斜侧面的**无纹理灰模图**，先确认轮廓与侧面深度（下巴不回卷、鼻子侧面不成尖刺或平板）。

### 阶段 2：脸部与发型精细塑形
- **脸部优先，藏发验收**：先在隐藏头发状态下完成眼眶/眼面/眼睑/睫毛、眉毛、鼻梁鼻尖、唇缝口周、下颌与耳部，保证正/侧/斜侧三角度均无塌陷与折痕。
- **ACGN 发型按「大发块 → 主发束 → 伴随细束/呆毛」分层**：
  - 先用曲线或带厚度条带建立发际线、刘海分组、鬓角、后脑体积与发梢层次，避免等宽帘状排布或齐平帽沿断根。
  - 区分角色用途：三渲二/游戏/手办优先**实体发束网格**（带可控法线与描边）；写实/半写实毛发才考虑毛发曲线或插片。
- **门禁**：提供「隐藏头发的脸部灰模」与「中性材质的整体头发多视图」，确认无发根穿壳、颞部异常露皮或侧面扁平。

### 阶段 3：身体、服装与配饰
- **按层分件建模**：`Body`（素体）、`Head`、`Hair_*`、`Cloth_*`（内搭 → 外套 → 领结/飘带/护甲）、`Acc_*`（发饰/眼镜/武器）保持独立对象，便于材质、权重传递与描边粗细控制。
- **服装贴合与遮挡**：贴身衣从素体提取并法向偏移 `5–15 mm` 加实体厚度 `2–4 mm`；长裙/披风保留独立布料与飘动骨空间；被完全遮挡的素体面用 Mask 修改器隐藏（保留袖口/领口一圈防穿帮）。

### 阶段 4：UV、贴图与 ACGN 三渲二着色（Lookdev）
- **色彩管理**：赛璐璐/二次元平涂风格优先使用 **`Standard`** 视图变换（`AgX`/`Filmic` 会压灰肤色和发色）；半写实厚涂可按需选 `AgX` 并锁定同一变换贯穿验收。
- **二次元脸部阴影防脏**：给脸部添加球体/椭球代理的 `Data Transfer` 自定义法线（或准备游戏用 SDF 脸影贴图），消除鼻侧、法令纹与眼眶下的杂乱写实阴影。
- **着色与描边分离**：先在关闭描边下验证形体与明暗色阶（2–3 阶为主，阴影偏冷偏饱和而非纯灰黑），再叠加背面法描边（Inverted Hull，线宽 2–5 mm，配合顶点组减细嘴内/指缝/眼周）或 Line Art。
- **门禁**：同相机对比「彩色渲染」「去纹理中性材质」「无头发脸部灰模」，区分问题来自几何、UV 还是着色器。

### 阶段 5：骨骼绑定、权重与表情（按用途执行）
- 角色摆姿用 A-pose（手臂下垂 30°–45°）或 T-pose（Unity Humanoid 推荐），先过 `qa-check.py` 再绑定。
- 骨骼分层（`DEF` / `MCH` / 控制骨），单顶点 ≤ 4 骨骼权重并归一化；服装从素体传递权重，裙摆/长发/呆毛/飘带添加次级物理或控制链。
- 表情采用「眼球/下颌骨 + 形态键（ARKit 52 / 二次元喜怒哀乐闭眼与口型 `あいうえお`）」混合方案；必须用 `stress-poses.py` 测试抬臂、屈肘、屈膝、转颈与闭眼不穿模。

### 阶段 6：质检与交付
交付前必须完成三类核验并如实汇报（未执行的项不得宣称通过）：
1. **工程质检**：运行 `qa-check.py`，清零 `errors`（非流形、翻转法线、z-fighting 重面、未应用缩放、缺失材质槽、错误贴图色彩空间），列出对象面数、尺寸与已接受的警告。
2. **视觉验收**：输出最终版本 `.blend` 的正面、侧面、45° 斜侧、背面（及脸部近景）渲染图，必要时跑 `turntable.py` 转台。
3. **重开与打包验证**：外部贴图执行 `pack_all()`，保存新版本 `.blend` 后重新打开验证无报错、无紫红丢图、修改器与相机状态正确；若导出 `.glb`/`.fbx`/`.vrm`，必须导出并回读检查。
