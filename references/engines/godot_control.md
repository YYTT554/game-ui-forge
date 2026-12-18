# Godot / Control 适配文档

> 状态：**配置已写全，但未在本链路实测**。本 skill 的默认与已实测引擎是 UE（见 `ue_umg.md`）；Godot 这里只提供可照抄的配置与映射，工具签名与插件行为**调用前必须现场只读探针确认**，不要向用户声称已验证。

## 完整配置（照抄即可，仍未实测）

1. **Godot 项目**：Godot 4.x（本映射基于 4.x 的 `Control` / `anchors_preset` / `Theme` 体系；3.x 不适用）。
2. **项目设置**（`project.godot`）：

   ```ini
   [display]
   window/size/viewport_width=1280
   window/size/viewport_height=720
   window/stretch/mode="canvas_items"
   window/stretch/aspect="keep"

   [rendering]
   textures/canvas_textures/default_texture_filter=0
   ```

   数值改成 `ui_spec.canvas.width/height`；`default_texture_filter=0`（Nearest）用于像素风保持锐利。
3. **编辑器自动化通道**（二选一）：
   - MCP 插件：按插件说明启用后，把 HTTP 端点注册到当前智能体的 MCP 配置。以 WorkBuddy 为例，`~/.workbuddy/mcp.json` 的 `mcpServers` 里增加（端口以插件文档为准）：

     ```json
     "godot-mcp": { "url": "http://127.0.0.1:<插件端口>/mcp", "headers": {} }
     ```

     然后点**信任 + 新开会话**。
   - 无 MCP 时：生成一个 `@tool extends EditorScript` 脚本放到项目里，用编辑器菜单或命令行执行，直接产出 `.tscn`。这是最不依赖插件的做法。
4. **资源目录**：建议 `res://ui/`（场景）、`res://ui/textures/`（PNG）、`res://ui/fonts/`（`.ttf`/`.otf`）、`res://ui/theme.tres`（Theme）。所有引用用 `res://` 相对路径。
5. **探针顺序**：① 确认 Godot 编辑器打开目标项目；② 若用 MCP，`curl --noproxy '*'` 探测端口；③ 读当前场景根节点名；④ 建临时节点试写再删，确认写权限。任一失败按 `onboarding.md` 阶段 B 引导，不硬跑。

## 环境自检

1. Godot 4.x 编辑器打开目标项目（本映射按 4.x 的 `Control` / `anchors_preset` / `theme` 体系写）。
2. 确认有编辑器自动化入口：MCP 插件、`@tool` EditorScript 执行通道，或直接生成 `.tscn` 后让编辑器重新加载。
3. 确认字体资源（`.ttf` / `.otf` / `.fon`）已导入；缺失时按引擎默认字体回退并记录。
4. 只读探针先跑一次：确认能读取当前场景节点树，再写入。

## ui_spec → Godot 映射

| ui_spec | Godot 实现 | 要点 |
|---|---|---|
| `canvas` | 根 `Control`（`anchors_preset = 15` 铺满） | 在 `ProjectSettings.display.window` 设基准分辨率；`content_scale_mode` 对应缩放策略 |
| `frame` | `PanelContainer` / `Control` | 无 `fills` 用 `Control`，有背景用 `Panel` + `StyleBoxFlat` |
| `rect` / `ellipse` | `ColorRect` / `TextureRect` | `ColorRect.color` 上色；圆角用 `StyleBoxFlat.corner_radius` 或九宫格贴图 |
| `text` | `Label` / `RichTextLabel` | `theme_override_fonts/font`、`theme_override_font_sizes/font_size`；行高用 `theme_override_constants/line_spacing` |
| `image` | `TextureRect` | PNG 导入后为 `CompressedTexture2D`；`expand_mode`、`stretch_mode` 对应 `image.fit` |
| `button` | `Button`（可含子 `Label` / `TextureRect`） | 背景走 `Theme` 的 `StyleBox`（normal / hover / pressed） |
| `anchor` | `anchors_preset` + `offset_left/top/right/bottom` | `center` → preset 8；`stretch` → preset 15；绝对坐标用 preset 0 |
| `zOrder` | 同级节点顺序 / `CanvasItem.z_index` | 优先用节点顺序；跨层才用 `z_index` |
| `opacity` | `CanvasItem.modulate.a` | 整组淡入淡出用父节点 modulate |
| `interactions[].trigger = click` | `Button.pressed` 信号 | `button.connect("pressed", Callable(target, "method"))` |
| 资产保存 | `ResourceSaver.save(packed_scene, path)` | 界面存为 `.tscn` 场景；编辑器自动化时用 `EditorInterface` 打开复核 |

## 建 UI 顺序

1. 建根 `Control` 并设铺满锚点，配置项目窗口基准分辨率与缩放模式。
2. 按 `parent` 关系从根往下建节点；每个节点先设 `anchors_preset` 与 offset，再设尺寸位置。
3. 加 `ColorRect` / `TextureRect` / `Label` / `Button`，按 `fills`、`text`、`image` 写属性。
4. 样式统一写到 `Theme` 资源（字体、StyleBox、颜色），避免逐节点硬编码。
5. 图片资源：用 `load(path)` 加载导入后的纹理，赋给 `TextureRect.texture` 或 StyleBox 的 `texture`。
6. 连接信号：按 `ui_spec.interactions` 写 `connect`，目标方法存在才连。
7. `ResourceSaver.save` 保存 `.tscn`；复核：读节点树确认数量与命名，编辑器视口截图对照设计稿。

## EditorScript 片段（示意，按需改）

```gdscript
@tool
extends EditorScript

func _run() -> void:
    var root := Control.new()
    root.name = "主菜单"
    root.set_anchors_preset(Control.PRESET_FULL_RECT)

    var btn := Button.new()
    btn.name = "按钮_开始游戏"
    btn.set_anchors_preset(Control.PRESET_CENTER)
    btn.offset_left = -100
    btn.offset_top = -16
    btn.offset_right = 100
    btn.offset_bottom = 16
    btn.text = "开始游戏"
    root.add_child(btn)
    btn.owner = root

    var scene := PackedScene.new()
    scene.pack(root)
    ResourceSaver.save(scene, "res://ui/main_menu.tscn")
```

## 常见坑

- **节点不显示**：新建节点没设 `owner`，`PackedScene.pack()` 不会包含它。
- **锚点与 offset 冲突**：先设 preset 再算 offset；先写坐标后改 preset 会跳位。
- **文字模糊**：像素风需关闭字体抗锯齿、用整数缩放，并检查 `content_scale_mode`。
- **按钮没反应**：缺 `mouse_filter` 设置，或被全屏 `Control` 遮挡（装饰层设 `mouse_filter = 2` 忽略）。
- **贴图路径失效**：用 `res://` 相对路径，别把导出临时 URL 或绝对路径写进场景。
- **样式散落**：颜色直接写进每个节点的 `modulate` 会导致改风格要全改；统一收进 `Theme`。
- **保存遗漏**：只改内存节点没 `ResourceSaver.save`，重开场景丢失。
