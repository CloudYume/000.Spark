---
name: music-arrangement-sv2
description: 面向编曲创作、翻唱制作与 Synthesizer V Studio 2 Pro 声乐合成的全流程工程技能。整合曲式结构与和声进行设计、配器密度与频段规划、中/日/英歌词韵律与 SV2 音素拆解、SV2 参数与 Vocal Mode 精细调教、SV2 原生插件脚本（JS/Lua）开发，以及 .svp（v203）工程自动化生成与体检闭环。
license: MIT
compatibility: Synthesizer V Studio 2 Pro（.svp v203，SVR3 声库如 Kasane Teto AI 2，内置 Duktape ES5.1 JS 与 Lua 5.4 脚本引擎）
---

# 编曲与 Synthesizer V Studio 2 Pro 协同工作流（music-arrangement-sv2）

以用户提供的创作主题、曲风参考、歌词草稿、MIDI/简谱或 `.svp` 工程为准，交付**结构清晰的编曲方案**、**可直接导入 SV2 的 `.svp`（v203）工程或调教参数**、**可复用的 SV2 插件脚本**以及**可量化的工程体检结果**。

> **核心铁律**
> 1. **先骨架后雕花**：和声进行、曲式能量曲线与主旋律节奏未立住前，不陷入单个音符的颤音或弯音微调。
> 2. **先声乐生理再技术参数**：主唱音域、换气间隙（`br`）与词曲声调/拍数对齐优先于炫技参数；每句超过 4–5 秒无换气必须审视并修正。
> 3. **编曲为人声留出中频走廊**：主唱核心基频与明亮度（`250 Hz – 4 kHz`）不能被厚重吉他、弦乐垫音或钢琴密集柱式和弦糊死，先靠配器声部排列（Voicing）错开，再用 EQ 轻修。
> 4. **AI 引擎与人工控制协同**：SV2 Pro 以 AI 音高与智能 Pitch Controls 为基底，先选对 Vocal Mode、AI Retakes 种子和 `mouthOpening` / `loudness` 宏观动态，再局部介入 `pitchControls` / `pitchDelta`，避免暴力画死失去呼吸感。
> 5. **所有工程交付必过体检**：通过 Python 工具生成或修改 `.svp` 后，必须运行 `svp_inspector.py` 验证版本、时间轴、音域、重叠音符与换气间隙。

---

## 一、本机执行环境（Windows + Synthesizer V Studio 2 Pro）

- **主程序路径**：`D:\SoftWare\Synthesizer V2\Synthesizer V Studio 2 Pro\synthv-studio.exe`（脚本中优先读环境变量 `SYNTHV2_EXE`，禁止硬编码桌面 `.lnk`）
- **SV2 用户脚本目录**：`%APPDATA%\Dreamtonics\Synthesizer V Studio 2\scripts\`（本工作区自定义脚本统一同步至其下 `PlayGround\` 子目录）
- **官方音素表真源**：`D:\SoftWare\Synthesizer V2\Synthesizer V Studio 2 Pro\clf-data2\phoneme-table.tsv`
- **Python 工程工具链**：位于 `107.Synthesizer/Code/`（运行一律使用 `python -B -X utf8`，零 `__pycache__` / `*.pyc`）：

```powershell
# 1. 查看 .svp 工程结构、音域、换气与重叠音符体检报告
python -B -X utf8 "107.Synthesizer\Code\svp_inspector.py" "path\to\song.svp"

# 2. 由 JSON 乐谱蓝图生成合法的 SV2 v203 .svp 工程
python -B -X utf8 "107.Synthesizer\Code\svp_builder.py" "path\to\blueprint.json" --out "path\to\song.svp"

# 3. 预览或同步自定义 JS/Lua 插件到 Synthesizer V Studio 2 Pro
python -B -X utf8 "107.Synthesizer\Code\sync_plugins.py" --dry-run
python -B -X utf8 "107.Synthesizer\Code\sync_plugins.py"
```

---

## 二、按需路由参考文档

仅在进入对应阶段时按需加载，避免上下文膨胀：

| 阶段 / 任务 | 本 Skill 参考文档 | `107.Synthesizer/Knowledge/` 深度知识库 |
| --- | --- | --- |
| 曲式设计、和声进行、调式借用与低音线条 | [sv2-workflow-checklist.md](references/sv2-workflow-checklist.md) | `music-theory-and-harmony.md` |
| 风格配器、织体密度曲线、节奏律动与频段规划 | [sv2-workflow-checklist.md](references/sv2-workflow-checklist.md) | `arrangement-and-orchestration.md` |
| SV2 参数曲线（含 `mouthOpening`）、Pitch Controls、AI Retakes | [sv2-workflow-checklist.md](references/sv2-workflow-checklist.md) | `sv2-tuning-and-parameters.md` |
| 中/日/英跨语种音素修正、爆破音/连读/换气处理 | — | `sv2-phonemes-and-multilingual.md` |
| 声库特性与 Vocal Mode 策略（含 Kasane Teto AI 2） | — | `sv2-voicebank-profiles.md` |
| 人声与伴奏混音链、空间混响、和声摆位与母带响度 | — | `vocal-mixing-and-mastering.md` |
| `.svp`（v203）底层 JSON 结构与 SV2 JS/Lua 脚本 API | [svp-v203-schema.md](references/svp-v203-schema.md) | `107.Synthesizer/Plugins/` |

---

## 三、编曲与 SV2 声乐制作 6 阶段门禁

### 阶段 0：定调、风格锚定与参考拆解
1. 明确曲风（J-Pop / Vocaloid Rock / Anisong / 抒情流行 / 国风 / 电子合成器流行 / R&B）、BPM、拍号（4/4、3/4、6/8）与目标情绪弧线。
2. 选定主唱声库与目标音域：根据声库甜区（Sweet Spot）定调，不盲目用 C 大调硬扛，确保副歌最高音落在声库有张力但不撕裂的区段。
3. **门禁**：输出一份一页纸曲目蓝图（BPM、调性、全曲段落小节数、情绪强度 1–10 分曲线、目标声库与核心配器清单）。

### 阶段 1：和声骨架与曲式能量设计
1. 为 Intro / Verse / Pre-Chorus / Chorus / Bridge / Outro 分配差异化的和弦功能推进（例如主歌克制留白、预副歌用 IV–V/IV–iii–vi 或挂留和弦蓄力、副歌展开大张力进行如 IV–V–iii–vi 或经典王道/小室进行）。
2. 先校验**低音线条（Bassline）**的级进/跳进顺滑度，再确定鼓组律动（底鼓与贝斯锁定点、军鼓反拍张力、Hi-hat 密度阶梯）。
3. **门禁**：全曲和弦表 + 每段配器进出矩阵（明确哪几轨在主歌休止、副歌进入）。

### 阶段 2：主旋律、歌词韵律与音节拟合
1. **中文防倒字**：一/二/三/四声的相对走势与旋律走向尽量契合，三声低拐避免强拍高跳，四声下行贴合落音。
2. **日语拍数（Mora）规则**：促音（っ）通过缩短前音+微休止或 `cl` 表现；拨音（ん）与长音（ー）匹配时值；拗音占一拍不拆两音符。
3. **英文重音与弱读**：实词重音落强拍，冠词/介词落弱拍；辅音簇过密处适当提前起音（Pre-delay）保证清晰度。
4. **门禁**：可用 `svp_builder.py` 生成初版主唱 `.svp` 工程，或在 SV2 中完成裸唱（Piano + Vocal）通听，确认旋律记忆点与可唱性。

### 阶段 3：SV2 Pro 声乐精调（先宏观后微观）
1. **声库与 Vocal Mode**：按段落分配 Vocal Mode（主歌柔/气声、预副歌推力渐强、副歌 Power/Bright/Clear、桥段收束或换色）。
2. **AI Retakes 抽卡与段落定型**：优先用 AI Retakes 筛选自然起伏的音高与音色基线，锁定满意的 Take，再做局部编辑。
3. **宏观动态参数**：
   - `loudness`：句头轻入、重拍核心字微推、长音中段撑住、句尾自然回落；
   - `tension` + `breathiness`：构成"发声紧绷度 vs 气声松弛度"核心轴（副歌高音适度加 `tension`、弱句与气尾加 `breathiness`）；
   - `mouthOpening`（SV2 新增）：长元音、副歌呐喊字适度放大开口度，私语/闭口句适度收窄；
   - `gender` / `toneShift`：主唱微调声线年龄感，和声轨可适度偏移 `gender` 拉开音色分离度。
4. **音高与音素微修**：优先使用 SV2 Pitch Controls 锚点修正滑音、起音上滑（Scoop）与尾音轻落（Fall），只在特殊装饰音/转音/摇滚嘶吼处细画 `pitchDelta`。
5. **换气与咬字**：句间合理放置 `br`（避免过响，通常压低局部 `loudness`），清塞音（p/t/k）与齿擦音（s/sh/ch）按语速微调音素时长比例。

### 阶段 4：和声编排与伴奏配器细化
1. **和声设计**：副歌常用主唱下方三度/上方三度或六度呼应，必要时加八度低衬或左右声像双轨加厚（ADT）；和声轨适当提高 `breathiness`、微调 `gender` 并略微延后/弱化辅音爆破，避免抢主唱咬字。
2. **配器频段分工**：
   - 极低/低频（`30–180 Hz`）：Kick + Bass（侧链或时值错峰）；
   - 中低频（`180–500 Hz`）：钢琴左手、吉他低音区、暖垫音（注意给主唱胸声留空）；
   - 中频核心（`500 Hz–3 kHz`）：主唱独占正中，节奏吉他/合成器/钢琴柱式向左右声像展开或做动态 EQ 让位；
   - 高频空气感（`5–16 kHz`）：Hi-hat、沙锤、人声气声与弦乐泛音。

### 阶段 5：混音、母带与交付验收
1. SV2 导出干声建议：`48 kHz / 24-bit` WAV，单声道主唱干声（`numChannels: 1`），关闭默认混响与过度限幅，如需分离气声轨道可按需配置 `aspirationFormat`。
2. 主唱基础混音链参考：高通滤波（`80–110 Hz`）→ 减法 EQ 去浑浊/鼻音 → 轻度快速压缩抓瞬态（FET）→ 柔和压缩稳平均电平（Opto）→ De-Esser 控齿音（`5–9 kHz`）→ 发送式短板混响/延迟（Pre-delay 20–40 ms 保留清晰度）。
3. **最终门禁**：运行 `svp_inspector.py` 确认无异常重叠音符、极端越界音高与过长无换气段；核对成品响度（流媒体目标约 `-14` 至 `-10 LUFS`，True Peak ≤ `-1.0 dBTP`）并留存最终 `.svp` 与导出记录。
