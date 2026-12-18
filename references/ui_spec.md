# ui_spec · 引擎中立界面参数格式

Step 5 的唯一产物，Step 6 的唯一输入。**任何数值都来自 Pixso 返回值，不从截图目测，不按经验补填。** 引擎侧只做映射，不重新设计。

## 顶层结构

```json
{
  "specVersion": "1.0",
  "screen": "主菜单",
  "engine": "any",
  "canvas": {
    "width": 640,
    "height": 360,
    "exportScale": 2,
    "safeArea": { "top": 0, "right": 0, "bottom": 0, "left": 0 }
  },
  "assets": [
    { "id": "img_title", "path": "assets/title.png", "format": "png", "alpha": true, "slice": null }
  ],
  "nodes": [
    {
      "id": "btn_start",
      "name": "按钮_开始游戏",
      "type": "button",
      "parent": "root",
      "x": 220,
      "y": 176,
      "width": 200,
      "height": 32,
      "anchor": { "h": "center", "v": "center" },
      "fills": [ { "type": "solid", "color": "#2A2F28", "alpha": 1 } ],
      "stroke": { "color": "#8A6A32", "width": 2, "alpha": 1 },
      "radius": 0,
      "text": {
        "value": "开始游戏",
        "fontFamily": "PixelGlyph",
        "fontSize": 13,
        "fontWeight": 700,
        "color": "#E8D8A0",
        "align": "center",
        "lineHeight": 18
      },
      "image": { "assetId": null, "fit": "fill" },
      "visible": true,
      "opacity": 1,
      "zOrder": 5,
      "children": []
    }
  ],
  "interactions": [
    { "source": "btn_start", "trigger": "click", "action": "navigate", "target": "02-冒险模式" }
  ],
  "meta": {
    "sourceFile": "Pixso/像素地牢主菜单",
    "pixsoNodeId": "<节点 GUID>",
    "exportedAt": "<ISO 8601>"
  }
}
```

## 字段规范

| 路径 | 必填 | 类型 | 说明 |
|---|---|---|---|
| `specVersion` | 是 | string | 当前 `1.0`；变更字段语义时递增 |
| `screen` | 是 | string | 界面名，与设计稿文件名一致 |
| `engine` | 是 | string | 填 `any`；引擎适配文档在导入时才写具体名 |
| `canvas.width/height` | 是 | number | 设计稿画布像素尺寸，与 Step 1 确认的规格一致 |
| `canvas.exportScale` | 否 | number | PNG 导出倍率；像素风建议整数倍避免糊边 |
| `canvas.safeArea` | 否 | object | 刘海 / 电视安全区四边像素余量 |
| `assets[].id` | 是 | string | 资源唯一标识，节点通过它引用 |
| `assets[].path` | 是 | string | **本地绝对路径或相对 skill 工作区的路径**；禁止临时下载 URL |
| `assets[].alpha` | 否 | boolean | 是否含透明通道 |
| `assets[].slice` | 否 | object | 九宫格切片 `{left,top,right,bottom}`，按钮 / 面板边框常用 |
| `nodes[].id` | 是 | string | 稳定标识，交互按它引用 |
| `nodes[].name` | 是 | string | 与 Pixso 图层名一致，便于来回核对 |
| `nodes[].type` | 是 | enum | `frame` / `rect` / `ellipse` / `text` / `image` / `button` / `group` |
| `nodes[].parent` | 是 | string | 父节点 id，根节点填 `root` |
| `nodes[].x/y/width/height` | 是 | number | 设计稿像素坐标，原点左上，Y 轴向下 |
| `nodes[].anchor` | 否 | object | 屏幕适配意图：`h` ∈ `left/center/right/stretch`，`v` ∈ `top/center/bottom/stretch`；引擎据此选锚点或布局组件 |
| `nodes[].fills` | 否 | array | 填充；`type` 为 `solid` / `gradient` / `none` |
| `nodes[].fills[].color` | 否 | string | `#RRGGBB`；Pixso 返回 0-1 浮点时按 `round(c*255)` 转十六进制 |
| `nodes[].fills[].alpha` | 否 | number | 0-1，独立于颜色 |
| `nodes[].stroke` | 否 | object | 描边颜色 / 宽度 / 透明度 |
| `nodes[].radius` | 否 | number | 圆角像素；引擎不支持时按文档降级 |
| `nodes[].text` | 否 | object | 仅 text / button 有；见下表 |
| `nodes[].image` | 否 | object | 仅 image / button / frame 有；`assetId` 指向 `assets[]` |
| `nodes[].visible` | 否 | boolean | 默认 true |
| `nodes[].opacity` | 否 | number | 0-1 |
| `nodes[].zOrder` | 否 | number | 同级绘制顺序；引擎无此字段时用父子层级表达 |
| `nodes[].children` | 否 | array | 子节点 id 列表；与 `parent` 二选一保持一致性即可 |
| `interactions[]` | 否 | array | 交互标注，不翻译为引擎事件名，交给适配层决定 |
| `interactions[].trigger` | 是 | enum | `click` / `hover` / `press` / `release` / `key:<Key>` |
| `interactions[].action` | 是 | enum | `navigate` / `openOverlay` / `close` / `changeState` / `playSound` / `custom` |
| `interactions[].target` | 是 | string | 目标界面名 / 节点 id / 自定义标识 |
| `meta.*` | 否 | object | 溯源信息，便于用户回 Pixso 修改后重新导出 |

### text 子对象

| 字段 | 必填 | 说明 |
|---|---|---|
| `value` | 是 | 真实文本，保留换行 |
| `fontFamily` | 否 | Pixso 返回字体名；引擎缺失时按引擎文档的字体回退策略处理 |
| `fontSize` | 否 | 设计稿字号（px） |
| `fontWeight` | 否 | 400 / 700 等数值 |
| `color` | 否 | `#RRGGBB` |
| `align` | 否 | `left` / `center` / `right` |
| `lineHeight` | 否 | 行高像素；引擎用倍率时用 `lineHeight / fontSize` |

## 约束与常见错误

1. **坐标是设计稿空间，不是引擎屏幕空间**。Step 6 按 `canvas.width/height` 与真实视口做缩放；像素风优先整数缩放。
2. **不要把 Pixso 的自动布局直接当引擎布局**。记录成 `anchor` 意图，由适配层映射到 CanvasPanel 锚点 / RectTransform / Godot anchors。
3. **文本必须是真文本节点**。设计稿里用图片画的文字在导出时按 `image` 处理，不要伪造 `text.value`。
4. **图片先落地再引用**。`get_export_image` 返回的临时 URL 必须立即下载，`assets[].path` 指向本地文件。
5. **颜色别丢 alpha**。0-1 浮点转 `#RRGGBB` 时丢弃透明度会让深色半透明面板变成实心黑。
6. **不写引擎专有字段**。如 `anchorMin`、`SpriteRenderer`、`UMG Slot` 等属于适配层产物，不能出现在通用 `ui_spec` 中。
7. **不要重复导出同一节点**。字段缺失表示不适用，按缺省值处理即可。
