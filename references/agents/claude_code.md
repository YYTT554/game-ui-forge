# Claude Code 适配说明

## Skill 加载

- 项目级：`.claude/skills/<skill-name>/SKILL.md`；用户级：`~/.claude/skills/<skill-name>/SKILL.md`。
- 把整个 `game-ui-forge` 文件夹复制过去即可；`SKILL.md` 的 frontmatter `name` + `description` 决定触发。
- 也可用 `/<skill-name>` 显式调用。项目约定（比如"UI 必须走 Pixso 确认闸门"）写进 `CLAUDE.md`，避免每次重新解释。
- 上下文策略：先读 `SKILL.md`，Step 0 再按目标引擎 / 当前智能体读两份适配文档，不要预加载全部参考。

## MCP 配置与工具命名

- 项目级 `.mcp.json` 或用户级 `~/.claude.json` 的 `mcpServers` 段。
- 工具命名形如 `mcp__<server>__<tool>`；以运行时 `tools/list` 结果为准，不要凭别的智能体的命名猜测。
- 本地 Pixso 一样可以用 `scripts/pixso_local.py` 走 HTTP JSON-RPC，不依赖 MCP 注册；脚本内已禁用代理。
- 引擎 MCP：UE 按 `engines/ue_umg.md` 的 toolset 三段式；Unity / Godot 按各自文档的探针步骤。

## 工作流差异

- Claude Code 的文件编辑与命令执行是原生能力，可以直接生成设计稿 HTML、调用 Edge/Chrome headless 截图、写 `.js` 复刻脚本。
- 大段 base64 / 截图会撑爆上下文：截图先压到 1280px / 500KB 以内，每轮只看一张。
- 写入引擎资产属于高风险操作，等待用户确认期间一律不调用；工具权限提示被批准也不算设计确认。
- 若使用 plan mode，Step 2（闸门 A）和 Step 4（闸门 B）结束时就停在计划边界，把用户确认作为进入下一步的前置条件。

## 确认闸门怎么落地

1. 设计稿生成后用 **AskUserQuestion** 弹「是否进入 Pixso 重建？」只有两个选项"是 / 否"；答"是"才写入 Pixso，答"否"就停或按意见重做。
2. Pixso 复刻完成后，列出改了哪些图层并让用户在 Pixso 里直接改，再用 AskUserQuestion 弹「是否进入引擎建 UI？」
3. 两道闸门都通过前，只做只读检查；不写 Pixso、不建资产、不写属性、不编译保存。
4. 用户提出修改就回到对应生成 / 复刻步骤；不要把"没反对"当作通过。

## 常见坑

- 把 skill 当普通 Markdown 读一遍就完事：必须按步骤实际调用 Pixso / 引擎工具。
- 工具名硬编码：不同 MCP 客户端命名不同，先列工具再调用。
- 把 UE 的 `refPath`、`save_assets` 等细节带进 Unity / Godot：按引擎文档各走各的。
