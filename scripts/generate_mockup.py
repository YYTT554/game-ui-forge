# -*- coding: utf-8 -*-
"""生成设计稿 HTML + PNG（内置像素风起步模板，可被完全替换）。

把 Step 1 的 style_brief 落成可交给用户确认的设计稿图。默认输出 640x360 画布，
2 倍截图得 1280x720；像素风保持整数缩放。

三种用法（覆盖任意游戏风格）：
    python generate_mockup.py --brief brief.json --out ./out --name 01-主菜单
    python generate_mockup.py --css my_theme.css --out ./out --name menu  # 换整套样式
    python generate_mockup.py --html my_menu.html --out ./out --name menu  # 复用自写 HTML（推荐）
    python generate_mockup.py --html my_menu.html --out ./out --no-shot    # 只留档不截图

--html 时脚本只做留档与截图，不改动原设计稿的任何内容，因此任何类型/风格都适用。
--css 时 CSS 原样使用（不做花括号格式化），写完整样式即可。

依赖：PNG 截图需要本机 Edge 或 Chrome；找不到浏览器时仍输出 HTML 并提示。
"""
import os
import sys
import json
import shutil
import argparse
import subprocess

BASE_CSS = """
:root{{
  --bg:{bg};--stone-d:{stone_d};--stone:{stone};--stone-l:{stone_l};
  --gold:{gold};--gold-d:{gold_d};--fire:{fire};--fire-d:{fire_d};
  --text:{text};--dim:{dim};--shadow:#050408;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:#000;overflow:hidden;display:grid;place-items:center;
  font-family:"Courier New",Consolas,monospace}}
.screen{{width:{w}px;height:{h}px;position:relative;overflow:hidden;background:var(--bg);
  image-rendering:pixelated;image-rendering:crisp-edges}}
.wall{{position:absolute;inset:0;background:
  repeating-linear-gradient(0deg,transparent 0 15px,var(--shadow) 15px 16px),
  repeating-linear-gradient(90deg,transparent 0 31px,var(--shadow) 31px 32px),
  linear-gradient(180deg,var(--stone-d),var(--stone))}}
.arch{{position:absolute;left:50%;top:-8px;transform:translateX(-50%);width:224px;height:96px;
  background:var(--shadow);clip-path:polygon(0 100%,0 40%,12% 16%,32% 0,68% 0,88% 16%,100% 40%,100% 100%)}}
.arch-in{{position:absolute;left:50%;top:-2px;transform:translateX(-50%);width:200px;height:84px;
  background:linear-gradient(180deg,#07060a,#100d16);
  clip-path:polygon(0 100%,0 42%,12% 20%,32% 4%,68% 4%,88% 20%,100% 42%,100% 100%)}}
.bars{{position:absolute;left:50%;top:24px;transform:translateX(-50%);width:184px;height:56px;
  background:repeating-linear-gradient(90deg,var(--stone-l) 0 8px,transparent 8px 24px);opacity:.55}}
.torch{{position:absolute;top:96px;width:16px;height:40px}}
.torch.l{{left:72px}}.torch.r{{right:72px}}
.flame{{position:absolute;left:4px;top:0;width:8px;height:14px;background:var(--fire);
  box-shadow:0 -4px 0 var(--fire),0 4px 0 var(--fire-d),0 8px 0 var(--gold-d)}}
.stick{{position:absolute;left:6px;top:16px;width:4px;height:24px;background:#4a3a24}}
.glow{{position:absolute;left:-44px;top:-28px;width:104px;height:104px;border-radius:50%;
  background:radial-gradient(circle,rgba(232,121,43,.20),transparent 70%);pointer-events:none}}
.floor{{position:absolute;left:0;right:0;bottom:0;height:48px;
  background:repeating-linear-gradient(90deg,transparent 0 31px,var(--shadow) 31px 32px),
  linear-gradient(180deg,var(--stone-l),var(--stone-d));border-top:4px solid var(--gold-d)}}
.main{{position:absolute;left:0;right:0;top:88px;z-index:5;text-align:center}}
.title{{font-size:34px;font-weight:bold;letter-spacing:6px;color:var(--gold);line-height:1;
  text-shadow:0 4px 0 var(--gold-d),0 8px 0 var(--shadow)}}
.title-en{{font-size:10px;letter-spacing:5px;color:var(--dim);margin-top:10px}}
.rule{{width:240px;height:2px;margin:14px auto 16px;background:var(--gold-d);position:relative}}
.rule::before,.rule::after{{content:"";position:absolute;top:-3px;width:8px;height:8px;background:var(--gold)}}
.rule::before{{left:0}}.rule::after{{right:0}}
.buttons{{display:flex;flex-direction:column;align-items:center;gap:8px}}
.btn{{width:200px;height:32px;line-height:32px;background:var(--stone);color:var(--text);
  border:2px solid var(--gold-d);font-size:13px;letter-spacing:2px}}
.btn.primary{{background:var(--gold-d);color:#0a0910;border-color:var(--gold)}}
.foot{{position:absolute;bottom:12px;left:0;right:0;text-align:center;font-size:10px;color:var(--dim);letter-spacing:2px}}
"""

PALETTE = {
    "bg": "#0a0910", "stone_d": "#14121c", "stone": "#24212e",
    "stone_l": "#332f3f", "gold": "#d4af37", "gold_d": "#8a6d1f",
    "fire": "#e8792b", "fire_d": "#8a3f14", "text": "#e8dcc0", "dim": "#8a8272",
}


def build_html(args, palette, css_override=None):
    css = css_override if css_override is not None else BASE_CSS.format(
        w=args.width, h=args.height, **palette)
    buttons = "".join(
        '<div class="btn%s">%s</div>' % (" primary" if i == 0 else "", b)
        for i, b in enumerate(args.buttons)
    )
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"UTF-8\">"
            "<title>%s</title><style>%s</style></head><body><div class=\"screen\">"
            "<div class=\"wall\"></div><div class=\"arch\"></div><div class=\"arch-in\"></div>"
            "<div class=\"bars\"></div><div class=\"torch l\"><div class=\"glow\"></div>"
            "<div class=\"flame\"></div><div class=\"stick\"></div></div>"
            "<div class=\"torch r\"><div class=\"glow\"></div><div class=\"flame\"></div>"
            "<div class=\"stick\"></div></div><div class=\"floor\"></div>"
            "<div class=\"main\"><div class=\"title\">%s</div>"
            "<div class=\"title-en\">%s</div><div class=\"rule\"></div>"
            "<div class=\"buttons\">%s</div></div>"
            "<div class=\"foot\">%s</div></div></body></html>" %
            (args.title, css, args.title, args.subtitle, buttons, args.footer))


def find_browser():
    hints = [
        os.environ.get("EDGE_PATH"), os.environ.get("CHROME_PATH"),
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    ]
    for p in hints:
        if p and os.path.exists(p):
            return p
    for name in ("msedge", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def screenshot(browser, html_path, png_path, w, h, scale=2):
    tmp_dir = os.path.join(os.path.dirname(png_path), "_mockup_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    raw = os.path.join(tmp_dir, "mockup.png")
    cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
           "--window-size=%d,%d" % (w * scale, h * scale),
           "--screenshot=%s" % raw, "file:///" + html_path.replace("\\", "/")]
    try:
        subprocess.run(cmd, timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(raw):
            shutil.copyfile(raw, png_path)
            shutil.rmtree(tmp_dir, ignore_errors=True)
            return True
    except Exception as e:
        print("[截图失败] %s" % e)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", help="style_brief JSON，可覆盖标题/副标题/按钮/配色")
    ap.add_argument("--title", default="深渊地牢")
    ap.add_argument("--subtitle", default="ABYSS DUNGEON")
    ap.add_argument("--footer", default="WASD 移动  ·  J 攻击  ·  ESC 暂停")
    ap.add_argument("--buttons", nargs="*", default=["开始游戏", "继续游戏", "设置", "退出"])
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--out", default="./out")
    ap.add_argument("--name", default="01-主菜单")
    ap.add_argument("--no-shot", action="store_true")
    ap.add_argument("--html", help="复用已有 HTML 设计稿（任意风格），脚本只做留档与截图")
    ap.add_argument("--css", help="外部 CSS 文件，原样替换内置像素风样式")
    args = ap.parse_args()

    palette = dict(PALETTE)
    if args.brief:
        with open(args.brief, encoding="utf-8") as f:
            brief = json.load(f)
        args.title = brief.get("title", args.title)
        args.subtitle = brief.get("style", args.subtitle)
        args.buttons = brief.get("ui_list") or args.buttons
        colors = brief.get("palette") or {}
        for k in palette:
            if k in colors:
                palette[k] = colors[k]

    os.makedirs(args.out, exist_ok=True)
    html_path = os.path.join(args.out, args.name + ".html")

    if args.html:
        if not os.path.exists(args.html):
            print("[错误] 找不到 --html 指定的文件：" + args.html)
            return 1
        shutil.copyfile(args.html, html_path)
        print("[HTML] 复用自写设计稿 -> " + html_path)
    else:
        css_override = None
        if args.css:
            if not os.path.exists(args.css):
                print("[错误] 找不到 --css 指定的文件：" + args.css)
                return 1
            with open(args.css, encoding="utf-8") as f:
                css_override = f.read()
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(build_html(args, palette, css_override))
        print("[HTML] " + html_path)

    if args.no_shot:
        return 0
    browser = find_browser()
    if not browser:
        print("[提示] 未找到 Edge / Chrome，PNG 未生成；可用 --no-shot 只保留 HTML。")
        return 0
    png_path = os.path.join(args.out, args.name + ".png")
    if screenshot(browser, html_path, png_path, args.width, args.height):
        print("[PNG] " + png_path)
    else:
        print("[提示] 截图未成功，HTML 仍可用。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
