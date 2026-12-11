# ACGN 角色服装贴合、骨骼绑定与表情形态键

当角色需要**摆姿、动画、游戏引擎导入或 VTuber/VRM 驱动**时，按本流程执行；纯静态摆拍可按需精简。

---

## 一、服装生成、分层与防穿模（`scripts/garment.py`）

1. **制作顺序（由内向外）**：素体 → 贴身内搭 → 衬衫/连衣裙 → 外套/披风 → 硬质饰品/护甲。
2. **合理偏移与厚度**（应用缩放后，单位米）：
   - 贴身织物：偏移 `5–10 mm`，厚度 `2–3 mm`
   - 外套/百褶裙：偏移 `10–20 mm`，厚度 `2–4 mm`
   - 皮革/硬质护甲：偏移 `15–25 mm`，厚度 `5–8 mm`
3. **隐藏被覆盖素体**：用 `Mask` 修改器隐藏被服装完全遮挡的素体面（保留领口、袖口、裙边一圈安全皮肤防运动穿帮）；导出游戏前在副本上删除隐藏面。
4. **权重传递规则**：**所有服装层统一从素体（`Body`）传递权重**，不要让外套从衬衫二次传递（否则动作时层间权重漂移导致互相穿模）。百褶裙/披风/飘带需额外做平滑过渡并配独立飘动骨链。

```powershell
# 从素体 Torso 顶点组生成衣服，自动传权重并隐藏遮挡素体
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\garment.py" -- `
  --body M_Body --group Torso --name M_Cloth_Shirt --offset 0.008 --thickness 0.003 --hide-body --save '.\char_cloth.blend'

# 摆姿后检查衣服穿模（基于当前求值姿势逐顶点法向射线检测）
& $blender -b '.\char_posed.blend' --factory-startup --python-exit-code 1 -P "$scripts\garment.py" -- `
  --check M_Cloth_Shirt --body M_Body
```

---

## 二、身体骨骼绑定与次级飘动骨

### 绑定前检查
- 角色面向 **`-Y`**，脚底 **`Z = 0`**，中心 **`X = 0`**，左右对称，缩放与旋转均已应用（`Scale = 1`, `Rot = 0`）。
- 推荐 **A-pose**（手臂自然下垂 30°–45°，肩部形变最自然）；Unity Humanoid / VRM 标准规范偏好 **T-pose**。
- 先跑 `qa_check.py`，确保无翻转法线、重面与非流形，否则热力蒙皮（Bone Heat）会失败。

### 标准自动化流程（`scripts/` 串联）
1. **生成并适配元骨架**：
   `rigify_build.py -- --add basic_human --fit M_Body`（游戏/二次元推荐 `basic_human` 身体 + 形态键做表情，避免 Rigify 100+ 面部骨过重）。
2. **校对关节枢轴**：肘部微向后弯、膝盖微向前弯（确保 IK 极向正确）；对称骨骼使用 `.L`/`.R` 后缀并统一骨骼滚转（Roll）。
3. **生成控制骨**：`rigify_build.py -- --metarig META_M_Body --generate` → 生成 `RIG_M_Body`。
4. **二次元专属次级骨链（挂在对应 `DEF` 骨下）**：
   - 头发：前刘海（1–2 节）、鬓发（2–3 节）、长后发/双马尾（4–6 节）、呆毛（2 节）。
   - 服装：裙摆前/后/左/右 4–8 条骨链、领带/蝴蝶结/袖摆/披风骨链。
   - 兽耳/尾巴：耳根到耳尖 2–3 节、尾巴 4–8 节。
5. **稳健蒙皮**：`bind_mesh.py -- --armature RIG_M_Body --meshes M_Body M_Head`（热力权重失败时自动降级体素代理传递，自动限制单顶点 ≤ 4 骨骼并归一化）。
6. **极限姿势压测**：`stress_poses.py -- --armature RIG_M_Body`，在抬臂、屈肘 140°、屈膝 150°、转颈等关键帧渲染检查是否塌陷、糖纸扭曲或穿模。
7. **提取游戏/VRM 导出骨架 & 校验**：
   - `rigify_build.py -- --rig RIG_M_Body --game-skeleton`（仅保留 `root` + `DEF` 变形骨，清除控制/机制骨）。
   - `rig_check.py -- --armature GAME_RIG_M_Body --profile unity|unreal [--fix]`。

### 权重与修改器顺序铁律
- **头部与硬饰品**：下颌以上头骨 100% 绑定头部骨，发夹/胸针/眼镜/武器等硬质件 100% 绑定单一骨骼，避免拉伸变形。
- **修改器顺序**：`Shape Keys`（最先）→ `Armature` → `Corrective Smooth`（可选，防关节压扁）→ `Subdivision` → `Solidify (Outline)`。
- **Blender 5.x 变化**：`bone.layers` 已替换为 `arm.collections`；`bone.select` 已移除，改用 `pose_bone.select` / `edit_bone.select`。

---

## 三、二次元面部表情与口型（混合方案）

ACGN 角色最推荐 **「骨骼（眼球 + 下颌） + 形态键（Blendshapes）」** 混合架构：

### 1. 常用表情集合
- **标准动捕/VTuber（ARKit 52）**：`shapekeys.py -- --mesh M_Head --create arkit`
- **口型同步（日语五十音 / VRM / Oculus）**：
  - 二次元必备 5 元音口型：`A (あ)`、`I (い)`、`U (う)`、`E (え)`、`O (お)`。
  - 或用 `shapekeys.py -- --mesh M_Head --create visemes` 生成 15 音素。
- **二次元特色表情键（按需追加）**：
  - 眼部：`Blink`（闭眼）、`Blink_L/R`、`Joy / Happy`（笑眼弧 `^^`）、`Wink`、`Surprised`（缩瞳/瞪眼）、`Sad`、`Angry`。
  - 眉部：`Brow_Up`、`Brow_Sad`、`Brow_Angry`。
  - 特殊符号/装饰：害羞脸红显现、泪滴/星星眼切换（通过 UV/缩放/骨骼隐藏切换）。

### 2. 形态键制作铁律
- **创建形态键前锁定拓扑**：增删顶点会破坏所有已有形态键；应用变形类修改器会失败（需先应用或使用 `modifier_apply_as_shapekey`）。
- **单键单一动作**：不在表情键里混入转头/动脖子；闭眼键务必检查上眼睑沿眼球曲面向下滑动，不穿出眼球（用 `qa_check.py` 查眼睑/眼球 z-fighting）。
- **Python 创建陷阱**：`ob.shape_key_add(from_mix=False)` 创建的新键在 5.x 中默认 `value` 可能不为 0，代码创建后务必显式设 `kb.value = 0.0`。
- **对称拆分与镜像**：雕刻对称表情后可用 `shapekeys.py -- --mesh M_Head --split eyeBlink` 沿 `X=0` 柔边拆为 `Left`/`Right`，或 `--mirror browDownLeft` 自动镜像。
- **组合检查**：必须同时打开 `jawOpen + mouthSmile`、`eyeBlink + eyeSquint` 等组合测试穿模，必要时添加由 `a*b` 驱动的矫正形态键。

```powershell
# 创建 ARKit 52 形态键并核查雕塑覆盖率
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\shapekeys.py" -- --mesh M_Head --create arkit --save '.\char_sk.blend'
& $blender -b '.\char_sk.blend' --factory-startup --python-exit-code 1 -P "$scripts\shapekeys.py" -- --mesh M_Head --report
```
