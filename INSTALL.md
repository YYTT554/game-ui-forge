# game-ui-forge 安装说明

当前版本：**1.4.0**（变更内容见包内 `CHANGELOG.md`）。

**默认引擎是 UE / UMG**（唯一已实测）。Unity / Godot 的配置文档已写全但标注未实测，选用前需现场探针。

装完先跑一次自检，确认没装错层级、缺文件：

```bash
python scripts/check_install.py --ports
```

拿到 `game-ui-forge.zip` 后按这里做。**解压后顶层文件夹必须叫 `game-ui-forge`，里面直接是 `SKILL.md`、`references/`、`scripts/`——不要多套一层。**

## 一、WorkBuddy（默认）

1. 确认已安装 WorkBuddy 桌面端。
2. 解压 zip，把整个 `game-ui-forge` 文件夹放到下面任一位置：

   ```
   用户级（所有项目可用）：C:/Users/<你的用户名>/.workbuddy/skills/game-ui-forge/
   项目级（仅当前项目）：<项目目录>/.workbuddy/skills/game-ui-forge/
   ```

3. 检查目录结构，应能看到：

   ```
   game-ui-forge/
   ├── SKILL.md
   ├── INSTALL.md
   ├── references/
   │   ├── ui_spec.md
   │   ├── onboarding.md
   │   ├── pixso_tools.md
   │   ├── style_brief_template.md
   │   ├── agents/    （3 份）
   │   └── engines/   （4 份）
   └── scripts/
       └── pixso_local.py
   ```

4. **新开一个会话**（当前会话不会识别新装的 skill）。
5. 直接说需求即可触发，例如：

   > 我要做一个像素地牢风的横版闯关游戏主菜单

   也可以说「用 game-ui-forge skill」。

## 二、Claude Code

1. 把 `game-ui-forge` 文件夹放到 `.claude/skills/game-ui-forge/`（项目级）或 `~/.claude/skills/game-ui-forge/`（用户级）。
2. 用 `/game-ui-forge` 显式调用，或直接描述需求让描述触发。
3. 建议在项目 `CLAUDE.md` 里加一行约定：

   > 涉及游戏 UI 制作时，先完整读取 game-ui-forge 的 SKILL.md，并按其链路执行。

## 三、Codex / Cursor

这两个**不会自动加载 skill**，需要显式引用：

- **Codex**：把文件夹放到项目里，在 `AGENTS.md` 加：

  > 涉及游戏 UI 制作时，先读取 `<skill 路径>/game-ui-forge/SKILL.md` 并按其五阶段链路执行。

  MCP 服务写在 `~/.codex/config.toml` 的 `[mcp_servers.<名字>]` 段。

- **Cursor**：在项目 `.cursor/rules/game-ui.mdc` 里写同样的规则；MCP 配置在项目 `.mcp.json`。

## 四、要用 Pixso / 引擎时的额外准备

只生成设计稿图不需要额外安装。要分层复刻或进引擎，再按下面准备：

| 目标 | 准备 |
|---|---|
| Pixso 分层 | Pixso 桌面端 ≥2.2.0（网页版不行）、登录、打开设计文件、客户端开启本地 MCP |
| 引擎建 UI | UE / Unity / Godot 编辑器打开目标项目 + 对应 MCP 插件或编辑器工具链 |

WorkBuddy 的 Pixso 本地 MCP 配置（写入 `~/.workbuddy/mcp.json`，**保留已有服务**，不要覆盖）：

```json
{
  "mcpServers": {
    "Pixso MCP": { "url": "http://127.0.0.1:3667/mcp", "headers": {} }
  }
}
```

写完还要到「专家·技能·连接器 → 连接器 → 自定义连接器」点**信任**，然后**新开会话**才生效。其他智能体的 MCP 配置位置见包内 `references/agents/`。

## 五、装完不会用？直接把这句话发给你的智能体

> 我刚装了 game-ui-forge skill，不确定装对没有。请按这个 skill 的 INSTALL.md 帮我检查安装位置、目录结构和触发条件；缺什么就一步步告诉我怎么做，不要直接抛原始错误。

智能体会按 `references/onboarding.md` 的「阶段 0 · skill 安装自检」逐项检查并引导。

## 六、常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| 说需求没反应，skill 没触发 | 放错层级 / 没新开会话 | 检查是不是 `game-ui-forge/game-ui-forge/SKILL.md` 多套了一层；新开会话重试 |
| 提示找不到 skill | 目录名拼错或位置不对 | 目录必须精确叫 `game-ui-forge`，位置见第一节 |
| 能触发但报缺文件 | 解压不完整 | 重新完整解压，确认 `references/` 和 `scripts/` 都在 |
| Pixso 本地服务探测返回 000 | 系统 HTTP_PROXY 代理了 127.0.0.1 | 用 `curl --noproxy '*'` 重测，或让 skill 用内置直连脚本 |
| Pixso 工具报 `file_key is required` | 连的是远程 MCP | 切本地 MCP，或让 skill 走 `scripts/pixso_local.py` 直连 |
| MCP 配置写完不生效 | 没点信任 / 没新会话 | 连接器页点「信任」+ 新开会话，两步都要做 |
