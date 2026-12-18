# Worked example · 像素地牢主菜单（仅测试样本）

> ⚠️ **本文件只是一次验证链路用的测试样本，不是模板。**
> 里面的游戏类型、标题「深渊地牢」、色板、`640×360`、4 个按钮、`<你的项目目录>/像素地牢UI` 路径，**全部只属于这一个像素地牢项目**。
> 做其他游戏时不要照抄这些值，只需照抄**步骤结构与工具用法**；各槽位怎么替换见 `references/cross_genre.md`。

这是一次完整走通的样例，从一句话需求到可编辑分层 Pixso 稿与 `ui_spec`。**引擎建 UI 阶段按本次要求不展开**，到哪一步用什么工具都写清楚，弱智能体照抄即可。

## 0. 用户输入

> 我要做一个像素 2D 闯关的游戏，暗黑地牢像素风，只做主菜单。

## 1. Step 1 · style_brief

```text
游戏类型：像素 2D 横版闯关
风格关键词：暗黑地牢像素 / 16-bit / 冷暗石墙 + 暖橙火把
色板：#0A0910 底 / #24212E 石 / #D4AF37 金 / #E8792B 火
字体气质：等宽像素字体，标题大字距
场景母题：石砖墙、铁栅拱门、双火把、地面石阶
UI 清单：主菜单（标题 + 副标题 + 4 个按钮 + 底部操作提示）
目标引擎：UE（本次示例只走到 Pixso 与 ui_spec）
画布：640×360，2 倍导出 1280×720，整数缩放
```

## 2. Step 2 · 生成设计稿 + 闸门 A

1. 检索参考：像素 UI 需严格整数网格、9-slice 面板、像素字体、整数倍缩放；参考多套 16-bit UI kit。结论写回 style_brief 的"参考结论"。
2. 生成设计稿（本次实测命令）：

   ```bash
   python scripts/generate_mockup.py \
     --title "深渊地牢" --subtitle "ABYSS DUNGEON" \
     --buttons 开始游戏 继续游戏 设置 退出 \
     --width 640 --height 360 \
     --out "<你的项目目录>/像素地牢UI" --name "01-主菜单"
   ```

   产出 `01-主菜单.html` + `01-主菜单.png`（1280×720）。
3. **弹窗闸门 A**：「是否进入 Pixso 重建？」用户答"是" → 稿子本地留档，进入 Step 3。实测中用户在此处答"是"。

> Done when：设计稿已留档、用户回复"是"、未发生任何 Pixso 写操作。

## 3. Step 3 · Pixso 分层复刻（关键）

**踩过的坑**：第一版用 `code_to_design` 自动转换 HTML，生成 57 个节点但 CSS 纹理丢失、骷髅钥匙退化成方块，用户反馈"不是多个图层，不可编辑，只是一张图片"。**正确做法是用 Plugin API 手工复刻。**

1. 连本地 MCP（远程工具名被内置连接器占用时走 `scripts/pixso_local.py` 直连）。
2. 脚本写到工作目录下的 `_pixso_full.js`，用 `eval_script` 执行（不要内联 shell，引号会被吃掉）。
3. 核心写法见 `assets/example_pixso_rebuild.js`：`createFrame` / `createRectangle` / `createText` / `createEllipse`，`resize` 定位，`fills = solid(color)` 上色，`appendChild` 挂树。
4. 实测结果：**586 个独立可编辑节点、21 个顶层命名图层**（石砖墙 / 拱门 / 双火把 / 地面 / 标题 / 副标题 / 4 按钮 / 骷髅 / 钥匙 / 底部信息），文字是真 `TEXT` 节点。
5. 复核：`get_node_dsl` 确认节点类型不是单张 IMAGE，`get_screenshot` 确认纹理与图标正常。

> Done when：可编辑 FRAME/RECT/TEXT 树 + 命名图层 + 视觉复核通过。

## 4. Step 4 · 闸门 B

用户在 Pixso 里直接改图层、文案、配色，改完后弹「是否进入引擎建 UI？」。实测中此闸门**仍待用户确认**，因此本次未进入引擎阶段。

> Done when：用户改完并明确回复"是"。

## 5. Step 5 · 从 Pixso 提取 ui_spec

1. `get_design_context`（传 `nodeId`）拿参考代码与截图。
2. `get_export_image` 导出图标，临时 URL 立即下载到本地。
3. 汇总成引擎中立 `ui_spec`。完整可校验样例见 `assets/example_ui_spec.json`，字段规范见 `references/ui_spec.md`，schema 见 `references/ui_spec.schema.json`。
4. 颜色换算：Pixso 返回的 0-1 浮点按 `round(c*255)` 转 `#RRGGBB`，alpha 单独保留。
5. 生成后跑校验：

   ```bash
   python scripts/validate_spec.py assets/example_ui_spec.json \
     --schema references/ui_spec.schema.json
   ```

   通过输出：`[通过] ui_spec 结构合法：4 节点、2 资源、1 交互。`

> Done when：JSON 落盘、七项字段齐全、无临时 URL、校验器通过。

## 6. Step 6 · 引擎阶段（本次略过）

按 `references/engines/` 下对应引擎文档执行。UE / UMG 已实测的完整调用顺序见 `engines/ue_umg.md`；Unity / Godot 为适配草案。

## 复用的关键判断

| 场景 | 做法 |
|---|---|
| Pixso 稿像一张图、不可编辑 | 不要用 `code_to_design`，改 Plugin API 手工复刻 |
| 写入脚本报 `Invalid input` | 无颜色时 `fills = []`，不要传 `solid(undefined)` |
| `eval_script` 报 `ReferenceError: html is not defined` | 引号被 shell 吃掉，脚本写 `.js` 文件再执行 |
| 写入超时 | 超时不等于失败，先查画布再决定是否重试 |
| 本地服务 curl 返回 000 | HTTP_PROXY 代理了 127.0.0.1，用 `--noproxy '*'` |
