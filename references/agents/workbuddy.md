# WorkBuddy 适配说明

## Skill 加载

- 用户级 skill 目录：`C:/Users/<用户名>/.workbuddy/skills/<skill-name>/SKILL.md`
- 项目级 skill 目录：`<项目>/.workbuddy/skills/<skill-name>/SKILL.md`
- 描述里的触发词命中后自动加载；也可以让用户直接说"用 game-ui-forge skill"。
- 本 skill 的 `SKILL.md` 是入口，其余文件按需读取，不要一次把全部参考塞进上下文。

## MCP 配置

- 配置文件：`C:/Users/<用户名>/.workbuddy/mcp.json`（**不是** `.mcp.json`）。
- 新增服务时先读现有文件再合并 `mcpServers`，不要覆盖其他服务。
- 工具命名形如 `mcp__<服务名>__<工具名>`；UE 的 toolset 走 `list_toolsets` → `describe_toolset` → `call_tool` 三段式。
- 配置写入后**不会自动生效**：需要用户在「专家·技能·连接器 → 自定义连接器」点「信任」，并**新开会话**。

## Pixso 特别注意事项（实测踩过）

1. 内置远程连接器 `pixso@workbuddy-connector-plugins-official` 会占用 `mcp__pixso__*` 工具名。用户配了本地 `Pixso MCP` 后，新会话里这些工具名可能仍指向远程，报 `file_key is required` / `file not found`。
2. 处理办法：不要让用户去关内置连接器，直接用 `scripts/pixso_local.py` HTTP 直连本地服务：

   ```bash
   python pixso_local.py list
   python pixso_local.py call <tool_name> '<json_args>'
   ```

3. 系统 `HTTP_PROXY` 会把 `127.0.0.1` 也代理掉，裸 curl 返回 `000`。必须用 `curl --noproxy '*'`；脚本里已用 `urllib.request.ProxyHandler({})` 禁用代理。
4. 手工复刻的 Plugin API 脚本先写到 `.js` 文件，再用 `pixso_rebuild.py` 读文件传给 `eval_script`。内联 shell 会吃掉引号，导致 `n.name === "html"` 变成 `n.name === html` 报 `ReferenceError`。
5. `eval_script` 超时不等于写入失败：先查画布节点树再决定是否重试。

## 引擎侧

- UE：当前环境已接 `unreal-engine` MCP（`http://127.0.0.1:8000/mcp`），按 `engines/ue_umg.md` 调用。
- Unity / Godot：按智能体可用的 MCP 或编辑器脚本通道，先只读探针，再按对应适配文档执行。
- `~/.workbuddy/mcp.json` 里如果已有 `unity-mcp`（disabled）之类条目，不要擅自启用；先问用户要用哪个引擎。

## 确认闸门怎么落地

- 两道闸门都用内置 **AskUserQuestion** 弹二选一：Step 2 弹「是否进入 Pixso 重建？」答"是"才进 Pixso；Step 4 弹「是否进入引擎建 UI？」答"是"才放行 Step 5-6。工具权限弹窗 / 自动批准**不等于**设计确认，只有用户明确说出"确认 / 可以 / 就用这张进 Pixso / 按这个进引擎"才算通过。
- 闸门 A 未过时，任何 Pixso 写工具都不调用；闸门 B 未过时，只读工具可用但任何引擎写工具（建资产、加控件、设属性、编译、保存）都不调用。
- 因环境缺失停下时，按 `onboarding.md` 说清：卡在第几步、缺什么、做完什么回来继续。

## 打包分发

用 skill-creator 的 `package_skill.py` 校验并打包；产物放到工作区 `dist/`。打包前删掉 init 生成的示例文件。
