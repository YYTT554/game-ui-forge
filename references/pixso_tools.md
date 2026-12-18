# Pixso MCP 参考

## 会话前置

- 每次 MCP 会话先调用 `get_mcp_server_info` 确认服务端/客户端/工具契约版本与部署类型（public 或 intranet）。远程模式按工具 schema 传 `file_key`，本地模式不需要。部分宿主在此调用成功前拒绝其他工具。
- 确认用户完成 Pixso OAuth；确认账号对该文件有查看权限，编辑另需编辑权限；部分 D2C 能力需要企业席位与企业空间文件。

## 目标解析

- `file_key`：每次工具调用都要传，标识设计文件。
- 节点目标：优先用户给的 Pixso 图层 URL 里的 `item-id`，或明确的 node ID。
- 文件分享链接、`page-id` 不是节点目标。用户提供这类链接时，要求换成节点级链接或授权使用当前选区。
- 无显式节点时按选择优先流程：解析当前选区 ID；选区为空则用 `eval_script`（`pixso.currentPage.children`）取当前页顶层 frame，把这些 ID 作为范围。**当前页即最大范围**，不得枚举其他页扩大转换范围。

## 关键工具与用途

| 工具 | 用途 | 要点 |
|---|---|---|
| `get_mcp_server_info` | 会话握手 | 每个 MCP 会话一次，必须最先调用 |
| `fetch_context` / `query_nodes` | 画布发现、节点搜索 | `query_nodes` 的 `searchDepth` 必填，默认 1-3；`fields` 只选所需非结构字段 |
| `get_metadata` | 稀疏结构索引、定向检查 | 成功取得 `get_design_context` 后不得再为同一 D2C 请求调用它；不是上下文计划工具 |
| `get_design_context` | 设计稿转代码主工具 | 必须传 `nodeId`；返回 React+Tailwind 参考代码、组件定义、原型事实、截图；大结果走 source file，可传 `delivery:"inline"` 要求内联 |
| `get_screenshot` | 单节点视觉参考 | 多节点流程中每个 GUID 单独调用，不传数组；最长边限制 256-2048 |
| `get_export_image` | 导出图片资源 | 返回临时下载 URL（非 base64），立即下载；Remote MCP 仅 PNG/JPEG/SVG |
| `get_prototype_context` | 原型/交互读取 | `CURRENT_PAGE` 必须带 `operation_mode`（AUTO_ADD / BATCH_DELETE / BOUNDED）；结果 `context_id` 15 分钟内有效 |
| `apply_design` / `code_to_design` / `eval_script` / `write_styles` / `write_variables` | 写入 Pixso | 均属修改操作，见下方安全规则 |

## 修改安全规则

写入前必须：

1. 声明目标文件与节点范围。
2. 概述改动性质（创建 / 更新 / 移动 / 替换 / 删除）。
3. 用户请求未明确授权这些改动时，先取得明确确认。
4. 不得扩大请求范围；保留无关图层、组件、样式与变量。

删除、批量替换、破坏性重组，以及执行会写入文件的 `eval_script`，必须在操作前立即取得明确确认，并提示脚本失败可能留下部分改动。

写入后：重新读取受影响节点，视觉/版式正确性用 `get_screenshot` 或 `check_layout` 复核。报告改动范围、验证方式与未解决差异。

## 远程 MCP 的 file_key 与本地直连

- 远程 MCP（`https://pixso.cn/mcp`）每次调用强制 `file_key` + 节点 `item-id`。空 `file_key` 报 `file_key is required`，随便传一个不存在的文件标识报 `file not found`。`file_key` 是图层链接**路径中的文件标识**，`item-id` 是查询参数里的节点 ID。文件分享链接/页面链接不算节点目标。
- 本地 MCP（`http://127.0.0.1:3667/mcp`，Pixso 桌面端 ≥2.2.0 开启）**不需要 file_key**，用当前选区或节点 GUID 即可。工具 `required` 里没有 `file_key`。
- **坑**：WorkBuddy 若同时装了内置远程 Pixso 连接器，工具名 `mcp__pixso__*` 会被远程占用，即使配了本地 MCP 也连远程。表现为传 `file_key="local"` 返回 `file not found`。此时改用 HTTP 直连本地服务（见 `scripts/pixso_local.py`）：用 urllib + `ProxyHandler({})` 显式禁用代理（否则环境变量 HTTP_PROXY 会把 127.0.0.1 也代理掉，curl 返回 000），先 `initialize` 再 `tools/call`，解析 SSE 的 `data:` 行。
- 本地 `code_to_design` / 大脚本执行可能超过 30 秒超时，**超时报错不等于写入失败**——先用 `fetch_context` / `query_nodes` 查画布，确认没写入再重试，避免重复注入。

## 复刻 vs 转换（关键）

用户要"在 Pixso 里复刻可编辑 UI"时，**不要用 `code_to_design`**。实测它把 HTML 转换后虽然生成几十个节点，但 CSS 纹理丢失、伪元素图标退化成方块，本质是自动转换不是手工复刻。

正确做法：用 `eval_script` 通过 Pixso Plugin API 手工搭建图层树。

- `pixso.createFrame()` / `createRectangle()` / `createText()` / `createEllipse()` 创建节点
- `node.name` 设成有意义的名字（`按钮_开始游戏`、`火把_左`）便于用户在 Pixso 里选改
- `node.resize(w,h)`、`node.x`、`node.y` 定位，`node.fills = [{type:"SOLID",color:{r,g,b}}]` 填色（无颜色传 `[]` 透明）
- 文字：`node.characters`、`node.fontSize`、`node.fills`
- `parent.appendChild(node)` 挂树，`page.appendChild(root)` 挂画板
- 脚本写到 `.js` 文件再执行，不要内联到 shell 命令行（引号会被吃掉）
- 复刻前先移除旧节点；写完用 `get_node_dsl` 核对节点数与类型，用 `get_screenshot` 视觉复核

## 与上下游的边界（两道闸门）

- **闸门 A（进 Pixso 之前）**：生成设计稿后用提问工具弹「是否进入 Pixso 重建？」只有用户答"是"才允许写入 Pixso；答"否"或未答就停或重做。不要因为生成了就自行批量导入。闸门 A 未过时禁止任何 Pixso 写操作。
- **闸门 B（进引擎之前）**：设计稿写入 Pixso 后，必须由用户在 Pixso 里完成编辑并明确确认，才允许进入引擎阶段。未确认时禁止调用任何引擎写操作，也不得把"用户没反对"当作默认确认。

Pixso MCP 只负责设计读取与编辑，输出引擎中立的 `ui_spec`（画布 → 节点树 → 尺寸/位置 → 颜色 → 文本参数 → 图片资源 → 交互标注），格式见 `references/ui_spec.md`。引擎侧只消费 `ui_spec` 建界面。不要让引擎工具去读取 Pixso，也不要把 Pixso 参考代码直接当引擎控件树使用——两者控件模型不同，必须经 `engines/` 对应文档做映射。
