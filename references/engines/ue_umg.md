# UE MCP / UMG 参考

## 工具发现机制

UE MCP 不直接暴露所有工具，走三段式：

1. `list_toolsets` 列出工具集（无参数）。
2. `describe_toolset({toolset_name})` 查看该集合的工具名、描述与输入 schema。
3. `call_tool({toolset_name, tool_name, arguments})` 实际调用；省略 `toolset_name` 则调用顶层工具。

常用 toolset：

- `UMGToolSet.UMGToolSet`：控件蓝图创建与树操作
- `editor_toolset.toolsets.object.ObjectTools`：对象属性读写
- `editor_toolset.toolsets.asset.AssetTools`：资产创建/保存/导入
- `editor_toolset.toolsets.texture.TextureTools`：贴图资产
- `editor_toolset.toolsets.blueprint.BlueprintTools`：蓝图表操作
- `SlateInspectorToolset.SlateInspectorToolset`：编辑器 UI 自动化与截图（视觉复核）

## UMG 强制工作流

### 属性三步法（不可跳过）

对 `UMGToolSet` 返回的每个控件和 slot：

1. `ObjectTools.list_properties(instance)` 发现该类的确切属性名。
2. `ObjectTools.get_properties(instance, [names])` 读当前值。
3. `ObjectTools.set_properties(instance, values)` 写入，其中 `values` 是 JSON 格式字符串（如 `'{"Slot":{"Anchors":{...}}}'`）。

三个调用的第一个参数名都是 `instance`，传 UMG 工具返回的 `{"refPath": "..."}` 指针。属性名因控件类而异（填充、对齐、锚点等各不相同），猜测会导致 `set_properties` 静默失败或写错属性。

### 建树顺序

1. `ListWidgetClasses(filter)` 查可用控件类，确认 panel / 非 panel 及类路径。
2. `CreateWidgetBlueprint(folderPath, assetName, parentClass)` 建 WBP。
3. `AddWidget(widgetBlueprint, widgetClass, widgetDisplayName, parentWidget, childIndex)` 从根向下建树；`parentWidget` 为 null 时成为根或空树首节点。
4. `MoveWidget` 调顺序；命名槽控件用 `GetNamedSlots` + `SetNamedSlotContent`。
5. `ToggleWidgetAsVariable` 把需要绑定事件的控件公开为蓝图变量。
6. `BindToEventProperty(widgetBlueprint, propertyName, eventName, propertyClass)` 绑定事件（如 Button 的 `OnClicked`），前提：属性存在于蓝图中，且 `propertyClass` 是声明该委托的控件类。
7. `CompileWidgetBlueprint` 编译；失败时读错误详情（缺失 BindWidget、类型不匹配、图表错误）。
8. `AssetTools.save_assets`（参数 `asset_paths` 数组）保存。

### 图片与文本

- 图片：先用 `TextureTools` / `AssetTools` 把 Pixso 导出的 PNG 导入为 Texture2D，再设给 `UImage` 的 brush。
- 文本：`UTextBlock`，设置 Text / Font / Size / Color / Justification / AutoWrapText 等，属性名仍以 `list_properties` 为准。
- 所有颜色、字号、间距取自 Pixso `ui_spec`，不要从截图目测。

### 复核

- `GetWidgets`：按深度优先拿完整控件树与指针。
- `GetWidgetDescription`：可读树状属性转储，每行带 `[N]` 索引，对应 `Widgets[N]`。
- `GetWidgetTreeDepth`、`GetNamedSlots`：结构与命名槽校验。
- `SlateInspectorToolset`：编辑器内截图做视觉复核。

## 返回指针约定

UObject 指针由 ToolsetRegistry 序列化为 `{"refPath": "..."}`。把返回的控件 / slot / 父指针直接传给 `ObjectTools` 或回到 UMG 工具集，不要手工拼路径字符串。

## 常见坑

- 漏做 `list_properties` → 属性写入静默失败。
- 编译前未设置全部必需属性 → `CompileWidgetBlueprint` 返回 false 并给出错误详情。
- 编译后忘记 `AssetTools.save_assets` → 编辑器关闭后改动丢失。
- `set_properties` 的 `values` 传成 JS 对象而非 JSON 字符串 → 设置失败。
- 控件未设为蓝图变量就绑定事件 → `BindToEventProperty` 失败。
- 从 Pixso 参考代码照搬 Flex/Grid 概念 → UMG 用 CanvasPanel/HorizontalBox/VerticalBox/Overlay/SizeBox + slot 锚点，需做映射。

## 实测补充（UE 5.8 · 2026-12-10，全链路通过）

一次完整实测：Pixso `2:631` → `ui_spec`（35 节点 / 7 资源 / 4 交互）→ `WBP_DungeonMenu_FromPixso`（35 控件）→ 7 张 Texture2D → 编译保存 → 设计器视觉复核通过。以下均为现场验证过的确切调用，不要凭猜测改。

### 贴图导入与属性写入

- 导入工具是 `editor_toolset.toolsets.texture.TextureTools.import_file`，参数 `folder_path` / `asset_name` / `source_file`（**绝对路径**），返回 Texture2D 的 `{"refPath": "..."}` 数组。用 `TextureTools.get_size(texture)` 验证贴图真实像素尺寸。
- `set_properties` 对嵌套结构（`brush` / `widgetStyle` / `font` / `layoutData`）是**部分字段 merge**：只传要改的字段，其余保留默认。实测 64 次写入 0 失败，不必拼完整结构体。
- UImage 设置示例：

```json
{"brush": {
  "resourceObject": {"refPath": "/Game/UI/Textures/T_Dungeon_01_Wall.T_Dungeon_01_Wall"},
  "drawAs": "Image",
  "imageType": "FullColor",
  "imageSize": {"x": 640, "y": 360},
  "tintColor": {"specifiedColor": {"r":1,"g":1,"b":1,"a":1}, "colorUseRule": "UseColor_Specified"}
}}
```

- 颜色：`FLinearColor` 直接写 `hex/255`（`#D4AF37` → `0.831/0.686/0.216/1`），与设计稿色值一一对应；Slate 颜色成员必须带 `specifiedColor` + `colorUseRule: "UseColor_Specified"`，否则不生效。Border 用 `brushColor`，TextBlock 用 `colorAndOpacity` + `font.size`，Button 用 `widgetStyle.normal|hovered|pressed.tintColor`。

### CanvasPanelSlot 布局

点锚点（`anchors.minimum == maximum == {0,0}`）下，`offsets.left/top` 是**位置**，`offsets.right/bottom` 是**宽高**（不是右/下边距）：

```json
{"layoutData": {
   "offsets": {"left": 56, "top": 0, "right": 640, "bottom": 360},
   "anchors": {"minimum": {"x":0,"y":0}, "maximum": {"x":0,"y":0}},
   "alignment": {"x":0,"y":0}},
 "bAutoSize": false, "zOrder": 0}
```

slot 的 refPath 不要手写编号，从 `GetWidgets` 每个 widget 的 `slot` 字段读取。

### ★ 高频坑：贴图「没显示」其实是没编译保存

现象：设计器里 UImage 全是白块、文字与边框正常、右下角显示「N 未保存」；但 `get_properties` 读回 `brush.resourceObject` 全部正确、`get_size` 也证明贴图有效。标题字号、x 偏移等本轮改动同时没生效，是同一原因的旁证。

原因：反射写 `Brush` / 布局 / 字号**不会自动同步到已构建的 Slate 预览**，设计器仍显示编译前的旧缓存。

修复顺序（缺一不可）：

1. `BindToEventProperty`（如需绑定事件）。
2. `CompileWidgetBlueprint` → 返回 True；这一步重建 widget 树并把 Brush 同步到 Slate。
3. `AssetTools.save_assets`，`asset_paths` **必须同时包含所有新贴图 + WBP**（本例 8 个），否则贴图资产仍是 dirty。
4. `EditorToolset.EditorAppToolset.OpenEditorForAsset` 重新打开 WBP（或关掉 tab 重开）。
5. 复核：`AssetTools.is_dirty` 全部 false；`CaptureEditorImage` 截图确认贴图出现（本例保存后深色石砖墙 / 拱门 / 双火把 / 石阶 / 骷髅与钥匙全部显示）。

### 事件绑定

```json
{"widgetBlueprint": {"refPath": "/Game/UI/Widgets/WBP_X.WBP_X"},
 "eventName": "OnClicked",
 "propertyName": "13_按钮_开始游戏",
 "propertyClass": {"refPath": "/Script/UMG.Button"}}
```

`propertyName` 用控件名，控件须 `bIsVariable=true`（建树时用 `ToggleWidgetAsVariable`）。绑定只创建空的事件处理器入口，跳转 / 开弹窗的具体逻辑仍需在蓝图图表里连线。

### 对象路径与批量编排

- `GetWidgets` / `CompileWidgetBlueprint` 的 `widgetBlueprint` 必须是**完整对象路径** `/Game/UI/Widgets/WBP_X.WBP_X`；只给包路径 `/Game/UI/Widgets/WBP_X` 会报 `not a valid object path`。
- `ProgrammaticToolset.execute_tool_script` 可把几十次调用压成一次：先调一次 `get_execution_environment`；脚本定义 `run()` 返回 dict；用 `execute_tool(tool_name, json_input)`，第二个参数是 **JSON 字符串**。
- 沙箱 dict 是 `_StrictDict`，**不支持 `.get(key, default)`**，用 `key in d` + `d[key]`；只允许 import `json / math / time / copy / re / datetime`。
- 大批量节点表直接写 Python 列表字面量，别在脚本里 `json.loads` 二次解析（多层转义会破坏引号与 `null`）。

### 视觉复核与中文字体

- `EditorAppToolset.CaptureEditorImage` 返回 `{mimeType, data(base64)}`。要留档到本机，用 `AssetTools.write_file` 写**绝对路径**到 `<Project>/Saved/`（相对路径会被解析到引擎目录而被拒）；扩展名白名单仅 `.csv/.html/.json/.md/.py/.txt`，可用 `.txt` 存 base64 再本地解码、缩到 ≤1280px 查看。
- UE 5.8 引擎只内置 Roboto，`find_assets` 搜 Noto / CJK / SourceHan 均为空。中文靠 Slate 字体回退能显示，但**打包前必须自备中文字体**（FontFace + Font），否则目标机器可能变方框。
