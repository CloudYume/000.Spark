# Blender 5.3.0 `bpy` API 变更与无头执行可靠性规范

本机实测版本为 **`Blender 5.3.0`**（Python 3.13，Windows Steam 安装）。旧版教程与常见模型记忆中的 3.x / 4.x 写法在 5.3 中极易报错，编写建模/材质/渲染脚本前先核对本表。

---

## 一、Blender 4.x → 5.3 高频破坏性 API 变更

| 旧写法（会报错或失效） | Blender 5.3 正确写法 |
| --- | --- |
| `scene.render.engine = 'BLENDER_EEVEE_NEXT'` | `'BLENDER_EEVEE'`（Cycles 为 `'CYCLES'`，灰模为 `'BLENDER_WORKBENCH'`） |
| `mat.use_nodes = True` / `world.use_nodes = True` | 5.0 起已弃用，新建材质与世界默认自带节点树（如需兼容旧版用 `if bpy.app.version < (5, 0, 0):`） |
| `mesh.use_auto_smooth = True` / `auto_smooth_angle` | 已移除。改用 `bpy.ops.object.shade_smooth_by_angle(angle=...)`；自定义法线直接用 `mesh.normals_split_custom_set(...)` 或 `Data Transfer` 即可生效 |
| `mesh.calc_normals_split()` / `loop.normal` | 读取 `mesh.corner_normals`（只读）与 `mesh.normals_domain` |
| `mod["Socket_2"] = 1.0`（几何节点输入） | `mod.properties.inputs.Socket_2.value = 1.0`；属性切换用 `.type = "ATTRIBUTE"` 与 `.attribute_name` |
| `scene.node_tree` / `scene.use_nodes = True` | `scene.compositing_node_group`（5.3 新增合成效果栈 `scene.compositor_effects`，`compositing_node_group` 读写当前激活效果组） |
| `CompositorNodeMixRGB` / `CompositorNodeGamma` | 统一改用 Shader 节点等价类 `ShaderNodeMix` / `ShaderNodeGamma` |
| `Principled BSDF` 旧接口名 `Subsurface`/`Specular`/`Transmission`/`Coat`/`Emission` | `'Subsurface Weight'`, `'Specular IOR Level'`, `'Transmission Weight'`, `'Coat Weight'`, `'Sheen Weight'`, `'Emission Color'` |
| `mat.blend_method` / `mat.shadow_method` | `mat.surface_render_method = 'DITHERED'` 或 `'BLENDED'`；阴影开关在对象层 `ob.visible_shadow` |
| `Boolean` 解算器 `'FAST'` | `'FLOAT'`（可选 `'EXACT'` / `'FLOAT'` / `'MANIFOLD'`） |
| `action.fcurves` / `action.groups` | 5.0 起全为分层 Action：`anim_utils.action_ensure_channelbag_for_slot(action, slot)` → `cb.fcurves` |
| `armature.layers` / `bone.layers` / `bone.select` | 骨骼集合 `arm.collections`；选中状态用 `pose_bone.select` 或 `edit_bone.select` |
| `GreasePencilv3` / `bpy.data.grease_pencils_v3` | `GreasePencil` / `bpy.data.grease_pencils` |
| `image_settings.file_format = 'FFMPEG'` | 5.0 起须先设 `image_settings.media_type = 'VIDEO'`（或 `'IMAGE'`）再设 `file_format` |
| `scene["cycles"]` 字典式访问 `bpy.props` | 仅支持属性访问（`scene.cycles`） |
| `bgl` 模块 / 无头直接用 `gpu` | `bgl` 已移除；后台模式用 `gpu` 前必须先调用 `gpu.init()` |
| `LoopTools` 插件依赖 | 5.3 已内置 `mesh.relax_edge_loops`、`mesh.space_edge_loops_evenly`、`mesh.primitive_quad_sphere_add` |
| Sky `sun_disc` 仅可见 | 5.3 起 `sun_disc=True` 会实际照亮场景；若场景已有独立 Sun 灯，请设 `sun_disc=False` |

> 遇未知属性/枚举时，不要猜测，直接用命令行探查：`dir(obj)`、`[i.identifier for i in T.bl_rna.properties[p].enum_items]`。

---

## 二、无头 `bpy` 编程硬规范

1. **退出码守卫**：永远在 `-P` / `--python` 前传入 `--python-exit-code 1`。构建异常时立即中止后续渲染与验收，严禁拿旧 `.blend` 渲染充当新结果。
2. **优先 Data API，少用 `bpy.ops`**：
   - 建模/批量编辑优先用 `bpy.data`、`bmesh`、`mesh.attributes` 和 `numpy` + `foreach_get/set`（Blender 5.3 内置 numpy，无需外部安装）。
   - 必须调用 `bpy.ops` 时显式包 `with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):` 并检查返回值含 `'FINISHED'`。
3. **节点按 `type` 查找，禁止按显示名**：用 `n.type == 'BSDF_PRINCIPLED'` / `'OUTPUT_MATERIAL'`，避免中文界面下 `"Principled BSDF"` 找不到节点。
4. **求值网格必须释放**：读取修改器求值结果用 `depsgraph = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(depsgraph); me = ev.to_mesh()`，使用后立即 `ev.to_mesh_clear()`；修改变换后调用 `bpy.context.view_layer.update()` 再读 `matrix_world`。
5. **曲线坐标维度**：Poly/NURBS 曲线点 `co` 为 4 维 `(x, y, z, w)`，计算取前 3 维、写回保留第 4 维；原生 `CURVES` 对象通过 `data.attributes['position']` 与 `'radius'` 访问。
6. **避免失效引用**：应用/删除修改器、删除对象或 `open_mainfile` 后，此前保存的 Python RNA 对象引用全部失效；先收集名称列表或重开后按名称重新从 `bpy.data` 获取。
7. **防悬空引用与覆盖手工版本**：修改已有工程时先备份或另存递增版本（如 `char_v02.blend`），勿与打开的 Blender GUI 并发写同一文件。

---

## 三、自动取景、灰模隔离与射线遮挡诊断

1. **防空对象哨兵值缩歪构图**：自动计算相机取景时，对每个展示对象取依赖图求值顶点（跳过空网格），转换至世界空间再投影到相机空间，同时考虑画幅宽高比与余量；渲染后仍须看图确认无裁切、无过度留白。
2. **配准相机 vs 展示相机**：前后对比时锁定配准相机参数（投影/焦距/机位/分辨率），不要通过拉远镜头掩盖形体问题。
3. **灰模诊断隔离**：灰模或线框检查在独立临时脚本/场景覆盖中执行，不污染正式 `.blend` 的材质与灯光；若隐藏了镜片或关闭了发片 alpha，报告中如实注明。
4. **像素射线定位露色/穿模**：当某视角反复出现发际线露皮或层间穿插却肉眼难分责任对象时，从该相机像素发射世界空间射线，对所有候选对象的求值网格求交并按距离排序，列出全部命中对象、面索引与材质/alpha，精准修改责任对象，绝不靠整体粗暴缩放掩盖。
