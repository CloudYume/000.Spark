# ACGN 三渲二（NPR）：卡通着色、自定义法线、描边与导出

本参考整合 Blender 5.3 在 EEVEE 与 Cycles 下的二次元卡通渲染方案，以及向 Unity / Unreal / Godot / VRM 导出的一致性规范。

---

## 一、三渲二核心前提（开渲前必设）

1. **色彩管理使用 `Standard`**：`AgX` 和 `Filmic` 会压缩高饱和色并让二次元肤色/发色发灰。在脚本中显式设置：
   ```python
   scene.view_settings.view_transform = "Standard"
   scene.view_settings.look = "None"
   ```
2. **照明克制**：使用**一盏主太阳光（Key Sun）**主导清晰明暗交界线，太阳相对相机水平偏移约 `30°–50°`（偏移 0° 会让阴影退缩到轮廓线上导致立体感消失）；世界环境保持低亮度均一冷/暖补光，关闭不必要的强泛光与过重 AO。
3. **阴影色相纪律**：二次元阴影**禁止纯灰/纯黑**（会显得发脏）。将基础色乘以偏冷或偏暖的**高饱和低明度偏移色**（如肤色偏暖桃粉/橘红，白衣偏淡蓝紫 `0.62, 0.58, 0.78`）。

---

## 二、二次元脸部阴影优化（最关键技巧）

真实网格法线在鼻梁、眼眶和嘴唇周围会产生破碎的写实阴影。业界标准解法有两种：

### 方案 A：自定义法线传递（通用、支持 Blender 渲染与引擎导出）
1. 建立一个包裹脸部的光滑**椭球/简化头壳代理网格**（`FaceNormalProxy`），隐藏其渲染与视口可见性。
2. 给角色头部创建顶点组 `Face_SmoothNormal`（覆盖额头、脸颊、鼻梁、下巴，边缘平滑过渡）。
3. 在头部添加 `Data Transfer` 修改器（置于 `Armature` 之前或按需调整）：
   - `object = FaceNormalProxy`
   - `use_loop_data = True`
   - `data_types_loops = {'CUSTOM_NORMAL'}`
   - `loop_mapping = 'POLYINTERP_NEAREST'`
   - `vertex_group = 'Face_SmoothNormal'`
4. Blender 4.1+/5.3 不再需要开启 `use_auto_smooth`，自定义法线直接生效，且 FBX / glTF 均可直接导出自定义法线。

### 方案 B：SDF 脸影阈值贴图（手游/二次元游戏引擎标准）
- 在图像中绘制代表不同光照角度下脸部阴影分界线的灰度 SDF 图（左/右对称翻转采样），根据光照与头部前向夹角做阈值比较，彻底避免任何 3D 法线瑕疵；适用于 Unity/UE/Godot/三渲二 Shader。

---

## 三、卡通着色管线选择（EEVEE vs Cycles vs 跨引擎）

| 路线 | 适用引擎 | 原理 | 优缺点与场景 |
| --- | --- | --- | --- |
| **1. `N·L` 驱动卡通节点（`toon-setup.py --lighting key`）** | **EEVEE + Cycles + 引擎一致** | 用太阳方向驱动点积 `N·L` → 2–3 阶软边/硬边色阶 + 阴影偏色 + 边缘光 Rim + 头发/金属硬高光 | **推荐默认**；Cycles 与 EEVEE 表现一致，且逻辑与 Unity/UE 卡通着色器一致 |
| **2. `Shader to RGB`（`toon-setup.py --lighting scene`）** | **仅 EEVEE** | `Diffuse BSDF -> Shader to RGB -> ColorRamp` | 可接收多盏灯与真实投射阴影（如刘海投射到额头的阴影）；**严禁用于 Cycles**（Cycles 中会返回常量） |
| **3. 头发天使环高光** | EEVEE / Cycles | 强各向异性/硬 Blinn 高光（`--spec 0.25–0.4`）+ 沿发束 UV 的锯齿波状手绘高光带 | 皮肤保持 `--spec 0`，仅在头发、眼睛、金属/皮质配饰使用硬高光 |

### 一键配置命令（`scripts/toon-setup.py`）
```powershell
$blender = 'D:\SteamLibrary\steamapps\common\Blender\blender.exe'
$scripts = '<Spark Hub>\Skills\acgn-character-modeling\scripts'  # 相对于项目 manifest.json 中的 hub-root 解析（路径含空格务必加引号）

# 经典 2 阶动漫着色 + 边缘光 + 3mm 背面法描边 + 引擎平滑描边法线
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\toon-setup.py" -- `
  --objects Head Body Hair Outfit --bands 2 --rim 0.35 --outline 0.003 --smooth-normals --save '.\char_npr.blend'

# EEVEE 全场景灯光与投影驱动（含刘海投影到脸部）
& $blender -b '.\char.blend' --factory-startup --python-exit-code 1 -P "$scripts\toon-setup.py" -- `
  --objects Head Body Hair Outfit --lighting scene --bands 2 --outline 0.003 --save '.\char_eevee.blend'

# 精确还原原材质
& $blender -b '.\char_npr.blend' --factory-startup --python-exit-code 1 -P "$scripts\toon-setup.py" -- `
  --objects Head Body Hair Outfit --remove --save '.\char_restored.blend'
```

---

## 四、二次元描边方案（常组合使用）

| 描边方法 | 适用范围 | 关键参数与注意事项 |
| --- | --- | --- |
| **背面法描边（Inverted Hull）** | Cycles / EEVEE / 所有游戏引擎 | `Solidify` 向外挤出 + `use_flip_normals=True` + 独立描边材质（背面剔除 / `Backfacing -> Transparent`）。1.6m 角色建议宽度 **2–4 mm**；用顶点组控制线宽（发梢/指尖减细，**口腔内部/眼白/鼻孔权重设 0**）；描边颜色用深棕/深紫/按部位染色，少用纯黑 |
| **平滑描边法线（`--smooth-normals`）** | 防止硬边/UV 接缝裂开 | 将按位置焊接后的平均法线编码存入顶点色属性 `NPR_OutlineNormal`（切线空间 `0.5 + 0.5n`），解决硬边转角描边断裂 |
| **Grease Pencil Line Art** | Blender 渲染（静态/动画） | 补足背面法画不出的**内部折线、交界线（衣褶/刘海交界/锁骨）**；需场景存在相机 |
| **Cycles Shader Raycast 描边（Blender 5.2+）** | 仅 Cycles 材质级轮廓 | 在相机平面 `+X/-X/+Y/-Y` 偏移 4 次 `ShaderNodeRaycast` 判定边缘，不修改网格，但每着色点增加 4 次射线开销 |

> **描边验收铁律**：描边不能用来掩盖穿模、断边或糟糕剪影。任何时候必须能在关闭描边与 Line Art 的状态下通过灰模与线框检查。

---

## 五、向游戏引擎 / VRM / Web 导出注意事项

1. **着色器不跨平台**：Blender 的节点树卡通着色不会直接导出到 Unity/UE/Godot。导出时保留干净的 **Base Color 贴图**、**自定义法线**、**平滑描边法线顶点色**（或已应用的背面法描边第二材质槽），在目标引擎中用对应 Toon Shader（如 Unity lilToon / UTS / MToon、UE PostProcess/Toon、three-vrm MToon）重建色阶。
2. **glTF/GLB 无光照（Unlit）导出**：在 Blender 5.3 中使用 `Background` 着色器（或 `Light Path -> Is Camera Ray` 混合 `Transparent` 与 `Background`）可正确导出为 `KHR_materials_unlit`；纯 `Emission` 会导出为黑底自发光而非标准 Unlit。
3. **EEVEE 与 Cycles 双输出**：若角色使用 EEVEE 不支持的节点（如 `Principled Hair BSDF`），可在同一材质内放两个 `Material Output` 节点，分别指定 `target='EEVEE'` 与 `target='CYCLES'`。
4. **导出命令**：使用 `scripts/export_asset.py` 一键导出 glTF/GLB/FBX 并自动校验输出文件非空与尺寸正确。
