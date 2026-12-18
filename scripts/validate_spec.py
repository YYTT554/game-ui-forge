# -*- coding: utf-8 -*-
"""校验 ui_spec JSON 的结构与引用完整性（纯标准库，无第三方依赖）。

用法：
    python validate_spec.py <ui_spec.json>
    python validate_spec.py <ui_spec.json> --schema references/ui_spec.schema.json
退出码：0 通过；1 校验失败或文件不存在。
"""
import json
import os
import re
import sys

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
TYPES = {"frame", "rect", "ellipse", "text", "image", "button", "group"}
TRIGGERS = {"click", "hover", "press", "release"}
ACTIONS = {"navigate", "openOverlay", "close", "changeState", "playSound", "custom"}


def validate(spec):
    errs = []

    def need(cond, msg):
        if not cond:
            errs.append(msg)

    need(isinstance(spec, dict), "顶层必须是对象")
    if not isinstance(spec, dict):
        return errs

    need(spec.get("specVersion") == "1.0", "specVersion 应为 '1.0'")
    need(isinstance(spec.get("screen"), str) and spec["screen"], "screen 必须是非空字符串")
    need(spec.get("engine") == "any", "engine 应为 'any'（引擎适配在消费时写入）")

    canvas = spec.get("canvas", {})
    need(isinstance(canvas.get("width"), (int, float)) and canvas["width"] > 0,
         "canvas.width 必须是正数")
    need(isinstance(canvas.get("height"), (int, float)) and canvas["height"] > 0,
         "canvas.height 必须是正数")

    assets = spec.get("assets", [])
    need(isinstance(assets, list), "assets 必须是数组")
    asset_ids = set()
    for i, a in enumerate(assets):
        need(isinstance(a.get("id"), str) and a["id"], "assets[%d].id 缺失" % i)
        need(isinstance(a.get("path"), str) and a["path"], "assets[%d].path 缺失" % i)
        need("http://" not in a.get("path", "") and "https://" not in a.get("path", ""),
             "assets[%d].path 不能是临时下载 URL" % i)
        if a.get("id") in asset_ids:
            errs.append("assets[%d].id 重复：%s" % (i, a["id"]))
        asset_ids.add(a.get("id"))

    nodes = spec.get("nodes", [])
    need(isinstance(nodes, list) and len(nodes) > 0, "nodes 必须是非空数组")
    node_ids = set()
    parents = set()
    for i, n in enumerate(nodes):
        tag = "nodes[%d](%s)" % (i, n.get("id", "?"))
        need(isinstance(n.get("id"), str) and n["id"], tag + ".id 缺失")
        need(isinstance(n.get("name"), str) and n["name"], tag + ".name 缺失")
        need(n.get("type") in TYPES, tag + ".type 非法：%s" % n.get("type"))
        need(isinstance(n.get("parent"), str) and n["parent"], tag + ".parent 缺失")
        for k in ("x", "y", "width", "height"):
            need(isinstance(n.get(k), (int, float)), tag + ".%s 必须是数字" % k)
        for f in n.get("fills", []):
            c = f.get("color")
            need(c is None or HEX.match(c or ""), tag + ".fills 颜色不是 #RRGGBB：%s" % c)
            a = f.get("alpha", 1)
            need(isinstance(a, (int, float)) and 0 <= a <= 1, tag + ".fills.alpha 超出 0-1")
        img = n.get("image") or {}
        if img.get("assetId") is not None:
            need(img["assetId"] in asset_ids,
                 tag + ".image.assetId 引用了不存在的资源：%s" % img["assetId"])
        if n.get("type") in ("text", "button"):
            txt = n.get("text") or {}
            need(isinstance(txt.get("value"), str) and txt["value"], tag + ".text.value 缺失")
            need(txt.get("color") is None or HEX.match(txt.get("color") or ""),
                 tag + ".text.color 不是 #RRGGBB")
        if n.get("id") in node_ids:
            errs.append(tag + ".id 重复")
        node_ids.add(n.get("id"))
        parents.add(n.get("parent"))

    for p in parents:
        need(p == "root" or p in node_ids, "parent 引用了不存在的节点：%s" % p)

    for i, it in enumerate(spec.get("interactions", [])):
        tag = "interactions[%d]" % i
        need(it.get("source") in node_ids, tag + ".source 引用了不存在的节点")
        trig = it.get("trigger", "")
        need(trig in TRIGGERS or trig.startswith("key:"), tag + ".trigger 非法：%s" % trig)
        need(it.get("action") in ACTIONS, tag + ".action 非法：%s" % it.get("action"))
        need(bool(it.get("target")), tag + ".target 缺失")

    return errs


def main():
    if len(sys.argv) < 2:
        print("用法：python validate_spec.py <ui_spec.json> [--schema path]")
        return 1
    path = sys.argv[1]
    if not os.path.exists(path):
        print("文件不存在：" + path)
        return 1
    with open(path, encoding="utf-8") as f:
        try:
            spec = json.load(f)
        except json.JSONDecodeError as e:
            print("JSON 解析失败：%s" % e)
            return 1
    errs = validate(spec)
    if "--schema" in sys.argv:
        sp = sys.argv[sys.argv.index("--schema") + 1]
        if os.path.exists(sp):
            with open(sp, encoding="utf-8") as f:
                schema = json.load(f)
            print("[schema] 已读取 %s（字段定义 %d 项）" % (sp, len(schema.get("properties", {}))))
        else:
            print("[schema] 警告：找不到 %s" % sp)
    if errs:
        print("[失败] ui_spec 校验未通过，共 %d 个问题：" % len(errs))
        for e in errs:
            print("  - " + e)
        return 1
    print("[通过] ui_spec 结构合法：%d 节点、%d 资源、%d 交互。" % (
        len(spec.get("nodes", [])), len(spec.get("assets", [])),
        len(spec.get("interactions", []))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
