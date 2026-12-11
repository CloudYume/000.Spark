# Live2D / Inochi2D 分层拆件与 PSD 规范

本指南总结自 Inochi2D 官方工程 `Aka.psd` / `Midori.psd`（3500×5500，76/81 层）与 `zeikar/iki` 插画切分实践，规定单张立绘拆件、遮挡补绘、边缘去白边与标准 `.psd` 输出的技术标准。

---

## 一、画布与文件格式铁律

| 项目 | 规范要求 | 原因说明 |
| --- | --- | --- |
| 文件版本 | 标准 Adobe PSD（`ver=1`，魔数 `8BPS`） | 禁用 PSB；Cubism、Inochi Creator、Iki 均以 8-bit RGB PSD 为标准输入 |
| 位深与色彩 | 8-bit RGB / RGBA（`ColorMode = RGB`） | 16-bit 或 CMYK 会导致多数 Live2D 导入器报错或色偏 |
| 图层类型 | 仅允许**栅格像素图层（Pixel Layer）**与**普通文件夹（Group）** | 禁止文字层、矢量形状、智能对象、调整图层；所有图层样式必须栅格化合并 |
| 混合模式 | 仅用 `Normal`、`Multiply`（阴影/透发眉毛）、`Linear Dodge (Add)`（高光） | 与 Live2D Cubism / Inochi2D 渲染管线 1:1 映射（实测 `Midori.psd` 即此三种） |
| 透明背景 | 删除纯色背景层与草稿层，每件独立透明 RGBA | 禁止白底直接导入 |
| 左右命名 | `_L` = **角色自身左侧（画面右侧，+X）**；`_R` = **角色自身右侧（画面左侧，-X）** | 与 Live2D `ParamEyeLOpen`、Inochi2D、Iki 全生态统一 |

---

## 二、标准分组层级与 Z 序（自底向上 / 从后到前）

> **核心原则**：在 Photoshop 面板中「越靠上越靠前」，但在 `psd-tools` Python API 列表中「索引 0 为最底层（最靠后）」。且**后发不可放进 `Head` 文件夹内**（否则 PSD 合成时后发会盖在身体前方），必须单独置于 `Body` 之下！

### 推荐自底向上图层树（后 → 前）

1. **`BackHair/`（最底层，位于身体后方）**
   - `Hair_Back`：后脑勺与垂落发尾主体
   - `Hair_Drill_Back_L` / `Hair_Drill_Back_R`（或双马尾/长辫子主体；若部分发卷垂在胸前则另切前段或按 Z 序分层）
2. **`Body/`**
   - `Legs/`：`Leg_L`, `Leg_R`（含鞋袜，可选 `Leg_Shadow` `[Multiply]`）
   - `Arms/`：`Arm_L`, `Arm_R`（复杂全身可拆 `UpperArm` / `Forearm` / `Hand` + 肘部圆盖）
   - `Outfit/`：
     - `Neck`（**关键**：上沿必须延伸至下巴后方至少鼻底高度！）
     - `Neck_Shadow` `[Multiply]`（下颌投射颈影）
     - `Body_Torso`（躯干/内搭/衣领）
     - `Skirt_Petticoat`（衬裙/裙摆内层）
     - `Skirt_Front`（主裙面）
     - `Skirt_Argyle_Strap` / `Belt` / `Ribbon`（悬垂飘带/领结/腰带，独立用于物理摆动）
3. **`Head/`**
   - `Face/`：
     - `Ear_L`, `Ear_R`（独立或补全在侧发后方）
     - `Face_Base`（**无眼、无眉、无鼻、无嘴的纯净脸底**，额头向上补满至头颅顶）
     - `Blush_L`, `Blush_R`（柔和腮红渐变，无硬边）
     - `Hair_Shadow_Face` `[Multiply]`（刘海投射脸影，可选）
     - `Nose`（独立鼻尖与阴影，转头最强深度线索）
   - `Mouth/`：
     - `Mouth_Inner`（暗红褐口腔底）
     - `Mouth_Teeth` / `Mouth_Tongue`（可选，剪贴至 `Mouth_Inner`）
     - `Mouth_Lip_Lower` / `Mouth_Lip_Upper`（或简化双态 `Mouth_Closed` + `Mouth_Open`）
   - `Eyes/`（左右严格对称结构）：
     - `Eye_White_L` / `_R`（**实心不透明纯白眼白**，用于剪贴虹膜）
     - `Eye_Iris_L` / `_R`（完整圆/椭圆虹膜+瞳孔，含上睫毛遮挡部分；剪贴至眼白）
     - `Eye_Highlight_L` / `_R`（高光点，剪贴至眼白）
     - `Eye_Lash_Lower_L` / `_R`（下眼睑/下睫毛，盖在虹膜下缘之上）
     - `Eye_Lash_Upper_L` / `_R`（上睫毛/上眼线/双眼皮折痕，眨眼向下折叠）
   - `Hair/`：
     - `Hair_Side_L` / `_R`（耳前鬓角/侧发，根部向上延伸藏于刘海下）
     - `Hair_Bangs_Front`（前刘海主体，复杂造型可细分为 `Center` / `L1` / `R1`）
     - `Eyebrow_L` / `_R`（置于刘海之上或 `[Multiply]` 透发，保持表情清晰）
     - `Hair_Bow_White` / `Headset`（发饰/头饰）
     - `Hair_Ahoge`（呆毛，最顶层）

---

## 三、单张插画拆件与遮挡补绘（Occlusion Inpainting）规范

从已完稿单张立绘切分时，切开只是第一步，**补全被遮挡区域（Inpainting）与消除边缘白晕（De-fringing）**直接决定绑定后是否穿帮：

### 3.1 必须补绘的 7 大遮挡区

| 被遮挡底层 | 遮挡上层 | 补绘要求 | 不补绘的穿帮后果 |
| --- | --- | --- | --- |
| `Face_Base`（眼/眉/鼻/嘴区） | 五官 | 干净平滑肤色完全覆盖，无残影 | 眨眼露重影、转头出现双鼻子/残眉 |
| `Face_Base`（额头与太阳穴） | 前刘海与侧发 | 按头颅椭圆向上补满至发际线内 | 刘海摆动或点头时额头漏黑洞/背景色 |
| `Neck`（顶部） | 下颌/脸部 | 向上延展补绘至至少鼻底高度 | 抬头或转头时下巴与脖子断裂露缝 |
| `Hair_Back`（头壳区） | 脸部与侧发 | 填满脸后及双马尾根部后方的发色 | 转头或甩发时脸侧/发根后方漏背景 |
| `Hair_Drill` / `Hair_Side` 根部 | 发圈/前刘海 | 根部向锚点内延展 `15–40 px` 无描边纯色 | 摆动或转头时发根脱节露缝 |
| `Eye_White` 与 `Eye_Iris` | 虹膜 / 上睫毛 | 眼白需在虹膜后填纯白；虹膜上方须补全圆弧 | 视线转动时眼白出现破洞或虹膜切平 |
| `Body_Torso` / `Skirt_Front` | 手臂 / 飘带 / 发尾 | 遮挡后方的衣身与裙面补齐纹理/底色 | 抬手或裙带飘动时衣服露出空白缺口 |

### 3.2 抗锯齿边缘去白边（White Halo Removal）

白底立绘抠图最常见的 P0 缺陷是角色轮廓出现一圈 1–2 px 的灰白色毛边（白底色混入半透明边缘像素）：
1. **背景建模与软抠图**：以四角/边缘采样估算准确背景色 $C_{\text{bg}}$，对低饱和高亮度边缘计算连续 Alpha 而非硬阈值。
2. **颜色反混合（Color Unmixing）**：对所有半透明边缘像素（$0 < \alpha < 1$），解出真实前景色 $C_{\text{fg}} = \text{clip}\left(\frac{C_{\text{obs}} - (1 - \alpha) C_{\text{bg}}}{\alpha},\ 0,\ 255\right)$，或用邻近高 Alpha（$\alpha > 0.9$）像素做最近邻/距离变换色彩外扩替换边缘 RGB。
3. **验证方式**：将每个部件叠加在**深灰/纯黑背景与棋盘格**上拼图放大检查（不可只在白底看图！）。

---

## 四、Python `psd-tools 1.27.0` 写入速查

```python
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode

psd = PSDImage.new("RGBA", (W, H), color=(0, 0, 0, 0))
# 严格按【从后到前（自底向上）】顺序创建组和图层
g_back = psd.create_group(name="BackHair", open_folder=True)
g_body = psd.create_group(name="Body", open_folder=True)
g_head = psd.create_group(name="Head", open_folder=True)
g_face = g_head.create_group(name="Face", open_folder=True)
g_eyes = g_head.create_group(name="Eyes", open_folder=True)
g_hair = g_head.create_group(name="Hair", open_folder=True)

layer = PixelLayer.frompil(rgba_crop_img, psd, name="Face_Base", top=y0, left=x0)
layer.blend_mode = BlendMode.NORMAL
layer.opacity = 255
g_face.append(layer)

psd.save("character_live2d.psd")
```
