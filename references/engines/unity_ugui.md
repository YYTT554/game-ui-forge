# Unity / UGUI 适配文档

> 状态：**配置已写全，但未在本链路实测**。本 skill 的默认与已实测引擎是 UE（见 `ue_umg.md`）；Unity 这里只提供可照抄的配置与映射，工具签名与插件行为**使用前必须现场只读探针确认**，不要向用户声称已验证。

## 完整配置（照抄即可，仍未实测）

1. **Unity 项目**：Unity 2022.3 LTS 或更新，UGUI 内置；用 TextMeshPro 时确认 `com.unity.textmeshpro` 已安装（Package Manager → TextMeshPro → Import Essential Resources）。
2. **编辑器自动化通道**（二选一）：
   - Unity MCP 插件：按插件说明在项目中启用，把 HTTP 端点注册到当前智能体的 MCP 配置。以 WorkBuddy 为例，`~/.workbuddy/mcp.json` 的 `mcpServers` 里增加（端口以插件文档为准，别照抄）：

     ```json
     "unity-mcp": { "url": "http://127.0.0.1:<插件端口>/mcp", "headers": {} }
     ```

     然后在「自定义连接器」里点**信任 + 新开会话**。
   - 无 MCP 时：用项目内 Editor 脚本通道（把生成脚本放到 `Assets/Editor/`，由外部命令或菜单项触发），不依赖端口。
3. **项目设置**：`ProjectSettings/ProjectSettings.asset` 里设默认画布尺寸与 `CanvasScaler` 的 `referenceResolution` 对齐 `ui_spec.canvas`；像素风项目把 `Filter Mode` 设为 Point、关闭抗锯齿。
4. **资源目录**：建议 `Assets/UI/`（Prefab）、`Assets/UI/Textures/`（导入的 PNG）、`Assets/UI/Fonts/`（TMP Font Asset）。
5. **探针顺序**：① `tasklist | grep -i Unity` 确认编辑器与项目已打开；② 用 `curl --noproxy '*'` 探测 MCP 端口（返回 400/200/406 都算活着，000 是没开或被代理）；③ 列工具 → 读当前场景根节点名；④ 建一个临时空 GameObject 试写再删，确认有写权限。**任一步失败就停下引导用户，不硬跑。**

## 环境自检

1. Unity 编辑器打开目标项目，版本建议 2022.3 LTS 或更新（UGUI 内置）。
2. 需要 TextMeshPro 时确认 `com.unity.textmeshpro` 已安装；否则 `text.fontFamily` 回退到内置 Arial。
3. 确认编辑自动化入口可用：Unity MCP 插件（HTTP 端点）或项目内 Editor 脚本执行通道。按 `references/agents/` 对应文档的命名调用。
4. 只读探针先跑一次：列出可用工具 / 确认能读取当前场景层级；实测通过后再写任何资产。建议探针顺序：① 确认编辑器与目标项目都已打开（`tasklist | grep -i Unity`）；② 确认自动化通道在监听（按所用 MCP 插件的默认端口或配置文件，用 `curl --noproxy '*'` 探测）；③ 用工具列表读一次当前场景的根节点名；④ 用一个临时空 GameObject 试写后删除，确认有写权限。**任一步失败就按 `onboarding.md` 的阶段 B 话术引导用户，不硬跑。**

## ui_spec → UGUI 映射

| ui_spec | UGUI 实现 | 要点 |
|---|---|---|
| `canvas` | `Canvas` + `CanvasScaler` + `GraphicRaycaster` | `uiScaleMode = ScaleWithScreenSize`，`referenceResolution = (canvas.width, canvas.height)`；像素风用整数缩放或 `MatchWidthOrHeight` 固定一边 |
| `frame` | `RectTransform` 空对象（可加 `Image` 作背景） | 容器只管布局；有 `fills` 才加 `Image` |
| `rect` / `ellipse` | `Image`（Sprite 为内置 UI 白色贴图） | 用 `Image.color` 上色；椭圆用圆形 sprite 或遮罩，`radius` 不支持时降级为方角 |
| `text` | `TextMeshProUGUI`（优先）或 `Text` | TMP 需要字体资源（TMP Font Asset）；`lineHeight / fontSize` 转 `lineSpacing` 倍率 |
| `image` | `Image` | 贴图导入设置 `Texture Type = Sprite (2D and UI)` 后再赋给 `Image.sprite` |
| `button` | `Button` + 子 `Image` + 子文本 | `Button.targetGraphic` 指向背景图；`ColorBlock` 表达 hover / pressed 状态 |
| `anchor` | `RectTransform.anchorMin/anchorMax` + `pivot` + `anchoredPosition` + `sizeDelta` | `center` → (0.5,0.5)；`stretch` → (0,1) 并把 `sizeDelta` 归零 |
| `zOrder` | `transform.SetSiblingIndex()` | 同级顺序即绘制顺序 |
| `opacity` | `CanvasGroup.alpha` 或 `Graphic.color.a` | 整组淡入淡出用 `CanvasGroup` |
| `interactions[].trigger = click` | `Button.onClick` | Editor 下用 `UnityEventTools.AddPersistentListener` 写持久监听；运行时用 `AddListener` |
| 资产保存 | `PrefabUtility.SaveAsPrefabAsset` | 界面存为 Prefab；场景引用通过 `PrefabUtility.InstantiatePrefab` |

## 建 UI 顺序

1. 建根 `Canvas`（`ScreenSpaceOverlay`）与 `CanvasScaler`，写入 `canvas.referenceResolution`。
2. 按 `ui_spec.nodes` 的 `parent` 关系从根往下建 GameObject，每个都挂 `RectTransform`。
3. 先写 `anchorMin/anchorMax/pivot`，再写 `anchoredPosition/sizeDelta`。**顺序反了会在不同分辨率下错位**。
4. 再加 `Image` / `TextMeshProUGUI` / `Button` 组件，按 `fills`、`stroke`、`text`、`image` 设属性。
5. 图片资源：把 `assets[].path` 的 PNG 导入为 Sprite；`slice` 存在时用 `Sprite.Create` 九宫格或 Sprite Editor 切分。
6. 绑定 `interactions`：控件先标记为可访问（序列化字段 / 公开变量），再写事件监听。
7. 编译（Unity 无独立 UI 编译步骤，但要确认脚本无编译错误）→ `PrefabUtility.SaveAsPrefabAsset` 保存 Prefab → 保存场景。
8. 复核：读层级树确认节点数量与命名；Game 视图截图对照设计稿。

## Editor 脚本片段（示意，按需改）

```csharp
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

// 建一个锚点居中的按钮背景
var go = new GameObject("按钮_开始游戏", typeof(RectTransform), typeof(Image), typeof(Button));
var rt = (RectTransform)go.transform;
rt.SetParent(parent, false);
rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
rt.pivot = new Vector2(0.5f, 0.5f);
rt.sizeDelta = new Vector2(200, 32);
rt.anchoredPosition = new Vector2(0, -4);

var img = go.GetComponent<Image>();
img.color = new Color32(0x2A, 0x2F, 0x28, 0xFF);
go.GetComponent<Button>().targetGraphic = img;

PrefabUtility.SaveAsPrefabAsset(go, "Assets/UI/MainMenu.prefab");
```

## 常见坑

- **属性写入静默失败**：不同 Unity 版本组件字段不同；先反射列出字段 / 用脚本读一遍再写。不要把 UE 的"属性三步法"函数名照搬。
- **贴图没显示**：PNG 没设成 Sprite 类型，或引用的是导入前的路径。
- **按钮点不到**：缺 `GraphicRaycaster`，或被全屏透明 `Image` 盖住（把纯装饰节点的 `raycastTarget = false`）。
- **像素风糊边**：`Texture.filterMode = Point`，`CanvasScaler` 用整数缩放，关闭多采样抗锯齿。
- **TMP 文字变紫/不显示**：没指定 TMP Font Asset，回退资源缺失。
- **保存遗漏**：只改了场景没存 Prefab，或只存 Prefab 没保存场景，重开后改动丢失。
- **不要把 Flex / Grid 直觉带进来**：UGUI 只有 RectTransform 锚点与布局组件，没有 CSS 布局模型。
