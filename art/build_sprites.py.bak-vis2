#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 art/sprites.json —— 五行 5 只 32x32 像素精灵（字符网格 + 调色盘）。

VIS-ART 版画法：用行区间（spans）+ 椭圆/多边形直接搭出剪影，再做
1px **四邻域** 外描边（不用 8 邻域，避免斜边被描成 2px 厚、发灰发糊）
+ 左上轮廓高光，输出与 index.html 里 spriteDataURL 完全同构的
「字符网格 + palette」数据。

硬规则（验收对应 verify.py）：
  - 每只固定 5 色：1=深色描边 2=主体色 3=高光 4=眼白 5=点缀（契约不变，index.html 渲染器按 palette 通用取色）
  - 眼睛统一 4×3、统一视平线 EYE_Y=15（占 15~17 行），五只并排五官齐
  - 脚底基线 y=30、水平中心 x≈16（锚点 (16,30)），四周留边 ≥1px

用法:
    python build_sprites.py          # 只写 art/sprites.json
    python build_sprites.py --png    # 额外渲染 art/preview.png 供肉眼验收
    python build_sprites.py --html   # 额外渲染 art/preview.html
"""
import json
import math
import os
import sys

N = 32  # 画布边长
ANCHOR = (16, 30)  # 底部居中锚点：脚底落在 y=30 基线，水平中心 x=16
EYE_Y = 15  # 五只精灵统一视平线：眼睛起始行（3 行高，占 15~17）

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

    def spans(self, rows, ch='2'):
        """按行区间填充：rows 为 (y, x0, x1)，闭区间，一行可给多段。"""
        for (y, x0, x1) in rows:
            for x in range(x0, x1 + 1):
                self.px(x, y, ch)

    def eye(self, x, y=EYE_Y, w=4, h=3):
        """大眼 4×3：上排 4 格眼白，下两排中央 2×2 瞳孔（3/4 视线朝右下）。
        五只精灵统一尺寸与视平线（EYE_Y），保证并排时五官齐。"""
        for j in range(h):
            for i in range(w):
                ch = '1' if (j >= 1 and 0 < i < w - 1) else '4'
                self.px(x + i, y + j, ch)

    # ------------------------------------------------------------- 后处理
    def rim(self, ch='3', top=1, left=1):
        """左上轮廓高光：沿每列最上方 / 每行最左侧的非空像素打亮 1px。"""
        for x in range(N):
            ys = [y for y in range(N) if self.g[y][x] not in '.1']
            for y in ys[:top]:
                self.g[y][x] = ch
        for y in range(N):
            xs = [x for x in range(N) if self.g[y][x] not in '.1']
            for x in xs[:left]:
                self.g[y][x] = ch

    def outline(self):
        """1px 深色外轮廓：只填与主体**正交**相邻的透明像素。
        不用 8 邻域（那会把斜边描成 2px 厚、发灰发糊），保证轮廓干净、不半透明。"""
        body = [(x, y) for y in range(N) for x in range(N) if self.g[y][x] not in '.1']
        for x, y in body:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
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
    """金甲兽：方头 + 三尖角 + 肩甲 + 铁爪，冷金钢色硬边高光。"""
    cv = Canvas()
    cv.spans([
        # 中央尖角
        (2, 15, 16), (3, 15, 16), (4, 14, 17), (5, 14, 17), (6, 13, 18),
        # 两侧上挑尖角
        (3, 6, 7), (4, 5, 8), (5, 5, 9), (6, 6, 10),
        (3, 24, 25), (4, 23, 26), (5, 22, 26), (6, 21, 25),
        # 方头（六边形，下颌收窄）
        (7, 10, 21), (8, 9, 22), (9, 8, 23), (10, 8, 23), (11, 8, 23),
        (12, 8, 23), (13, 8, 23), (14, 8, 23), (15, 8, 23), (16, 8, 23),
        (17, 8, 23), (18, 8, 23),
        # 肩甲 + 手臂
        (19, 5, 26), (20, 4, 27), (21, 4, 27), (22, 5, 26), (23, 7, 24),
        # 躯干
        (24, 8, 23), (25, 8, 23), (26, 9, 22),
        # 腿 + 铁脚
        (27, 10, 14), (28, 9, 14), (29, 9, 14),
        (27, 17, 21), (28, 17, 22), (29, 17, 22),
    ], '2')
    cv.rim()
    # 面甲：眉棱横缝 + 两侧护颊（硬边棱角）
    cv.spans([(13, 10, 21)], '1')
    cv.spans([(14, 10, 10), (15, 10, 10), (16, 10, 10)], '1')
    cv.spans([(14, 21, 21), (15, 21, 21), (16, 21, 21)], '1')
    # 钢色高光（硬边斜条）
    cv.spans([(9, 11, 13), (10, 10, 11), (11, 10, 10)], '3')
    # 金色点缀：角尖 + 肩甲板 + 胸标
    cv.spans([(2, 15, 16), (3, 15, 16)], '5')
    cv.spans([(3, 6, 7), (3, 24, 25)], '5')
    cv.spans([(20, 4, 7), (21, 4, 7), (20, 24, 27), (21, 24, 27)], '5')
    cv.spans([(22, 15, 16), (23, 14, 17)], '5')
    cv.eye(9)
    cv.eye(19)
    return cv


def wood():
    """木芽灵：三叶冠（两片大叶耳 + 头顶嫩芽）+ 蛋形身体 + 藤叶 + 花苞。"""
    cv = Canvas()
    cv.spans([
        # 左右大叶耳
        (2, 7, 9), (3, 6, 10), (4, 5, 10), (5, 5, 11), (6, 6, 11),
        (7, 7, 11), (8, 8, 11), (9, 9, 12),
        (2, 22, 24), (3, 21, 25), (4, 21, 26), (5, 20, 26), (6, 20, 25),
        (7, 20, 24), (8, 20, 23), (9, 19, 22),
        # 头顶嫩芽
        (6, 15, 16), (7, 14, 17), (8, 14, 17), (9, 13, 18),
        # 蛋形身体
        (10, 9, 22), (11, 9, 22), (12, 8, 23), (13, 8, 23), (14, 8, 23),
        (15, 8, 23), (16, 8, 23), (17, 8, 23), (18, 8, 23), (19, 8, 23),
        (20, 9, 22), (21, 9, 22), (22, 10, 21), (23, 10, 21),
        (24, 11, 20), (25, 12, 19), (26, 13, 18),
        # 脚
        (27, 12, 15), (28, 11, 15), (29, 11, 15),
        (27, 17, 20), (28, 17, 21), (29, 17, 21),
    ], '2')
    cv.rim()
    # 叶脉（深色细线，给叶片结构）
    cv.spans([(4, 8, 8), (5, 8, 8)], '1')
    cv.spans([(4, 23, 23), (5, 23, 23)], '1')
    # 藤叶（右下，搭在身体右缘，不悬空）
    cv.spans([(20, 23, 25), (21, 23, 26), (22, 23, 25)], '2')
    # 花苞（头顶）+ 藤叶尖
    cv.spans([(11, 15, 16), (12, 15, 16)], '5')
    cv.spans([(21, 25, 26), (22, 25, 26)], '5')
    # 微笑
    cv.spans([(19, 14, 14), (19, 17, 17)], '1')
    cv.spans([(20, 15, 16)], '1')
    cv.eye(9)
    cv.eye(19)
    return cv


def water():
    """水泡鱼（侧面）：圆润流体身 + 上翘尾鳍（V 缺口）+ 背鳍 + 气泡，青蓝色系。"""
    cv = Canvas()
    # 尾鳍（右侧扇形带 V 缺口，逐行搭到身体右缘）
    cv.spans([
        (15, 17, 22), (16, 18, 23), (17, 18, 24), (18, 18, 26), (19, 18, 25),
        (20, 18, 23), (21, 18, 22), (22, 18, 23), (23, 18, 25), (24, 18, 26),
        (25, 17, 25), (26, 16, 23),
    ], '5')
    # 背鳍（底部压进身体顶行，不留黑缝）
    cv.spans([(9, 12, 14), (10, 11, 15), (11, 10, 16), (12, 10, 16)], '5')
    # 圆润身体
    cv.ell(12.0, 20.5, 6.5, 8.0, '2')
    # 底鳍（把脚底基线压到 y=29）
    cv.spans([(28, 9, 13), (29, 9, 13)], '2')
    cv.rim()
    # 腹部亮面
    cv.spans([(24, 10, 15), (25, 11, 14)], '3')
    # 气泡
    cv.ell(16.0, 4.5, 1.7, 1.7, '5')
    cv.ell(20.0, 8.0, 1.2, 1.2, '5')
    # 嘴
    cv.spans([(20, 7, 8)], '1')
    cv.eye(8)
    return cv


def fire():
    """火苗兽：三舌火焰剪影 + 圆身 + 黄芯 + 小脚，橙红主色。"""
    cv = Canvas()
    cv.spans([
        # 主火舌（尖顶，两侧深 V 凹口，3 米外就能认出火）
        (2, 15, 16), (3, 14, 17), (4, 14, 17), (5, 13, 18), (6, 13, 18),
        (7, 12, 19), (8, 12, 19), (9, 11, 20),
        # 左火舌（向上左斜挑）
        (4, 6, 7), (5, 5, 8), (6, 5, 9), (7, 6, 10), (8, 7, 10), (9, 8, 10),
        # 右火舌（向上右斜挑）
        (5, 23, 25), (6, 22, 26), (7, 22, 26), (8, 21, 25), (9, 21, 23),
        # 主体
        (10, 9, 22), (11, 8, 23),
        (12, 8, 23), (13, 8, 23), (14, 8, 23), (15, 8, 23),
        (16, 8, 23), (17, 8, 23), (18, 8, 23),
        (19, 9, 22), (20, 9, 22), (21, 10, 21), (22, 10, 21),
        (23, 11, 20), (24, 12, 19), (25, 13, 18), (26, 14, 17),
        # 小脚
        (27, 11, 14), (28, 11, 14), (29, 11, 14),
        (27, 17, 20), (28, 17, 20), (29, 17, 20),
    ], '2')
    cv.rim()
    # 内焰芯（黄）+ 主舌内焰尖
    cv.spans([(19, 15, 16), (20, 14, 17), (21, 13, 18), (22, 13, 18), (23, 14, 17)], '5')
    cv.spans([(3, 15, 16), (4, 15, 16), (5, 15, 16)], '5')
    # 嘴
    cv.spans([(18, 15, 16)], '1')
    cv.eye(9)
    cv.eye(19)
    return cv


def earth():
    """土壳龟（侧面）：棕色穹顶石壳（浅色壳沿 + 硬边高光 + 苔藓）+ 浅色头 + 两条粗腿。"""
    cv = Canvas()
    # 石壳穹顶
    cv.spans([(6, 15, 20), (7, 13, 22), (8, 12, 23), (9, 11, 24), (10, 10, 25),
              (11, 9, 26), (12, 9, 27), (13, 8, 27), (14, 8, 28), (15, 8, 28),
              (16, 8, 28), (17, 8, 28), (18, 8, 28), (19, 8, 28), (20, 8, 28),
              (21, 8, 28), (22, 8, 28)], '2')
    # 壳沿（浅色石唇，压出厚重感）
    cv.spans([(23, 8, 28), (24, 8, 28)], '3')
    # 浅色头（探出壳左前方）
    cv.spans([(10, 6, 10), (11, 5, 11), (12, 4, 12), (13, 3, 12), (14, 3, 12),
              (15, 3, 12), (16, 3, 12), (17, 3, 12), (18, 4, 11), (19, 5, 10)], '3')
    # 两条粗腿（脚掌加宽，站得稳）
    cv.spans([(25, 12, 16), (26, 11, 16), (27, 11, 16), (28, 10, 16), (29, 10, 16),
              (25, 21, 25), (26, 21, 26), (27, 21, 26), (28, 21, 27), (29, 21, 27)], '2')
    cv.rim()
    # 壳面硬边高光（左上受光，石质感）
    cv.spans([(9, 13, 16), (10, 12, 14), (11, 11, 12), (12, 11, 11)], '3')
    # 苔藓
    cv.spans([(11, 19, 21), (12, 19, 20)], '5')
    cv.spans([(19, 25, 27), (20, 25, 26)], '5')
    # 颈线：把头与壳分开（深色细线）
    cv.spans([(12, 13, 13), (13, 13, 13), (14, 13, 13), (15, 13, 13), (16, 13, 13),
              (17, 13, 13), (18, 13, 13), (19, 13, 13)], '1')
    # 嘴
    cv.spans([(18, 7, 8)], '1')
    cv.eye(4, 15)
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
