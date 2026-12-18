---
name: game-ui-forge
description: 游戏 UI 全流程通用链路 skill：明确游戏类型/风格/场景元素 → 检索同类参考 → 生成设计稿 → 弹出「是否进入 Pixso 重建？」只需回答是/否（答是才进 Pixso，答否不写入）→ 在 Pixso 用 Plugin API 复刻成可编辑分层图层 → 弹出「是否进入引擎建 UI？」同样是/否 → 读取分层参数生成引擎中立 ui_spec → 按目标引擎适配文档在 UE / Unity / Godot 等引擎建出 UI。两道闸门都用弹窗二选一，缺一不可；核心骨架与引擎无关，引擎差异集中在 references/engines/，智能体差异集中在 references/agents/。当用户要求制作游戏 UI、把设计稿落地到游戏引擎、从 Pixso 生成引擎 UI，或描述"生图→确认→Pixso 重建分层→确认→引擎建 UI"链路时使用。新手装上不会用时，先做 Step 0 环境自检并渐进引导下载、创建、连接、信任，不硬跑不抛原始错误。适用于任何游戏类型（射击 / RPG / 竞速 / 解谜 / 生存等），游戏特定槽位按类型替换，详见 `references/cross_genre.md`；**默认引擎是 UE / UMG（唯一已实测）**，Unity 与 Godot 配置已写全但未实测，引擎特定步骤读 `references/engines/` 对应文档。包内 `references/examples/dungeon_menu.md` 只是一次像素地牢测试样本，不是模板。**不要在以下场景使用**：只画单个图标 / 单个按钮、给现成图片调色或去背景、写玩法数值或剧情文本、做 3D 模型或音效、非 UI 的通用编程问题——这些没有设计稿→Pixso→引擎的完整链路。
version: 1.4.0
agent_created: true
---

# Game UI Workflow · 通用核心

## Overview

把游戏 UI 从一句风格描述，走到目标引擎里可运行的界面。**用户定稿的完整链路（含两道闸门）**：

```
生图 → 弹「是否进入 Pixso 重建？」(是/否) → Pixso 分层复刻 → 弹「是否进入引擎建 UI？」(是/否) → 读取参数生成 ui_spec → 目标引擎建出 UI
```

本 skill 分三层，**改引擎不改核心，换智能体不改链路**：

| 层 | 位置 | 内容 |
|---|---|---|
| 通用核心 | `SKILL.md` + `references/ui_spec.md` | 六阶段链路、两道强制闸门、引擎中立参数格式；对任何引擎/智能体都一样 |
| 引擎适配 | `references/engines/*.md` | 每个引擎的环境自检、控件映射、创建/保存/编译/复核、常见坑 |
| 智能体适配 | `references/agents/*.md` | 每个智能体的 skill 加载方式、MCP 配置与工具命名、闸门落地方式 |

对应六个阶段：

1. **生图**：明确类型 / 风格 / 场景元素 + 检索同类参考 → 生成设计稿图。
2. **设计稿确认闸门（闸门 A）**：设计稿生成后弹出一个二选一问题「是否进入 Pixso 重建？」；用户答"是"才进 Pixso，答"否"则停在该阶段或按意见重做。不做逐张长篇判定。
3. **Pixso 重建分层**：把已确认的设计稿在 Pixso 里逐层复刻成可编辑图层（不是贴一张图）。
4. **Pixso 确认闸门（闸门 B）**：用户在 Pixso 里改到满意后，弹出二选一问题「是否进入引擎建 UI？」；答"是"才继续。
5. **读取参数**：从确认后的 Pixso 分层读取图片与文本参数，生成引擎中立 `ui_spec`。
6. **引擎建出 UI**：读目标引擎适配文档，按 `ui_spec` 建控件树、设属性、绑事件、编译/保存、复核。

关键原则：

1. **Pixso 负责设计与数据读取，引擎 MCP / 编辑器工具负责在引擎里建造**。不存在"用引擎 MCP 直接读 Pixso"的通路：读取一律走 Pixso MCP（或本地直连），建造一律走目标引擎的工具链。两者之间只传 `ui_spec`。
2. **两道强制闸门，都用弹窗二选一，不可合并、不可跳过**：
   - **闸门 A（Step 2）**：生成设计稿后用提问工具弹出「是否进入 Pixso 重建？」，只有两个选项"是 / 否"。答"否"或未答 → 禁止执行 Step 3 及任何 Pixso 写操作；不许因为"生成了"就自己批量复刻。
   - **闸门 B（Step 4）**：用户在 Pixso 里改完后弹出「是否进入引擎建 UI？」，同样是/否。答"否"或未答 → 禁止执行 Step 5、Step 6 及任何引擎写操作（建界面资产、加控件、设属性、编译、保存一律不做）。
   - 闸门只能用工具弹窗收集用户的显式选择，不得自行判定"看起来可以了"，也不能把"用户没反对"当默认确认。弹窗用当前智能体原生提问工具（WorkBuddy / Claude Code 的 AskUserQuestion，Codex / Cursor 的对话提问）。
   - **降级策略**：若当前智能体没有原生提问工具，退化为文字提问「是否进入 Pixso 重建？请回复"是"或"否"」「是否进入引擎建 UI？请回复"是"或"否"」。只有用户明确回复"是"才放行；用户沉默、岔开话题、只说"继续看看"等都不算通过，必须重问。不允许用"弹窗工具不可用"当理由跳过闸门。
3. **ui_spec 是唯一交接物**：引擎侧不得凭截图目测数值；所有尺寸、颜色、字号、文本以 Pixso 返回为准。字段缺失视为不适用，不要重复查询同一节点。

## Workflow

### Step 0 · 环境自检与新手引导（最先执行）

Assume nothing. 用户可能是新手，什么都没装。**按用户要走多远渐进检查，缺什么就引导下载 / 创建 / 连接，等用户完成再继续。环境不满足时禁止硬跑工具或直接抛原始错误。**

1. **先确认 skill 本身装对没有**（尤其用户说"不会用 / 装了没反应 / 找不到 skill"时）：跑 `python scripts/check_install.py`（加 `--ports` 可连端口一起查），它会自动检查目录层级、17 个必需文件、frontmatter `name`/`version` 并给出人类可读报告。层级要求：顶层必须是 `game-ui-forge/` 且里面直接有 `SKILL.md`，不能多套一层。完整安装说明见包内 `INSTALL.md`。没装好之前不要开始 Step 1-6。
2. 判断范围：只要设计稿图 → 只需 Step 1-2；要 Pixso 分层 → 加检 Pixso 环境；要引擎界面 → 全检。**闸门 A 永远先于 Pixso 环境检查**——图没确认前不用碰 Pixso。
2. 先确认**目标引擎**与**当前智能体**，读对应两份适配文档。**用户没指定引擎时默认用 UE / UMG**（`engines/ue_umg.md`，唯一已实测）；Unity / Godot 配置文档虽已写全但标注未实测，选它们时必须先跑只读探针，不得声称已验证：
   - 引擎：`references/engines/` 下对应文档；未收录引擎按 `references/engines/_index.md` 的通用映射原则现场生成适配笔记。
   - 智能体：`references/agents/` 下对应文档，确定 MCP 配置位置、工具命名、skill 加载方式。
3. Pixso 环境四项检查（桌面客户端 ≥2.2.0 / 有激活的设计文件 / 本地 MCP 开关 / 智能体侧配置并信任）与引擎环境检查（编辑器与项目 / MCP 插件或编辑器工具链），逐项探测，缺哪项按 `references/onboarding.md` 的分阶段话术引导。引擎专属检查项以引擎适配文档为准。
4. 探测本地服务用 `curl --noproxy '*'`（否则 HTTP_PROXY 会把 127.0.0.1 代理掉返回 000）；更可靠用 `scripts/pixso_local.py list` 握手。
5. 每次因环境缺失停下，必须说清三件事：卡在链路第几步、缺什么、做完什么动作回来继续（给出可复制的网址 / 配置 / 操作）。

完整引导话术（含 skill 安装自检）、报错翻译表、新手最小上手流程见 `references/onboarding.md`；给新手的完整安装步骤见包内 `INSTALL.md`。

> **Done when**：skill 目录结构与文件完整、目标引擎与当前智能体已确定并读了对应两份文档、当前阶段所需环境逐项探测通过（或已明确告知用户缺什么并停下等待）。

### Step 1 · 明确类型、风格、场景元素

从用户描述或已有素材中提取三项，缺失则先问清：

1. **游戏类型**：射击 / RPG / 解谜 / 竞速 / 生存等，决定 UI 品类（HUD、技能栏、结算、货柜等）。
2. **美术风格**：如"墓园废土 + 哥特 + 暗色"，落到具体色板、字体气质、装饰元素。
3. **场景元素**：从用户提供的场景图或描述里抽取可复用的视觉母题（月亮、教堂剪影、雾气、秋叶、扫描线等）。
4. **目标引擎与屏幕规格**：分辨率、安全区、横竖屏；后续画布尺寸与 `ui_spec.canvas` 必须一致。未指定引擎时按 UE / UMG 处理。

**换游戏类型时只换内容、不换链路**：类型 / 风格关键词 / 色板 / 场景母题 / UI 清单 / 画布尺寸全部按项目填，六阶段与两道闸门不变。四类游戏的 style_brief 示例见 `references/cross_genre.md`；不要把测试样本里的像素地牢参数当成模板。

输出一份简短的 `style_brief`（类型 / 风格关键词 / 色板 / 字体 / 场景母题 / 需要的 UI 清单 / 引擎 / 画布尺寸），作为后续所有步骤的约束。模板见 `references/style_brief_template.md`。

> **Done when**：`style_brief` 的类型、风格、场景母题、UI 清单、目标引擎、画布尺寸六项都已填齐，缺失项已向用户问清而非自行假设。

### Step 2 · 生成设计稿 → 弹窗确认是否重建（闸门 A）

1. 依据 `style_brief` + 参考结论 + 场景元素生成设计稿。可用 `python scripts/generate_mockup.py`：内置像素风模板（`--brief`）、换整套样式（`--css`）、或**复用自写的任意风格 HTML**（`--html`，推荐给非像素项目），产出 HTML + 2 倍 PNG 留档（无浏览器时仍出 HTML）。脚本只是留档与截图工具，设计稿内容完全可以自己写，不受内置模板限制。多张候选只展示给用户看，默认只把其中一张作为待重建稿，不做逐张长篇判定。完整走通样例（仅测试样本）见 `references/examples/dungeon_menu.md`。
2. **用当前智能体的提问工具弹出一个问题**：「是否进入 Pixso 重建？」选项固定为"是"和"否"，不要加第三个选项，也不要让用户写长句。无提问工具时改为文字提问并要求用户回复"是 / 否"。
3. 用户答"是" → 把该稿标记为这个界面唯一的待复刻稿，本地留档（PNG / HTML），进入 Step 3。答"否"或未答 → 停在此处，或按用户意见重做后重新弹窗。
4. 闸门 A 通过前，禁止调用任何 Pixso 写操作（上传图片、`eval_script`、`apply_design`、`code_to_design` 等一律不做）。只读探测可以，但不要为了"先占个位"先建空框架。

> **闸门 A 规则**：不通过弹窗拿到用户的"是"，一张图都不进 Pixso。这是为了避免一堆不合格的稿子污染设计文件、增加后续复刻和清理成本。

> **Done when**：设计稿已生成并在本地留档（PNG / HTML），用户已对「是否进入 Pixso 重建？」明确回复"是"，且尚未发生任何 Pixso 写操作。

### Step 3 · 把已确认的设计稿在 Pixso 里复刻成可编辑图层

**只处理 Step 2 明确通过的那一份设计稿。**

1. 连接 Pixso MCP，按当前智能体适配文档选定工具路径（内置 MCP 工具 / 本地直连脚本）。先确认用户已完成授权，且文件有查看 / 编辑权限。
2. Pixso 工具有两种模式，定位方式不同：
   - **远程 MCP**（如 `https://pixso.cn/mcp`）：每次调用强制 `file_key`，且需从带 `item-id` 的图层级链接解析节点；文件分享链接 / page-id 不算节点目标。
   - **本地 MCP**（如 `http://127.0.0.1:3667/mcp`）：用当前选区或节点 GUID 定位，不需要 `file_key`。工具名被远程连接器占用时，用 `scripts/pixso_local.py` HTTP 直连本地服务。
3. 先用只读工具定位目标：`fetch_context` / `query_nodes` / `get_metadata`；编辑前必须声明目标文件与节点范围、说明改动性质，非明确授权时先征得确认。
4. **必须复刻成可编辑图层，不能只贴一张图**。优先用 `eval_script`（Pixso Plugin API：`createFrame` / `createRectangle` / `createText` / `createEllipse`）或 `apply_design` 手工搭建：每个视觉元素一个独立命名图层（如「按钮_开始游戏」「火把_左」「石砖墙背景」），文字用真 `TEXT` 节点，装饰用矩形 / 椭圆拼。只有在用户明确说"只要图片 / 贴图"时才用 `code_to_design`——它会把 CSS 纹理、伪元素图标栅格化或退化成方块，产出的不是可编辑复刻稿。
5. 写入后用 `get_screenshot` / `check_layout` 复核视觉与版式，并用 `get_node_dsl` 确认节点数量和类型（应是可编辑的 FRAME / RECTANGLE / TEXT 树，不是单张 IMAGE）。
6. 若画布上已有旧的、未通过确认的复刻稿，先报告并征得用户同意再清理，不要擅自删除用户的图层。

详细工具清单与调用顺序见 `references/pixso_tools.md`。

> **Done when**：设计稿已复刻为可编辑图层树（FRAME / RECTANGLE / TEXT 等，不是单张 IMAGE），每个视觉元素有命名图层，文字是真 `TEXT` 节点；`get_node_dsl` 确认了节点数与类型，`get_screenshot` 视觉复核通过。

### Step 4 · 用户在 Pixso 里编辑并确认（闸门 B）

1. **交给用户在 Pixso 里直接修改编辑**——调整图层、文案、配色、间距，直到用户满意。助手此时只做辅助，不替用户拍板。
2. **用提问工具弹出二选一**：「是否进入引擎建 UI？」选项固定为"是 / 否"。答"是"才进 Step 5；答"否"或未答，按用户意见回到 Step 3 修改，再重新弹窗。无提问工具时改为文字提问并要求用户回复"是 / 否"。

> **闸门 B 规则**：没有弹窗拿到用户的"是"，禁止执行 Step 5 和 Step 6。不得因为"用户没反对"就当作默认确认；不得在等待期间提前建任何引擎界面资产。

> **Done when**：用户已在 Pixso 里完成想要的修改，并对「是否进入引擎建 UI？」明确回复"是"。

### Step 5 · 从 Pixso 提取参数，生成引擎中立 ui_spec（闸门 B 通过后）

对每个目标节点：

1. `get_design_context`（传 `nodeId`，可指定 `clientFrameworks: "html"`）——拿完整参考代码、组件定义、截图。
2. `get_metadata`——拿结构索引、文本节点、字号 / 颜色 / 间距等参数（仅在未取得 design context 时用于定向检查）。
3. `get_export_image`——导出图片资源；返回临时下载 URL，立即下载到本地，不要留存 URL。
4. 汇总成 `ui_spec`，字段规范见 `references/ui_spec.md`：**画布 → 节点树 → 尺寸 / 位置 → 颜色 → 文本（字号 / 字重 / 行高） → 图片资源路径 → 交互标注**。这是引擎侧建造的唯一依据。

所有参数以 Pixso 返回为准；Pixso 的 0-1 浮点颜色按 `round(c*255)` 转 `#RRGGBB`，alpha 单独保留。交互标注记录"触发器 → 行为 → 目标"，不猜测引擎事件名。`ui_spec` 落盘后**必须跑校验**：

```bash
python scripts/validate_spec.py <ui_spec.json> --schema references/ui_spec.schema.json
```

校验失败（字段缺失 / 引用不存在的节点或资源 / 临时 URL / 颜色格式错）必须先修好再进 Step 6。字段规范见 `references/ui_spec.md`，机器 schema 见 `references/ui_spec.schema.json`，可直接改的样例见 `assets/example_ui_spec.json`。

> **Done when**：`ui_spec` 已生成并落盘为 JSON，画布 / 节点树 / 尺寸位置 / 颜色 / 文本 / 图片资源 / 交互标注七项齐全，图片资源已下载为本地路径（无临时 URL），数值全部来自 Pixso 返回，且 `validate_spec.py` 校验通过。

### Step 6 · 在目标引擎里建出 UI（闸门 B 通过后）

仅在两道闸门都通过后执行。

1. 读 `references/engines/` 下对应引擎文档，确认环境自检、工具入口和该引擎的真实能力边界。
2. 按 `ui_spec` 层级从根往下建控件树，先搭容器与布局，再填文本 / 图片，最后设颜色与样式。
3. 颜色、字号、间距、锚点一律取自 `ui_spec`；不要把 Web 的 Flex / Grid 概念照搬进引擎，按引擎文档的映射表转换。
4. 图片资源按引擎要求导入（如 Unity Sprite、UE Texture2D、Godot CompressedTexture2D）后再引用；临时下载 URL 不得写入资产。
5. 事件按 `ui_spec.interactions` 绑定；需要暴露为脚本变量 / 蓝图变量的控件先按引擎文档处理。
6. 按引擎文档编译 / 保存（各引擎 API 名不同，**不可凭记忆猜**，以实测或文档为准），复核控件树与视觉。
7. 未收录的引擎：按 `references/engines/_index.md` 的通用映射原则写一份适配笔记，实测工具签名后再写入库；不要向用户声称已验证。

> **Done when**：目标引擎中已创建界面资产，控件树与 `ui_spec` 层级一致，属性 / 事件已设置，已按引擎文档编译（如适用）并保存，资产路径可回读，视觉复核与设计稿一致。

### Step 7 · 交付与复核

报告五项：通过闸门 A 的设计稿、Pixso 修改的节点范围、导出的图片资源、目标引擎中创建的界面资产路径、编译 / 保存与视觉复核结果。任何权限、席位、认证阻塞要明确说明，不要编造节点 ID、工具名或工具结果。

> **Done when**：五项结果已全部报告给用户，阻塞项（权限 / 席位 / 认证 / 未实测引擎）已如实说明，没有编造节点 ID 或工具结果。

## Failure handling

- 设计稿未获确认 → 停在闸门 A，不复刻、不上传；按意见重做后再确认。
- Pixso 认证失效 → 请用户重新走授权；不要暴露凭据。
- 远程链接缺 `item-id` → 要节点级链接或当前选区授权；也可切本地 MCP。
- 权限不足 → 区分查看权限、编辑权限、企业席位与空间限制分别提示。
- 引擎属性 / 组件设置无效 → 先回读该引擎支持哪些属性或组件，属性名不可猜。
- Pixso 写入部分成功 → 停止，报告已确认状态，征得同意后再恢复。
- MCP 工具超时 → 超时不等于写入失败，先查画布 / 资产现状再决定是否重试。
- 引擎未收录 → 说明当前只有 UE / Unity / Godot 适配，给出通用映射草案，不谎称实测。

## Resources

**通用核心**

- `INSTALL.md`：给新手的完整安装步骤（WorkBuddy / Claude Code / Codex / Cursor）与常见故障排查。Step 0 用户不会装时必读。
- `references/cross_genre.md`：跨游戏类型适用指南——固定不变 vs 按项目替换、四类游戏 style_brief 示例、生图脚本三种适配方式、常见误解。换游戏类型时先读。
- `references/examples/dungeon_menu.md`：端到端 worked example（需求 → style_brief → 生图 → Pixso 复刻 → ui_spec），**仅像素地牢测试样本**，只抄步骤结构不抄参数。
- `LICENSE` / `CONTRIBUTING.md`：许可与反馈、贡献引擎/智能体适配的规范。
- `assets/example_ui_spec.json`：可直接改的 ui_spec 样例；`assets/example_pixso_rebuild.js`：Plugin API 手工复刻脚本样例。
- `references/ui_spec.md`：引擎中立参数格式与字段规范，Step 5 必读。
- `references/ui_spec.schema.json`：ui_spec 的 JSON Schema（draft-07），供机器校验与字段对照。
- `references/onboarding.md`：新手环境自检、分阶段引导话术、报错翻译表、最小上手流程。Step 0 必读。
- `references/style_brief_template.md`：类型 / 风格 / 场景元素 → 设计约束的填写模板。
- `references/pixso_tools.md`：Pixso MCP 工具速查、远程 file_key / 本地直连、复刻 vs 转换、读写安全规则。
- `scripts/check_install.py`：安装自检，检查目录层级 / 17 个必需文件 / frontmatter，`--ports` 可连端口一起查。Step 0 必跑。
- `scripts/validate_spec.py`：ui_spec 结构与引用校验（纯标准库），Step 5 产出后必跑。
- `scripts/generate_mockup.py`：像素风设计稿生成脚本，输出 HTML + 2x PNG，Step 2 可用。
- `scripts/pixso_local.py`：本地 Pixso MCP HTTP 直连客户端。当工具名被远程连接器占用时用它绕开。用法 `python pixso_local.py list` 列工具、`python pixso_local.py call <tool> '<json>'` 调用；脚本内已禁用代理，地址可用环境变量 `PIXSO_MCP_URL` 覆盖。手工复刻的 Plugin API 脚本写到 `.js` 文件再喂给 `eval_script`，避免 shell 引号问题。

**引擎适配层**（Step 6 按目标引擎读一份；**默认 UE**）

- `references/engines/_index.md`：引擎适配索引与通用映射原则，标注默认引擎与实测状态。
- `references/engines/ue_umg.md`：Unreal Engine / UMG — **默认引擎，已实测**。
- `references/engines/unity_ugui.md`：Unity / UGUI — 配置已写全，**未实测**，工具签名以现场四步探针为准。
- `references/engines/godot_control.md`：Godot / Control — 配置已写全，**未实测**，工具签名以现场四步探针为准。

**智能体适配层**（Step 0 按当前智能体读一份）

- `references/agents/workbuddy.md`：WorkBuddy。
- `references/agents/claude_code.md`：Claude Code。
- `references/agents/codex_cursor.md`：Codex / Cursor。
