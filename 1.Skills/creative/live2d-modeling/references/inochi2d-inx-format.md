# Inochi2D `.inx` 二进制与 JSON 格式规范（实测验证版）

本文档基于对 Inochi2D 官方示例模型 `Aka.inx`（17.73 MB，76 贴图，v0.7.1）与 `Midori.inx`（20.59 MB，81 贴图，v0.7.2）逐字节反解析与数学验证整理，可直接用于程序化生成或校验 Inochi Creator / Inochi Session 兼容的 `.inx`（`.inp` 同构）人偶文件。

---

## 一、二进制封包格式（Big-Endian）

整个 `.inx` 文件由 **Header + JSON Payload + Texture Section + 可选 EXT_SECT** 顺序拼接，所有无符号整数均为**大端序（`>I`）**，总字节数必须精确消耗完毕（无多余尾字节）。

```text
Offset   Size        Type / Value    说明
-------------------------------------------------------------------------
0        8 bytes     b"TRNSRTS\x00"  固定魔数（Inochi2D 二进制标识）
8        4 bytes     uint32 (>I)     json_len：UTF-8 JSON 字节长度
12       json_len    UTF-8 JSON      Puppet 主体 JSON 数据
...      8 bytes     b"TEX_SECT"     贴图段魔数
...      4 bytes     uint32 (>I)     tex_count：贴图槽总数
  [循环 tex_count 次，槽号 i = 0 .. tex_count-1]:
         4 bytes     uint32 (>I)     tex_len：单张贴图数据字节数
         1 byte      uint8 (B)       tex_encoding：
                                       0 = PNG（无损 RGBA，推荐程序导出使用）
                                       1 = TGA（32-bit RLE BGRA，Aka/Midori 使用）
                                       2 = BC7（GPU 压缩贴图）
         tex_len     raw bytes       对应编码的原始图片字节流
...      [可选] 扩展段（EXT_SECT）:
         8 bytes     b"EXT_SECT"     扩展段魔数
         4 bytes     uint32 (>I)     ext_count：厂商数据条目数
  [循环 ext_count 次]:
         4 bytes     uint32 (>I)     name_len
         name_len    UTF-8 str       厂商键名（如 com.inochi2d.creator.FlipConfig）
         4 bytes     uint32 (>I)     payload_len
         payload_len raw bytes       JSON 或二进制扩展数据
```

> **编码要点**：程序化打包推荐 `tex_encoding = 0`（标准 RGBA PNG，文件头 `\x89PNG\r\n\x1a\n`），Inochi2D 原生 `ShallowTexture` 直接支持且体积比 RLE TGA 更小、无平台色道翻转歧义。

---

## 二、JSON 顶层结构

实测 `Aka.inx` / `Midori.inx` 顶层键集合：

```json
{
  "meta": {
    "name": "CharacterName",
    "version": "1.0-alpha",
    "rigger": "Author",
    "artist": "Artist",
    "rights": null,
    "copyright": "",
    "licenseURL": "",
    "contact": "",
    "reference": "",
    "thumbnailId": 4294967295,
    "preservePixels": false
  },
  "physics": {
    "pixelsPerMeter": 1000.0,
    "gravity": 9.8
  },
  "nodes": { "...Root Node 树..." },
  "param": [ "...Parameter 数组..." ],
  "automation": [],
  "animations": {},
  "groups": []
}
```

- `thumbnailId`: `4294967295`（`0xFFFFFFFF`）表示无缩略图贴图槽；若指定则指向有效贴图槽索引。
- `physics`: 全局物理换算基准，`pixelsPerMeter = 1000.0`、`gravity = 9.8` 为官方标准值。

---

## 三、坐标系、Z-Sort 与节点树（`nodes`）

### 3.1 坐标系与 UV 精确公式（实测误差 `0.00000`）

经 `Aka.inx`（Skirt 1548×1029）与 `Midori.inx`（Body 692×870）顶点与 UV 反算验证：

- **2D 空间方向**：**`+X` 向右，`+Y` 向下**（与图像像素坐标系同向）。
- **Part 局部网格坐标**：以贴图中心为原点 `(0, 0)`，单位为像素：
  $$v_x \in [-W/2,\ +W/2], \quad v_y \in [-H/2,\ +H/2]$$
- **UV 映射公式**（左上角 `(0, 0)`，右下角 `(1, 1)`）：
  $$u = \frac{v_x + W/2}{W}, \qquad v = \frac{v_y + H/2}{H}$$
- **全局世界位置**：由父链 `transform.trans` 累加（若 `lockToRoot: true` 则直接以 Root 空间定位）；旋转 `transform.rot = [rx, ry, rz]` 单位为**弧度（radians）**（实测 `Head:: Roll` 的 `transform.r.z` 范围为 `[-0.2, +0.2]` rad ≈ ±11.5°）。

### 3.2 Z-Sort 绘制顺序（极易搞反！）

实测 `Aka.inx` 节点 `zsort` 分布：
- 后发 `Back Side:: Hair`: `+0.53`，尾巴 `Tail`: `+0.45`（在后方）
- 脸部 `Face`: `-0.50`
- 前发 `Front Hair:: Center`: `-1.42`
- 眉毛 `Eyebrow:: Right`: `-2.38`（在最前方）

**规则**：
1. **数值越小（越负）越靠前绘制（靠近镜头）；数值越大（越正）越靠后绘制。**
2. **`zsort` 沿父子链累加**：`effective_z = parent.effective_z + node.zsort`。规划图层深度时应先按后→前排定绝对目标 `Z`（例如 `+10.0` 到 `-10.0`），再为每个子节点写入 `node.zsort = target_z - parent_target_z`。

### 3.3 节点类型与必备字段

所有节点均包含公共头：
`uuid`（全局唯一 `uint32`，不可为 0 或 `4294967295`）、`name`、`type`、`enabled`（`true`）、`zsort`（`float`）、`transform`（`{"trans":[x,y,0], "rot":[0,0,0], "scale":[1,1]}`）、`lockToRoot`（`false`），容器节点可含 `children: []`。

| 节点 `type` | 作用 | 特有字段（来自 Aka/Midori 实测） |
| --- | --- | --- |
| `Node` | 空变换骨架/枢轴（Root、Head、Body、Torso 等） | 仅公共字段 + `children` |
| `Part` | 可渲染贴图网格部件 | `textures`、`mesh`、`blend_mode`、`opacity`、`tint`、`screenTint`、`emissionStrength`、`mask_threshold`、`masks`（可选）、`psdLayerPath` |
| `MeshGroup` | 群体网格变形器（如 `Body:: MeshGroup`，类似 Live2D 弯曲变形器） | `mesh`（含 `grid_axes`）、`dynamic_deformation: true`、`translate_children: false` |
| `Composite` | 离屏合成组（支持组混合与 `ClipToLower`） | `blend_mode`、`opacity`、`tint`、`screenTint`、`mask_threshold` |
| `SimplePhysics` | 物理弹簧/单摆驱动器（写入指定 Parameter） | `param`、`model_type`、`map_mode`、`gravity`、`length`、`frequency`、`angle_damping`、`length_damping`、`output_scale`、`local_only` |

#### `Part` 关键字段规范
```json
{
  "uuid": 100001,
  "name": "Face_Base",
  "type": "Part",
  "enabled": true,
  "zsort": -0.5,
  "transform": { "trans": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": [1.0, 1.0] },
  "lockToRoot": false,
  "textures": [0, 4294967295, 4294967295],
  "mesh": {
    "verts": [/* 2*N floats: x0,y0, x1,y1, ... */],
    "uvs": [/* 2*N floats: u0,v0, u1,v1, ... */],
    "indices": [/* 3*M ints: i0,j0,k0, ... 均在 [0, N-1] */],
    "origin": [0.0, 0.0]
  },
  "blend_mode": "Normal",
  "tint": [1.0, 1.0, 1.0],
  "screenTint": [0.0, 0.0, 0.0],
  "emissionStrength": 1.0,
  "mask_threshold": 0.5,
  "opacity": 1.0,
  "psdLayerPath": "/Head/Face/Face_Base"
}
```

- `textures`：`[albedo_slot, emissive_slot, bumpmap_slot]`，`4294967295`（`0xFFFFFFFF`）表示空槽（v0.7.2+ 规范；单元素 `[albedo_slot]` 亦兼容）。
- `blend_mode`：常见值 `"Normal"`、`"Multiply"`、`"Screen"`、`"Overlay"`、`"LinearDodge"`、`"ClipToLower"`。
- **遮罩/剪贴（Clipping）两种官方写法**：
  1. **显式 `masks` 列表**（推荐，独立于组层级）：
     ```json
     "masks": [{ "source": 2611544751, "mode": "Mask" }]
     ```
     `source` 为被剪贴基座 `Part` 的 `uuid`；`mode` 为 `"Mask"`（保留重叠区）或 `"DodgeMask"`（反选挖空）。用于虹膜剪贴至眼白、口腔内容剪贴至口腔底、投影剪贴至皮肤/裙摆。
  2. **`Composite` + `ClipToLower`**：如 `Aka.inx` 眼部使用 `Composite` 包裹 `Eye:: White (Normal)` → `Eyeball (ClipToLower)` → `Eye Light (ClipToLower)`。

---

## 四、参数（`param`）与绑定（`bindings`）精确结构

### 4.1 Parameter 对象

无论 1D 还是 2D 参数，`min`、`max`、`defaults` 均为 **2 元素数组**，`axis_points` 为 **2 行归一化数组（严格升序，范围 `0.0` 到 `1.0`）**：

```json
{
  "uuid": 1548714268,
  "name": "Head:: Yaw-Pitch",
  "is_vec2": true,
  "min": [-1.0, -1.0],
  "max": [1.0, 1.0],
  "defaults": [0.0, 0.0],
  "axis_points": [
    [0.0, 0.5, 1.0],
    [0.0, 0.5, 1.0]
  ],
  "bindings": [ ... ]
}
```

- **1D 参数约定**（实测 `Aka.inx` `Head:: Roll`）：
  `is_vec2: false`，`min: [-1.0, 0.0]`（或 `[0.0, 0.0]`），`max: [1.0, 1.0]`，`defaults: [0.0, 0.0]`，`axis_points: [[0.0, 0.5, 1.0], [0.0]]`（第二轴长度固定为 `1`）。

### 4.2 Binding 矩阵维度与 `deform` 语义

设 `nx = len(axis_points[0])`、`ny = len(axis_points[1])`（1D 参数时 `ny = 1`）：

- `values` 与 `isSet` 的外层长度为 `nx`，内层长度为 `ny`（即 `values[ix][iy]`、`isSet[ix][iy]`）。
- **`param_name` 支持列表**（Aka/Midori 实测）：
  - 标量绑定（`values[ix][iy]` 为 `float`）：
    - `transform.t.x`、`transform.t.y`、`transform.t.z`（像素平移增量）
    - `transform.r.x`、`transform.r.y`、`transform.r.z`（**弧度**旋转增量）
    - `transform.s.x`、`transform.s.y`（缩放倍率，默认休止值 `1.0`）
    - `zSort`（深度偏移）、`opacity`（不透明度）
  - 网格变形绑定（`param_name == "deform"`）：
    - `values[ix][iy]` 为长度等于目标节点顶点数 `N = len(mesh.verts) // 2` 的二维数组 `[[dx0, dy0], [dx1, dy1], ...]`。
    - **实测验证**：休止点（默认参数值处）所有 `[dx, dy]` 均为 `[0.0, 0.0]`，即 `deform` 存储的是**相对静态网格的逐顶点增量偏移（delta）**，而非绝对坐标！
- `interpolate_mode`: `"Linear"`（推荐）或 `"Nearest"`。

---

## 五、`SimplePhysics` 物理节点规范

Inochi2D 中物理不直接改顶点，而是由挂载在驱动父节点（如 `Face`、`Skirt`、`Hand`）下的 `SimplePhysics` 节点模拟单摆/弹簧位移，**实时写入某个专属物理 Parameter（`param` 字段存该参数的 `uuid`）**，再由该 Parameter 的 `bindings` 驱动目标部件的 `deform` 或 `transform.r.z`：

```json
{
  "uuid": 810680760,
  "name": "Hair_Drill_L:: Phys",
  "type": "SimplePhysics",
  "enabled": true,
  "zsort": 0.0,
  "transform": { "trans": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": [1.0, 1.0] },
  "lockToRoot": false,
  "param": 3043385361,
  "model_type": "SpringPendulum",
  "map_mode": "XY",
  "gravity": 1.0,
  "length": 250.0,
  "frequency": 1.0,
  "angle_damping": 0.5,
  "length_damping": 0.5,
  "output_scale": [0.3, 0.3],
  "local_only": false
}
```

### Aka / Midori 实测物理参数经验值

| 部件类型 | `model_type` | `length` (px) | `frequency` | `angle_damping` | `length_damping` | `output_scale` |
| --- | --- | --- | --- | --- | --- | --- |
| 前刘海 / 呆毛 / 领结 | `SpringPendulum` | `100` | `1.0` | `0.5–0.7` | `0.5` | `[0.1–0.2, 0.1–0.2]` |
| 侧发 / 后发 / 双马尾卷发 | `SpringPendulum` | `200–300` | `1.0` | `0.5` | `0.5` | `[0.2–0.3, 0.2–0.3]` |
| 腰部大蝴蝶结 / 飘带 | `SpringPendulum` | `450` | `1.0` | `0.5` | `0.5` | `[0.5, 0.5]` |
| 长袖摆 | `SpringPendulum` | `600` | `1.0` | `0.5` | `0.5` | `[0.3, 0.3]` |
| 长裙 / 蓬蓬裙摆 | `SpringPendulum` | `900` | `1.0` | `0.5` | `0.5` | `[0.5, 0.5]` |
| 瞳孔高光果冻抖动 | `SpringPendulum` | `100` | `1.0` | `0.5` | `0.5` | `[0.5, 0.5]` |

---

## 六、打包与回读校验清单

生成 `.inx` 后，必须运行回读校验脚本确认以下全部通过：
1. 魔数校验：前 8 字节为 `b"TRNSRTS\x00"`，JSON 后紧接 `b"TEX_SECT"`，总消耗字节数 == 文件长度。
2. 贴图校验：每个槽位可由 `PIL.Image.open()` 无错解码为 RGBA 图像，宽高 > 0，所有 `Part.textures[0]` 均在 `[0, tex_count - 1]` 内。
3. UUID 完整性：所有节点 `uuid` 与参数 `uuid` 互不重复且非 0 / `0xFFFFFFFF`；每个 `binding.node`、`mask.source`、`SimplePhysics.param` 均指向已存在的节点或参数 UUID。
4. 网格合法性：每个 `Part` 满足 `len(verts) == len(uvs)` 且为偶数，`len(indices) % 3 == 0`，所有索引 `< len(verts)//2`，无退化（零面积）三角形。
5. 绑定形状校验：每个 `binding` 的 `values` 与 `isSet` 维度严格等于 `len(axis_points[0]) × len(axis_points[1])`；若 `param_name == "deform"`，每个单元格长度严格等于目标节点顶点数 `len(verts)//2`。
