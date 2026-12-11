# Synthesizer V Studio 2 Pro `.svp`（v203）与脚本 API 技术速查

> 本文档基于本机 **Synthesizer V Studio 2 Pro** 实测生成工程（`version: 203`）与内置脚本接口整理，用于指导 `svp_builder.py`、`svp_inspector.py` 及 `107.Synthesizer/Plugins/` 中的 JS/Lua 插件开发。

---

## 1. 时间单位：Blicks

Synthesizer V 全系列内部统一使用 **Blick** 作为无损整数时间单位：

- `1 四分音符（1 Quarter Note / 1 拍 @ 4/4）= 705,600,000 blicks`
- `1 八分音符 = 352,800,000 blicks`
- `1 十六分音符 = 176,400,000 blicks`
- `1 三十二分音符 = 88,200,000 blicks`
- `1 三连音八分音符 = 235,200,000 blicks`
- `1 全音符（4/4 一小节）= 2,822,400,000 blicks`

`705,600,000 = 2^8 × 3^2 × 5^5 × 7^2`，可被常见拍号与连音（2/3/4/5/6/7/8/12/16/32）精确整除。

---

## 2. `.svp` v203 顶层结构

`.svp` 为 UTF-8 JSON 文件（部分由 SV2 自动保存的恢复文件末尾可能带 `\x00` 填充，解析时应 `rstrip("\x00")`）：

```json
{
  "version": 203,
  "uuid": "<uuid4>",
  "time": {
    "meter": [{ "index": 0, "numerator": 4, "denominator": 4 }],
    "tempo": [{ "position": 0, "bpm": 120.0 }],
    "startTimeSeconds": 0.0
  },
  "library": [],
  "tracks": [ ... ],
  "renderConfig": {
    "destination": "",
    "filename": "untitled",
    "numChannels": 1,
    "aspirationFormat": "noAspiration",
    "bitDepth": 24,
    "sampleRate": 48000,
    "exportMixDown": true,
    "exportPitch": false,
    "bypassPan": false,
    "bypassGain": false,
    "bypassEffects": false
  },
  "projectMixer": {
    "gainDecibel": 0.0,
    "pan": 0.0,
    "mute": false,
    "solo": false,
    "display": true
  },
  "loopBegin": 0,
  "loopEnd": 0,
  "loopEnabled": false
}
```

### 轨道（`tracks[]`）与分组（`mainGroup` / `mainRef`）
- `track` 关键字段：`name`, `dispColor`, `dispOrder`, `renderEnabled`, `mixer`, `mainGroup`, `mainRef`, `groups`。
- `mainRef.database` 标识声库，例如本机实测的 Kasane Teto AI 2：
  ```json
  {
    "name": "Kasane Teto AI 2",
    "language": "japanese",
    "languageOverride": "",
    "backendType": "SVR3",
    "version": "201"
  }
  ```
- 伴奏/参考音频轨中 `mainRef.isInstrumental = true`，`database.version = "-2"`。
- `mainGroup` 包含 9 条标准自动化参数曲线（`parameters`）：
  - `pitchDelta`（音高偏移，单位分音 cents）
  - `vibratoEnv`（颤音包络，默认 1.0）
  - `loudness`（响度，dB）
  - `tension`（张力，-1.0 ~ 1.0）
  - `breathiness`（气声，-1.0 ~ 1.0）
  - `voicing`（发声度，0.0 ~ 1.0）
  - `gender`（性别因子，-1.0 ~ 1.0）
  - `toneShift`（音色偏移，cents）
  - `mouthOpening`（**SV2 新增**：开口度，-1.0 ~ 1.0）
- 每条参数曲线格式为 `{"mode": "cubic", "points": [blick0, val0, blick1, val1, ...]}`（偶下标为 blick 时间，奇下标为浮点值）。
- `mainGroup` 还包含 `vocalModes`（对象字典）、`pitchControls`（SV2 智能音高控制点/曲线数组）、`notes`（音符数组）与 `musicalScale`。

### 音符（`notes[]`）字段（v203）
```json
{
  "uuid": "1c4abe2b19994eb6",
  "musicalType": "singing",
  "lyrics": "la",
  "phonemes": "",
  "accent": "",
  "onset": 0,
  "duration": 705600000,
  "pitch": 60,
  "detune": 0,
  "attributes": {
    "muted": false,
    "evenSyllableDuration": true
  },
  "takes": {
    "activeTakeId": 0,
    "takes": [
      { "id": 0, "seedDuration": 0, "seedPitch": 0, "seedTimbre": 0, "liked": false }
    ]
  }
}
```
- 换气音符：`lyrics` 设为 `"br"`；连音延音音符：`lyrics` 设为 `"-"`；同音延续拆分：`lyrics` 设为 `"+"`。
- 说唱模式：`musicalType` 可设为 `"rap"`（若声库支持）。

---

## 3. SV2 Pro 脚本插件 API 要点（JavaScript ES5.1 / Lua 5.4）

- **JS 运行时**：Duktape（**严格 ES5.1 语法**：使用 `var` 和 `function(){}`，**严禁** `let`/`const`/箭头函数/模板字符串/解构赋值，否则在 SV2 中加载失败）。
- **必需导出函数**：
  - `getClientInfo()`：返回 `{ name, author, versionNumber, minEditorVersion, category }`（`category` 可将脚本归入菜单分组，如 `"PlayGround"`）。
  - `getTranslations(langCode)`：可选，提供 `zh-cn` / `ja-jp` 本地化。
  - `main()`：入口逻辑，结束后**必须**调用 `SV.finish()`。
- **常用全局与对象方法**：
  - 常量：`SV.QUARTER`（`705600000`）
  - 选中上下文：`var editor = SV.getMainEditor(); var scope = editor.getCurrentGroup(); var group = scope.getTarget(); var notes = editor.getSelection().getSelectedNotes();`
  - 音符读写：`note.getOnset()`, `note.setOnset(b)`, `note.getDuration()`, `note.setDuration(d)`, `note.getEnd()`, `note.getPitch()`, `note.setPitch(p)`, `note.getLyrics()`, `note.setLyrics(s)`, `note.getAttributes()`, `note.setAttributes(obj)`
  - 参数读写：`var am = group.getParameter("loudness"); am.add(blick, val); am.remove(bStart, bEnd); am.get(blick);`
  - 新建音符/轨道：`SV.create("Note")`, `SV.create("Track")`, `group.addNote(note)`
  - 交互表单：`SV.showCustomDialog(form)`（支持 `Slider`、`ComboBox`、`CheckBox`、`TextBox`、`TextArea`）与 `SV.showMessageBox(title, msg)`。
- **SV 2.1.0–2.1.2+ 官方核验新增 API**（参见 `https://resource.dreamtonics.com/scripting/index.html`）：
  - **自定义侧边栏面板（SV 2.1.2+）**：`getClientInfo()` 中设 `"type": "SidePanelSection"` 与 `"minEditorVersion": 131330`（注意：`getClientInfo().name` **必须仅包含 ASCII 字符**，禁止包 `SV.T()` 返回中文；界面中文显示写在 `getSidePanelSectionState().title` 与控件 `text` 中），实现 `getSidePanelSectionState()` 与 `registerSelectionCallback()` 构建常驻交互面板。
  - **音高控制对象（SV 2.1.0+）**：`PitchControlPoint` / `PitchControlCurve`（`SV.create(...)`、`NoteGroup#addPitchControl` / `getPitchControl` / `removePitchControl`），取代 SV1 手动模式。
  - **Vocal Mode 与音素级控制（SV 2.1.1+）**：`NoteGroupReference#getVoice()` 暴露 `vocalModeParams`（`pitch`/`timbre`/`pronunciation`，`0–150`），`Automation` 支持 `vocalMode_<Name>`；`Note#getAttributes()` 新增 `expValueX`/`expValueY` 与音素级 `activity`/`strength`/`leftOffset`/`position`；`RetakeList#generateTake(newDuration, newPitch, newTimbre)` 可编程抽卡。
  - **API 兼容红线**：`mouthOpening` 存在于 `.svp` v203 文件 JSON 中，但**未暴露在公开 SV2 脚本 API**；SV1 时代的 `tF0Left`/`tF0Right`/`dF0Vbr` 等字段在 SV2 中已标记为仅限 v1。
