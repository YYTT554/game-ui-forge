// Pixso Plugin API 手工复刻示例：可编辑分层，不是贴一张图。
// 用法：把本文件内容通过 eval_script 传给本地/远程 Pixso MCP。
// 规则：脚本写到 .js 文件再执行，不要内联到 shell 命令行（引号会被吃掉）。

function solid(hex, alpha) {
  const h = hex.replace('#', '');
  return [{
    type: 'SOLID',
    color: {
      r: parseInt(h.slice(0, 2), 16) / 255,
      g: parseInt(h.slice(2, 4), 16) / 255,
      b: parseInt(h.slice(4, 6), 16) / 255
    },
    opacity: alpha === undefined ? 1 : alpha
  }];
}

function rect(parent, name, x, y, w, h, color, alpha) {
  const n = pixso.createRectangle();
  n.name = name;
  n.resize(w, h);
  n.x = x; n.y = y;
  n.fills = color ? solid(color, alpha) : [];
  parent.appendChild(n);
  return n;
}

function text(parent, name, str, x, y, w, h, size, color, align) {
  const n = pixso.createText();
  n.name = name;
  n.characters = str;
  n.fontSize = size;
  n.fills = solid(color);
  n.resize(w, h);
  n.x = x; n.y = y;
  if (align) n.textAlignHorizontal = align;
  parent.appendChild(n);
  return n;
}

const page = pixso.currentPage;
const root = pixso.createFrame();
root.name = '画板_主菜单';
root.resize(640, 360);
root.x = 0; root.y = 0;
root.fills = solid('#0A0910');
page.appendChild(root);

rect(root, '石砖墙背景', 0, 0, 640, 312, '#24212E');
rect(root, '地面石阶', 0, 312, 640, 48, '#332F3F');
rect(root, '拱门_外', 208, 0, 224, 96, '#050408');
rect(root, '拱门_内', 220, 4, 200, 84, '#100D16');
rect(root, '火把_左', 72, 96, 16, 40, '#E8792B');
rect(root, '火把_右', 552, 96, 16, 40, '#E8792B');
text(root, '标题_深渊地牢', '深渊地牢', 220, 96, 200, 40, 28, '#D4AF37', 'CENTER');
text(root, '副标题_ABYSS', 'ABYSS DUNGEON', 220, 140, 200, 14, 10, '#8A8272', 'CENTER');

const btn = rect(root, '按钮_开始游戏', 220, 176, 200, 32, '#8A6D1F');
text(btn, '文字_开始游戏', '开始游戏', 0, 8, 200, 16, 13, '#E8DCC0', 'CENTER');
rect(root, '按钮_设置', 220, 216, 200, 32, '#24212E');
text(root, '文字_设置', '设置', 220, 224, 200, 16, 13, '#E8DCC0', 'CENTER');

// 写完用 get_node_dsl 核对节点数与类型，用 get_screenshot 做视觉复核。
