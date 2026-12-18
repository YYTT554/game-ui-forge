# 反馈与贡献

## 报问题

请带上这四项，缺一项都很难复现：

1. 版本：包内 `CHANGELOG.md` 顶部的版本号。
2. 环境：智能体（WorkBuddy / Claude Code / Codex / Cursor）、目标引擎与版本、Pixso 客户端版本。
3. 卡在哪一步：Step 0-7 的编号，或闸门 A / B。
4. 原始报错全文 + 期望行为 vs 实际行为。

先跑一次 `python scripts/check_install.py` 把结果一起附上，能省掉一轮排查。

## 贡献引擎适配

引擎适配文档放在 `references/engines/`。新增引擎按以下顺序：

1. 复制 `references/engines/_index.md` 的通用映射表作为起点，新建 `<engine>.md`。
2. 写四项必备内容：环境自检、ui_spec → 该引擎控件映射、创建/保存/编译/复核顺序、常见坑。
3. **至少实测一次完整链路**（生图 → Pixso → ui_spec → 引擎建 UI），把真实工具签名写进文档。
4. 只有实测通过后才把状态从"适配草案"改成"已实测"，并在文档顶部写清实测的引擎版本与日期。
5. 在 `SKILL.md` 的 Resources 与 `references/engines/_index.md` 表格里登记新文档。

## 贡献智能体适配

放在 `references/agents/`，每个智能体一份。必须写清：skill 加载位置、MCP 配置文件路径与工具命名、闸门 A/B 在该智能体里怎么落地（有无原生提问工具、降级话术）。

## 通用核心的改动原则

- `SKILL.md` 只写引擎中立的链路，不得出现某个引擎的专有 API 名。
- 引擎差异全部下沉到 `engines/`，智能体差异全部下沉到 `agents/`。
- 任何新增字段都要同步改三处：`references/ui_spec.md`、`references/ui_spec.schema.json`、`scripts/validate_spec.py`。
- 两道闸门不可弱化、不可跳过；改动闸门逻辑前先想清楚是否真有必要。
- 改完跑校验与打包，并在 `CHANGELOG.md` 顶部加一条版本记录。
