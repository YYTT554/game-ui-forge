# 变更记录

## 1.4.0（2026-12-10）

完成一次 Pixso → ui_spec → UE/UMG 全链路实测，并把现场结论回填进引擎文档：

- 实测通过：Pixso 节点 `2:631` → `ui_spec`（35 节点 / 7 资源 / 4 交互，`validate_spec` 通过）→ `WBP_DungeonMenu_FromPixso`（35 控件）→ 7 张 Texture2D → 4 个 `OnClicked` 绑定 → `CompileWidgetBlueprint` → `save_assets` → 设计器视觉复核（贴图、拱门、火把、石阶、装饰全部显示）。
- `references/engines/ue_umg.md` 新增「实测补充（UE 5.8）」：`TextureTools.import_file` 确切参数、`set_properties` 对嵌套结构支持部分字段 merge、Slate 颜色与字号写法、`CanvasPanelSlot.offsets` 语义、`BindToEventProperty` 参数、完整对象路径要求、`ProgrammaticToolset` 沙箱限制、编辑器截图留档做法。
- **新增高频坑**：反射写入 Brush 后 UImage 显示白块 / 用户反馈「没有贴图」，但 `get_properties` 读回引用全对、`get_size` 也证明贴图有效——根因是未 `CompileWidgetBlueprint` + 未 `save_assets`（须把贴图与 WBP 一起保存）+ 未重开设计器，Slate 预览仍是旧缓存。附修复顺序与复核清单。
- 标注残留项：UE 5.8 引擎无内置 CJK 字体，中文靠 Slate fallback 显示，打包前需自备中文字体；`BindToEventProperty` 只创建事件入口，导航/弹窗逻辑仍需蓝图连线。
- Unity / Godot 仍为「配置已写全，未实测」，状态不变。

## 1.3.0（2026-12-10）

明确 skill 的通用性与引擎默认项：

- 新增 `references/cross_genre.md`：固定链路 vs 按项目替换槽位、四类游戏（射击/RPG/竞速/解谜）style_brief 示例、生图脚本三种适配方式、常见误解纠正。
- `references/examples/dungeon_menu.md` 顶部加醒目声明：仅像素地牢测试样本，不是模板，只抄步骤结构不抄参数。
- `scripts/generate_mockup.py` 泛化：新增 `--html`（复用自写任意风格 HTML，脚本只留档+截图）与 `--css`（外部 CSS 原样替换内置样式）；非像素游戏不再受内置模板限制。
- **引擎定为 UE / UMG 默认且唯一已实测**：`engines/_index.md`、SKILL.md description / Step 0 / Step 1 / Resources、INSTALL.md 全部标注。
- Unity / Godot 配置写全（mcp.json 条目、project.godot / Unity 项目设置、资源目录、EditorScript 与 MCP 两种通道、四步只读探针），但两文档与索引均明确标注**未实测**；未做任何引擎实测。

## 1.2.0（2026-12-10）

补齐 skill 完整度评审的 P0 + P2（引擎侧按要求未动）：

- 新增 `scripts/check_install.py`：一键检查目录层级、17 个必需文件、frontmatter，`--ports` 连端口一起查；Step 0 接线。
- 新增 `scripts/validate_spec.py` + `references/ui_spec.schema.json`：ui_spec 结构与引用校验（纯标准库）；Step 5 产出后必跑，Done when 同步。
- 新增 `scripts/generate_mockup.py`：像素风设计稿生成脚本，输出 HTML + 2x PNG，已实测通过；Step 2 接线。
- 新增 `references/examples/dungeon_menu.md`：端到端 worked example，覆盖需求 → style_brief → 生图 → Pixso 复刻 → ui_spec（引擎段略过）。
- 新增示例资产 `assets/example_ui_spec.json`、`assets/example_pixso_rebuild.js`。
- 新增 `LICENSE`（MIT）与 `CONTRIBUTING.md`（报问题 / 贡献引擎与智能体适配规范）。
- `scripts/pixso_local.py` 的地址改为读环境变量 `PIXSO_MCP_URL`，默认仍是 3667。
- 引擎侧未改：Unity 仍为未实测草案，UE / Godot 文档不动。

## 1.1.0（2026-12-10）

按 skill 完整度评审的 P1 清单改进：

- 增加 `version` 版本标记与 `CHANGELOG.md`，分发时可确认拿到哪一版。
- `description` 增加负面触发条件：纯图标绘制、单张图调色、非 UI 任务不要触发本 skill。
- 闸门增加降级策略：智能体无原生提问工具时退化为文字「回复 是 / 否」，未收到明确的"是"一律停。
- 每个 Step 增加 `Done when` 完成标准，明确每步做完后必须满足的条件。
- Unity 文档强化现场探针步骤；本机无 Unity 环境，**未实测**，状态保持"适配草案"。

## 1.0.0（基线）

- 三层结构定稿：通用核心（`SKILL.md` + `ui_spec.md`）、引擎适配（`engines/`）、智能体适配（`agents/`）。
- 六阶段链路 + 两道弹窗二选一闸门（是否进入 Pixso 重建 / 是否进入引擎建 UI）。
- `INSTALL.md` 安装引导 + onboarding 阶段 0 安装自检。
- UE / UMG 已实测；Unity / UGUI、Godot / Control 为适配草案。
