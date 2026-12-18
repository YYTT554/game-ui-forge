# Codex / Cursor 适配说明

两者不是同一套配置，但都**不会像 WorkBuddy 那样自动加载 skill**：需要显式让智能体读取 `SKILL.md`（把它当项目说明文件引用）。

## Codex（OpenAI Codex CLI / 桌面端）

| 项目 | 位置 |
|---|---|
| 项目指令文件 | 项目根目录 `AGENTS.md` |
| 用户配置 | `~/.codex/config.toml` |
| MCP 服务 | `config.toml` 的 `[mcp_servers.<name>]` 段 |
| 工具命名 | 以运行时可用工具列表为准，常见为 `mcp__<server>__<tool>` 或 `<server>.<tool>` |

建议：在 `AGENTS.md` 里加一行"涉及游戏 UI 制作时，先完整读取 `<skill路径>/SKILL.md` 并按其五阶段链路执行"。这样无需依赖 skill 自动发现。

注意：Codex 桌面端与其他代理工具可能互相覆盖 `config.toml` / `auth.json`。排查 MCP 连不上时先确认谁最后改了配置，不要一上来重装。

## Cursor

| 项目 | 位置 |
|---|---|
| 项目规则 | `.cursor/rules/*.mdc`（或旧版 `.cursorrules`） |
| MCP 配置 | 项目 `.mcp.json` 或用户级 MCP 设置 |
| 工具命名 | 以 Cursor 暴露的工具列表为准，常见为 `mcp_<server>_<tool>` |

建议：在 `.cursor/rules/game-ui.mdc` 里写明"游戏 UI 任务必须先读 `SKILL.md`，闸门 A 通过前禁止写 Pixso，闸门 B 通过前禁止任何引擎写操作"。

## 共通工作流

1. 读 `SKILL.md` → Step 0 判断引擎与已装环境 → 读一份引擎文档 + 本文件。
2. Pixso 部分优先走 `scripts/pixso_local.py` 直连本地 MCP（Python 环境即可，不依赖平台 MCP 注册）。脚本路径用绝对路径，避免工作目录不同导致找不到。
3. 引擎部分：按引擎文档列的工具入口逐个探针。工具名不确定时先列工具再调用，不要照抄其他智能体的名字。
4. 引擎未接入 MCP 时，可用编辑器脚本通道（Unity EditorScript / Godot `@tool` EditorScript / UE Python）生成资产；这属于 Step 6 的实现方式变化，不改变闸门规则。

## 确认闸门怎么落地

- 两道闸门都用对话提问弹二选一：Step 2 问「是否进入 Pixso 重建？」答"是"才写 Pixso；Step 4 问「是否进入引擎建 UI？」答"是"才写引擎。这两个智能体通常**没有原生提问工具**，直接用文字提问并要求用户明确回复"是 / 否"即可；沉默、岔开话题、"继续看看"都不算通过，必须重问。"执行命令"授权不等于设计确认。
- 闸门未过期间只允许只读操作；任何 Pixso 写入、引擎写资产、编译、保存都推迟到确认之后。
- 每一步停下都要说清卡点、缺什么、回来后做什么。

## 常见坑

- 以为装上文件夹就自动生效：必须在 `AGENTS.md` / `.cursor/rules` 里显式引用，或直接把 `SKILL.md` 贴进对话。
- 相对路径失效：Codex / Cursor 的工作目录可能不是 skill 所在目录，脚本调用一律用绝对路径。
- 代理导致本地服务探测 000：改用 `--noproxy '*'` 或脚本内禁代理的方式。
