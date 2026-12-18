# -*- coding: utf-8 -*-
"""skill 安装自检：检查目录层级、必需文件、frontmatter、本地服务端口。

用法：
    python check_install.py
    python check_install.py --path C:/somewhere/game-ui-forge
    python check_install.py --ports
"""
import os
import re
import sys
import json
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(SCRIPT_DIR)

REQUIRED = [
    "SKILL.md",
    "INSTALL.md",
    "CHANGELOG.md",
    "references/ui_spec.md",
    "references/onboarding.md",
    "references/pixso_tools.md",
    "references/style_brief_template.md",
    "references/agents/workbuddy.md",
    "references/agents/claude_code.md",
    "references/agents/codex_cursor.md",
    "references/engines/_index.md",
    "references/engines/ue_umg.md",
    "references/engines/unity_ugui.md",
    "references/engines/godot_control.md",
    "scripts/pixso_local.py",
    "scripts/validate_spec.py",
    "scripts/generate_mockup.py",
    "scripts/check_install.py",
    "CHANGELOG.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "references/ui_spec.schema.json",
    "references/examples/dungeon_menu.md",
    "assets/example_ui_spec.json",
    "assets/example_pixso_rebuild.js",
]


def check_ports():
    print("\n[端口探测]")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    targets = [("Pixso", os.environ.get("PIXSO_MCP_URL", "http://127.0.0.1:3667/mcp"))]
    for name, url in targets:
        try:
            req = urllib.request.Request(url, data=b"{}", method="POST",
                                         headers={"Content-Type": "application/json"})
            with opener.open(req, timeout=3) as r:
                print("  %s: %s HTTP %s" % (name, url, r.status))
        except Exception as e:
            print("  %s: %s 不可达 (%s)" % (name, url, type(e).__name__))
            print("     -> 检查客户端 MCP 开关；探测时用 curl --noproxy '*' 绕过代理")


def main():
    root = DEFAULT_ROOT
    if "--path" in sys.argv:
        root = os.path.abspath(sys.argv[sys.argv.index("--path") + 1])

    print("[skill 安装自检]")
    print("  目录：%s" % root)

    errors = []
    dirname = os.path.basename(os.path.normpath(root))
    if dirname != "game-ui-forge":
        errors.append("顶层目录名是 '%s'，应该是 'game-ui-forge'" % dirname)

    skill_md = os.path.join(root, "SKILL.md")
    if not os.path.exists(skill_md):
        errors.append("缺少 SKILL.md（检查是否多套了一层 game-ui-forge/game-ui-forge/）")
    else:
        with open(skill_md, encoding="utf-8") as f:
            head = f.read(1200)
        m = re.search(r"^name:\s*(.+)$", head, re.M)
        if not m or m.group(1).strip() != "game-ui-forge":
            errors.append("frontmatter 的 name 不是 game-ui-forge")
        v = re.search(r"^version:\s*(.+)$", head, re.M)
        print("  版本：%s" % (v.group(1).strip() if v else "未标注"))

    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(root, *p.split("/")))]
    if missing:
        errors.append("缺少文件：%s" % ", ".join(missing))

    if errors:
        print("\n[结果] 未装好：")
        for e in errors:
            print("  - " + e)
        print("\n按包内 INSTALL.md 重装；装完必须新开会话才生效。")
        return 1

    print("\n[结果] 安装完整，共检查 %d 个必需文件。" % len(REQUIRED))
    print("       若仍无法触发，请新开会话；Codex / Cursor 需在项目规则里显式引用 SKILL.md。")
    if "--ports" in sys.argv:
        check_ports()
    return 0


if __name__ == "__main__":
    sys.exit(main())
