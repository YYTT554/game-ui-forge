# game-ui-forge

把一句游戏风格描述，走到目标引擎里可运行的 UI。

这是一个**引擎中立、智能体中立**的游戏 UI 工作流 skill：生成设计稿 → 在 Pixso 复刻成可编辑分层图层 → 读取参数生成 `ui_spec` → 在目标引擎里建出 UI。两道「是 / 否」闸门确保不合格的稿子不会流入下一步。

当前版本：**1.4.0**

## 完整链路

```
生图
  → 弹「是否进入 Pixso 重建？」      ← 闸门 A，只答 是 / 否
  → Pixso Plugin API 分层复刻（不是贴一张图）
  → 弹「是否进入引擎建 UI？」        ← 闸门 B，只答 是 / 否
  → 读取分层参数生成引擎中立 ui_spec
  → 目标引擎按 ui_spec 建出 UI
```

沉默、未表态、工具权限批准都不算确认；只有明确的「是」才继续。

## 特性

- 跨游戏类型：射击 / RPG / 竞速 / 解谜 / 生存都适用，游戏特定槽位按类型替换。
- 跨智能体：通用核心不动，差异收敛在 `references/agents/`。
- 跨引擎：`ui_spec` 与引擎无关，差异收敛在 `references/engines/`。
- 强制校验：`validate_spec.py` + JSON Schema 拦字段缺失、颜色格式错误、悬空引用。
- 新手引导：`check_install.py` 自检 + `INSTALL.md` 安装/连接/信任指引。

## 安装

WorkBuddy（用户级，所有项目可用）：

```bash
git clone https://github.com/<你的用户名>/game-ui-forge.git ~/.workbuddy/skills/game-ui-forge
```

Windows PowerShell：

```powershell
git clone https://github.com/<你的用户名>/game-ui-forge.git "$env:USERPROFILE\.workbuddy\skills\game-ui-forge"
```

装完**新开会话**才生效。先跑自检：

```bash
cd ~/.workbuddy/skills/game-ui-forge
python scripts/check_install.py --ports
```

Claude Code / Codex / Cursor 的安装位置与 MCP 配置见 `references/agents/`。

## 快速开始

1. 说清游戏类型、风格、场景元素；缺失的信息会先问你。
2. 生成设计稿（可用 `scripts/generate_mockup.py`，支持内置像素模板 / `--css` / `--html`）。
3. 闸门 A：弹窗问「是否进入 Pixso 重建？」→ 答「是」才写 Pixso。
4. 在 Pixso 用 Plugin API 手工复刻成可编辑分层图层，并确认。
5. 闸门 B：弹窗问「是否进入引擎建 UI？」→ 答「是」才写引擎。
6. 读取分层参数生成 `ui_spec`，跑 `validate_spec.py`，再由目标引擎建 UI。

完整端到端示例见 `references/examples/dungeon_menu.md`（仅像素地牢测试样本，不是模板）；其他类型见 `references/cross_genre.md`。

## 支持矩阵

| 层 | 状态 | 说明 |
|---|---|---|
| UE / UMG | **默认，已实测** | UE 5.8：贴图导入、brush、布局、事件绑定、编译保存、视觉复核全链路通过 |
| Unity / UGUI | 配置已写全，未实测 | MCP 配置、项目设置、资源目录、探针齐备 |
| Godot / Control | 配置已写全，未实测 | `project.godot`、MCP / EditorScript 双通道齐备 |
| WorkBuddy | 已适配 | 原生弹窗做两道闸门；本地 Pixso MCP 直连脚本 |
| Claude Code | 已适配 | `.claude/skills/` + `.mcp.json` |
| Codex / Cursor | 已适配 | 无原生弹窗时退化为文字「回复 是 / 否」 |

## 目录结构

```
SKILL.md                    通用核心：六阶段链路、两道闸门
INSTALL.md                  安装与新手引导
CHANGELOG.md                版本记录
references/
  ui_spec.md                引擎中立参数格式
  ui_spec.schema.json       JSON Schema
  cross_genre.md            跨游戏类型指南
  onboarding.md             环境自检与引导
  engines/                  引擎适配（UE / Unity / Godot）
  agents/                   智能体适配（WorkBuddy / Claude Code / Codex+Cursor）
  examples/                 端到端 worked example
scripts/
  check_install.py          安装自检
  generate_mockup.py        设计稿生成 / 留档 / 截图
  pixso_local.py            本地 Pixso MCP 直连
  validate_spec.py          ui_spec 校验
assets/                     示例 ui_spec 与 Pixso 复刻脚本
```

## 实测证据

三张截图来自同一条像素地牢主菜单验证链路，均已裁掉工具界面外壳，只保留画布内容：

| 阶段 | 截图 |
|---|---|
| Pixso 手工复刻稿（可编辑分层，非贴图） | ![Pixso 复刻稿](assets/evidence_01_pixso_rebuild.png) |
| UE 5.8 UMG 落地（贴图 / 按钮 / 装饰全部显示） | ![UE UMG 落地](assets/evidence_02_ue_umg.png) |
| 反例：`code_to_design` 自动转换（拱门退化为黑块、图标变方块） | ![自动转换反例](assets/evidence_03_code_to_design_fail.png) |

## 已知限制

- UE 5.8 引擎无内置 CJK 字体，中文靠 Slate 字体回退显示；正式打包前需自备中文字体。
- `BindToEventProperty` 只创建事件处理器入口，跳转 / 弹窗逻辑仍需在项目蓝图里连线。
- Pixso 本地 MCP 默认 `http://127.0.0.1:3667/mcp`，地址以客户端实际显示为准，可用 `PIXSO_MCP_URL` 覆盖。
- Unity / Godot 适配未经实测，不声称已验证。

## License

MIT — 见 `LICENSE`。
