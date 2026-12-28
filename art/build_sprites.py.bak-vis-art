#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 art/sprites.json —— 五行 5 只 32x32 像素精灵（字符网格 + 调色盘）。

用图元（多边形/椭圆/线段）程序化构图，再做 1px 描边 + 左上轮廓高光，
输出与 index.html 里 spriteDataURL 完全同构的「字符网格 + palette」数据。

调色盘角色：1=深色描边 2=主体色 3=高光 4=眼白 5=点缀

用法:
    python build_sprites.py          # 只写 art/sprites.json
    python build_sprites.py --png    # 额外渲染 art/preview.png 供肉眼验收
"""
import json
import math
import os
import sys

N = 32  # 画布边长
ANCHOR = (16, 30)  # 底部居中锚点：脚底落在 y=30 基线，水平中心 x=16

# ---------------------------------------------------------------- 画布与图元


class Canvas:
    def __init__(self):
        self.g = [['.'] * N for _ in range(N)]

    def px(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.g[y][x] = c

    def get(self, x, y):
        if 0 <= x < N and 0 <= y < N:
            return self.g[y][x]
        return '.'

    def ell(self, cx, cy, rx, ry, c, rot=0.0):
        """旋转椭圆填充。rot 弧度，屏幕坐标 y 向下。"""
        ca, sa = math.cos(-rot), math.sin(-rot)
        for y in range(N):
            for x in range(N):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u = dx * ca - dy * sa
                v = dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly(self, pts, c):
        """射线法填充多边形（顶点按顺序给出）。"""
        n = len(pts)
        for y in range(N):
            for x in range(N):
                px, py = x + 0.5, y + 0.5
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if (yi > py) != (yj > py):
                        xt = xi + (py - yi) * (xj - xi) / (yj - yi)
                        if px < xt:
                            inside = not inside
                    j = i
                if inside:
                    self.px(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
        for i in range(steps + 1):
            t = i / steps
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            if w == 1:
                self.px(x, y, c)
            else:
                self.rect(x - (w - 1), y - (w - 1), x, y, c)

    def eye(self, x, y, w=3, h=3):
        """眼睛：4=眼白，1=瞳孔贴在右下角（形成 3/4 视线）。"""
        self.rect(x, y, x + w - 1, y + h - 1, '4')
        self.rect(x + w - 2, y + h - 2, x + w - 1, y + h - 1, '1')

    # ------------------------------------------------------------- 后处理
    def rim(self, ch='3', top=2, left=1):
        """左上轮廓高光：沿每列最上方 / 每行最左侧的非空像素打亮。"""
        for x in range(N):
            ys = [y for y in range(N) if self.g[y][x] not in '.1']
            for y in ys[:top]:
                self.g[y][x] = ch
        for y in range(N):
            xs = [x for x in range(N) if self.g[y][x] not in '.1']
            for x in xs[:left]:
                self.g[y][x] = ch

    def outline(self):
        """对所有非空像素做 8 邻域 1px 描边（只填 '.' 位置，不覆盖内部细节）。"""
        body = [(x, y) for y in range(N) for x in range(N) if self.g[y][x] not in '.1']
        for x, y in body:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < N and 0 <= ny < N and self.g[ny][nx] == '.':
                        self.g[ny][nx] = '1'

    def rows(self):
        return [''.join(r) for r in self.g]

    def bbox(self):
        xs, ys = [], []
        for y in range(N):
            for x in range(N):
                if self.g[y][x] != '.':
                    xs.append(x)
                    ys.append(y)
        if not xs:
            return None
        return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------- 五只精灵


def metal():
    """金甲兽：直立铁甲小兽 —— 方头 + 三尖角 + 肩甲 + 铁爪。"""
    cv = Canvas()
    # 头顶三尖角（中间高、两侧短）
    cv.poly([(16, 1), (18, 8), (14, 8)], '2')
    cv.poly([(16, 2), (17, 5), (15, 5)], '5')
    # 头两侧上挑的尖角
    cv.poly([(12, 6), (9, 1), (9, 9)], '2')
    cv.poly([(20, 6), (23, 1), (23, 9)], '2')
    cv.px(9, 2, '5')
    cv.px(23, 2, '5')
    # 面甲棱角（头部两侧的斜切护颊）
    cv.poly([(10, 10), (12, 9), (11, 15)], '3')
    cv.poly([(22, 10), (20, 9), (21, 15)], '3')
    # 头（六边形，下颌收窄）
    cv.poly([(12, 5), (20, 5), (22, 10), (21, 16), (18, 18), (14, 18), (11, 16), (10, 10)], '2')
    # 躯干
    cv.poly([(12, 17), (20, 17), (22, 22), (20, 26), (12, 26), (10, 22)], '2')
    # 双臂
    cv.rect(8, 18, 10, 22, '2')
    cv.rect(22, 18, 24, 22, '2')
    cv.line(11, 18, 11, 22, '1')
    cv.line(21, 18, 21, 22, '1')
    # 铁爪（拳头 + 三指缝）
    cv.rect(7, 22, 11, 26, '2')
    cv.rect(21, 22, 25, 26, '2')
    cv.line(7, 24, 11, 24, '1')
    cv.line(21, 24, 25, 24, '1')
    cv.px(9, 26, '1')
    cv.px(23, 26, '1')
    # 双腿 + 脚
    cv.rect(12, 26, 15, 29, '2')
    cv.rect(17, 26, 20, 29, '2')
    cv.line(12, 29, 15, 29, '1')
    cv.line(17, 29, 20, 29, '1')
    # 高光
    cv.rim(top=1)
    # 肩甲（点缀色小块，强调金属棱角）
    cv.rect(8, 17, 11, 19, '5')
    cv.rect(21, 17, 24, 19, '5')
    # 胸甲小 V
    cv.line(14, 20, 16, 22, '5')
    cv.line(18, 20, 16, 22, '5')
    # 面：眼 + 口
    cv.eye(12, 10, 3, 3)
    cv.eye(18, 10, 3, 3)
    cv.line(14, 16, 18, 16, '1')
    cv.px(16, 15, '1')
    return cv


def wood():
    """木芽灵：蛋形身体 + 双叶耳 + 藤蔓尾巴。"""
    cv = Canvas()
    # 身体（蛋形，下宽上窄）
    cv.ell(16, 19, 7.5, 8.5, '2')
    # 叶耳（窄长叶片，向上外斜张，根部压在头顶）
    cv.ell(10, 6.5, 2.3, 5.2, '2', rot=0.55)
    cv.ell(22, 6.5, 2.3, 5.2, '2', rot=-0.55)
    # 叶脉
    cv.line(11, 11, 8, 2, '1')
    cv.line(21, 11, 24, 2, '1')
    # 头顶嫩芽
    cv.line(16, 10, 16, 4, '2')
    cv.ell(18, 4.5, 2.4, 1.6, '5')
    # 藤蔓尾巴（细长藤，末端两片叶）
    cv.line(23, 24, 26, 22, '2')
    cv.line(26, 22, 28, 19, '2')
    cv.ell(26.5, 22.5, 1.7, 1.7, '2')
    cv.ell(28, 18.5, 1.7, 2.1, '5', rot=-0.6)
    # 高光
    cv.rim()
    # 面（微笑）
    cv.eye(11, 15, 3, 3)
    cv.eye(18, 15, 3, 3)
    cv.rect(15, 21, 17, 21, '1')
    cv.px(14, 20, '1')
    cv.px(18, 20, '1')
    # 脚
    cv.rect(10, 26, 13, 28, '2')
    cv.rect(18, 26, 21, 28, '2')
    return cv


def water():
    """水泡鱼：圆润泡泡身 + 扇形尾鳍 + 气泡。"""
    cv = Canvas()
    # 尾鳍（右侧扇形）
    cv.poly([(22, 15), (29, 11), (29, 24), (22, 21)], '5')
    cv.poly([(22, 17), (27, 14), (27, 22), (22, 20)], '2')
    # 身体（圆润泡泡）
    cv.ell(14.5, 19, 8.5, 8, '2')
    # 背鳍
    cv.poly([(13, 11), (17, 8), (18, 12)], '5')
    # 腹鳍
    cv.poly([(7, 24), (11, 24), (8, 28)], '5')
    # 高光
    cv.rim()
    # 气泡
    cv.ell(25, 6, 1.9, 1.9, '5')
    cv.ell(28, 3, 1.2, 1.2, '5')
    # 面（微笑）
    cv.eye(9, 16, 3, 3)
    cv.eye(16, 16, 3, 3)
    cv.rect(12, 22, 15, 22, '1')
    cv.px(11, 21, '1')
    cv.px(16, 21, '1')
    return cv


def fire():
    """火兔：长耳 + 圆身 + 火焰尾。"""
    cv = Canvas()
    # 耳朵（细长，略外张）
    cv.ell(11, 8, 2.7, 5.8, '2', rot=0.22)
    cv.ell(21, 8, 2.7, 5.8, '2', rot=-0.22)
    cv.ell(11, 8.5, 1.1, 3.2, '5', rot=0.22)
    cv.ell(21, 8.5, 1.1, 3.2, '5', rot=-0.22)
    # 火焰尾（右侧三瓣火苗）
    cv.poly([(23, 27), (27, 21), (26, 25), (30, 22), (27, 28), (23, 28)], '5')
    cv.poly([(23, 27), (26, 23), (25, 27), (23, 28)], '2')
    # 身体
    cv.ell(15.5, 19, 8, 7.5, '2')
    # 高光
    cv.rim()
    # 面
    cv.eye(10, 17, 3, 3)
    cv.eye(17, 17, 3, 3)
    cv.rect(14, 22, 16, 22, '1')   # 嘴
    cv.px(16, 21, '1')
    # 脚
    cv.rect(10, 26, 13, 28, '2')
    cv.rect(18, 26, 21, 28, '2')
    return cv


def earth():
    """土壳龟：宽穹顶石壳 + 甲片纹 + 探出的头。"""
    cv = Canvas()
    # 石壳穹顶（先画壳，再把底部削平成壳沿）
    cv.ell(16, 17, 10, 8.5, '2')
    for y in range(19, N):
        for x in range(N):
            if cv.g[y][x] == '2':
                cv.g[y][x] = '.'
    cv.rect(6, 18, 26, 20, '2')      # 壳沿（平底、厚边）
    cv.line(6, 20, 26, 20, '1')      # 壳底暗边，压出体积
    # 四肢（壳沿下方）
    cv.rect(8, 21, 11, 25, '2')
    cv.rect(21, 21, 24, 25, '2')
    cv.line(8, 25, 11, 25, '1')
    cv.line(21, 25, 24, 25, '1')
    # 尾巴
    cv.poly([(27, 19), (30, 21), (27, 22)], '2')
    # 头（探出壳左外侧）
    cv.ell(6, 22.5, 4.4, 3.8, '2')
    # 高光
    cv.rim(top=1)
    # 甲片纹（深色缝：把壳分成甲板）
    for x in (12, 20):
        cv.line(x, 9, x, 17, '1')
    cv.line(7, 13, 25, 13, '1')
    # 苔藓点缀
    cv.px(14, 15, '5')
    cv.px(18, 11, '5')
    cv.px(9, 19, '5')
    cv.px(24, 19, '5')
    # 颈线：把头和壳分开
    cv.line(10, 20, 10, 25, '1')
    # 面
    cv.rect(3, 20, 4, 22, '4')
    cv.px(4, 22, '1')
    cv.rect(1, 24, 4, 24, '1')       # 嘴
    return cv


SPRITES = [
    {
        'id': 'metal', 'name': '金甲兽', 'element': '金',
        'palette': {'1': '#1f2937', '2': '#94a3b8', '3': '#e2e8f0', '4': '#ffffff', '5': '#fbbf24'},
        'build': metal,
    },
    {
        'id': 'wood', 'name': '木芽灵', 'element': '木',
        'palette': {'1': '#14532d', '2': '#4ade80', '3': '#bbf7d0', '4': '#ffffff', '5': '#facc15'},
        'build': wood,
    },
    {
        'id': 'water', 'name': '水泡鱼', 'element': '水',
        'palette': {'1': '#0c4a6e', '2': '#38bdf8', '3': '#bae6fd', '4': '#ffffff', '5': '#67e8f9'},
        'build': water,
    },
    {
        'id': 'fire', 'name': '火兔', 'element': '火',
        'palette': {'1': '#7c2d12', '2': '#f97316', '3': '#fdba74', '4': '#ffffff', '5': '#fde047'},
        'build': fire,
    },
    {
        'id': 'earth', 'name': '土壳龟', 'element': '土',
        'palette': {'1': '#3b2a16', '2': '#b07d3f', '3': '#e8cfa4', '4': '#ffffff', '5': '#7fa64a'},
        'build': earth,
    },
]


HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>五行精灵预览 · 32×32</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 28px 20px 48px; background: #0f1117; color: #e5e7eb;
         font-family: "Segoe UI", system-ui, -apple-system, "Microsoft YaHei", sans-serif; }
  h1 { font-size: 20px; margin: 0 0 6px; letter-spacing: .5px; }
  .sub { color: #8b93a7; font-size: 13px; margin: 0 0 24px; line-height: 1.6; }
  .grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
  .card { background: #161a24; border: 1px solid #262c3a; border-radius: 14px; padding: 16px; }
  .head { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
  .name { font-size: 17px; font-weight: 600; }
  .tag { font-size: 12px; padding: 2px 9px; border-radius: 999px; border: 1px solid currentColor; }
  .sizes { display: flex; align-items: flex-end; gap: 24px; }
  figure { margin: 0; text-align: center; }
  canvas { image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 6px;
           background: repeating-conic-gradient(#1b202c 0% 25%, #131721 0% 50%) 0 0 / 12px 12px; }
  figcaption { color: #8b93a7; font-size: 12px; margin-top: 6px; }
  .pal { display: flex; gap: 8px; margin-top: 16px; }
  .sw { display: flex; flex-direction: column; align-items: center; gap: 3px; }
  .chip { width: 22px; height: 22px; border-radius: 5px; border: 1px solid #00000066; }
  .key { font-size: 10px; color: #6b7280; }
  footer { margin-top: 28px; color: #6b7280; font-size: 12px; }
</style>
</head>
<body>
<h1>五行精灵 · 32×32 像素图预览</h1>
<p class="sub">数据内联自 art/sprites.json ｜ 用 &lt;canvas&gt; 按字符网格 + palette 逐像素绘制 ｜
两种尺寸 64px / 160px，均开启 image-rendering: pixelated ｜ 离线可用</p>
<div class="grid" id="grid"></div>
<footer>调色盘角色：1 描边 · 2 主体 · 3 高光 · 4 眼白 · 5 点缀</footer>
<script>
const SPRITES = /*__SPRITES_DATA__*/null;
const N = 32;
const ELEMENT_COLOR = { '金': '#e2e8f0', '木': '#4ade80', '水': '#38bdf8', '火': '#fb923c', '土': '#d6a86a' };

function drawSprite(sp) {
  const cv = document.createElement('canvas');
  cv.width = N;
  cv.height = N;
  const ctx = cv.getContext('2d');
  for (let y = 0; y < N; y++) {
    const row = sp.grid[y] || '';
    for (let x = 0; x < N; x++) {
      const ch = row[x];
      if (!ch || ch === '.') continue;
      ctx.fillStyle = sp.palette[ch] || '#ff00ff';
      ctx.fillRect(x, y, 1, 1);
    }
  }
  return cv;
}

function sized(sp, px, label) {
  const fig = document.createElement('figure');
  const cv = drawSprite(sp);
  cv.style.width = px + 'px';
  cv.style.height = px + 'px';
  const cap = document.createElement('figcaption');
  cap.textContent = label;
  fig.append(cv, cap);
  return fig;
}

function card(sp) {
  const el = document.createElement('div');
  el.className = 'card';

  const head = document.createElement('div');
  head.className = 'head';
  const name = document.createElement('div');
  name.className = 'name';
  name.textContent = sp.name;
  const tag = document.createElement('div');
  tag.className = 'tag';
  tag.style.color = ELEMENT_COLOR[sp.element] || '#9ca3af';
  tag.textContent = sp.element + ' 属性';
  head.append(name, tag);

  const sizes = document.createElement('div');
  sizes.className = 'sizes';
  sizes.append(sized(sp, 64, '64px'), sized(sp, 160, '160px'));

  const pal = document.createElement('div');
  pal.className = 'pal';
  Object.keys(sp.palette).sort().forEach(function (k) {
    const sw = document.createElement('div');
    sw.className = 'sw';
    const chip = document.createElement('div');
    chip.className = 'chip';
    chip.style.background = sp.palette[k];
    chip.title = k + ' = ' + sp.palette[k];
    const key = document.createElement('div');
    key.className = 'key';
    key.textContent = k;
    sw.append(chip, key);
    pal.append(sw);
  });

  el.append(head, sizes, pal);
  return el;
}

const grid = document.getElementById('grid');
SPRITES.forEach(function (sp) { grid.append(card(sp)); });
</script>
</body>
</html>
'''


def align_anchor(cv):
    """整数平移整个网格，让精灵落到规范锚点 (16, 30)。只位移不改造型。"""
    bb = cv.bbox()
    if bb is None:
        return (0, 0)
    x0, y0, x1, y1 = bb
    dx = int(round(ANCHOR[0] - (x0 + x1) / 2.0))
    dy = ANCHOR[1] - y1
    if dx == 0 and dy == 0:
        return (0, 0)
    before = sum(1 for y in range(N) for x in range(N) if cv.g[y][x] != '.')
    g = [['.'] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N:
                g[ny][nx] = cv.g[y][x]
    cv.g = g
    after = sum(1 for y in range(N) for x in range(N) if cv.g[y][x] != '.')
    assert before == after, '对齐裁掉了像素: %d -> %d' % (before, after)
    return (dx, dy)


def build_all():
    out = []
    for sp in SPRITES:
        cv = sp['build']()
        cv.outline()
        d = align_anchor(cv)
        rows = cv.rows()
        assert len(rows) == N and all(len(r) == N for r in rows), sp['id']
        out.append({
            'id': sp['id'], 'name': sp['name'], 'element': sp['element'],
            'anchor': list(ANCHOR),
            'palette': sp['palette'], 'grid': rows,
        })
    return out


def render_png(sprites, path, scale=8, gap=8):
    """用 Pillow 把 5 只画成一张对比图，供肉眼验收（非交付物）。"""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print('[skip] Pillow 未安装，跳过 PNG 渲染')
        return
    cw = N * scale
    W = len(sprites) * cw + (len(sprites) + 1) * gap
    H = cw + 2 * gap
    img = Image.new('RGB', (W, H), (18, 20, 28))
    d = ImageDraw.Draw(img)
    for i, sp in enumerate(sprites):
        ox = gap + i * (cw + gap)
        for y in range(N):
            for x in range(N):
                ch = sp['grid'][y][x]
                if ch == '.':
                    continue
                d.rectangle([ox + x * scale, gap + y * scale,
                             ox + x * scale + scale - 1, gap + y * scale + scale - 1],
                            fill=sp['palette'][ch])
        d.rectangle([ox, gap, ox + cw - 1, gap + cw - 1], outline=(60, 64, 80))
    img.save(path)
    print('[png] ->', path)


def render_html(sprites, path):
    """把精灵数据内联进单文件预览页（不依赖网络）。"""
    data = json.dumps(sprites, ensure_ascii=False, indent=2)
    html = HTML_TEMPLATE.replace('/*__SPRITES_DATA__*/null', data)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('[html] ->', path)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    here = os.path.dirname(os.path.abspath(__file__))
    sprites = build_all()
    for sp, meta in zip(sprites, SPRITES):
        cv = Canvas()
        cv.g = [list(r) for r in sp['grid']]
        bb = cv.bbox()
        print('%-6s bbox=%s bottom=%d cx=%.1f anchor=%s' %
              (sp['id'], bb, bb[3], (bb[0] + bb[2]) / 2.0, ANCHOR))
    path = os.path.join(here, 'sprites.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(sprites, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('->', path)
    if '--png' in sys.argv:
        render_png(sprites, os.path.join(here, 'preview.png'))
    if '--html' in sys.argv:
        render_html(sprites, os.path.join(here, 'preview.html'))


if __name__ == '__main__':
    main()
