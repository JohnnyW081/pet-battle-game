#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 art/sprites.json —— 五行 5 只 32x32 像素精灵（字符网格 + 调色盘）。

VIS2 v3 版画法（用户 2026-12-29 拍板的火系样例比例）：
  大圆头 + 矮胖身 + 4x4 大眼 + 头顶三瓣尖冠（属性特征）+ 右侧尾/鳍。
  用行区间（spans）直接搭剪影，再做 1px **四邻域** 外描边
  （不用 8 邻域，避免斜边被描成 2px 厚、发灰发糊）+ 左上轮廓高光。

硬规则（验收对应 verify.py）：
  - 每只固定 5 色：1=深色描边 2=主体色 3=高光 4=眼白 5=点缀（契约不变，
    index.html 渲染器按 palette 通用取色，UIworker 后续内联）
  - 眼睛统一 4x4、视平线 y=14~17，五只并排五官齐
  - 锚点 (16,30)：脚底基线 y=30、**脚底行中心** x≈16（用脚底行对齐，
    不用 bbox 中心 —— 尾巴/鳍会把 bbox 中心带偏），四周留边 ≥1px

用法:
    python build_sprites.py            # 只写 art/sprites.json
    python build_sprites.py --png      # 额外渲染 art/preview.png
    python build_sprites.py --html     # 额外渲染 art/preview.html
"""
import json
import math
import os
import sys

N = 32  # 画布边长
ANCHOR = (16, 30)  # 锚点：脚底基线 y=30、水平中心 x=16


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
        ca, sa = math.cos(-rot), math.sin(-rot)
        for y in range(N):
            for x in range(N):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u = dx * ca - dy * sa
                v = dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly(self, pts, c):
        n = len(pts)
        for y in range(N):
            for x in range(N):
                px_, py = x + 0.5, y + 0.5
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if (yi > py) != (yj > py):
                        if px_ < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi:
                            inside = not inside
                    j = i
                if inside:
                    self.px(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        steps = max(abs(x1 - x0), abs(y1 - y0)) + 1
        for i in range(steps):
            t = i / max(steps - 1, 1)
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            self.px(x, y, c)

    def spans(self, y, x0, x1, c='2'):
        """行区间填充（闭区间）。"""
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def eye(self, x, y, w=4, h=4):
        """4x4 大眼：眼白 4 + 瞳孔 1（内视）。五只统一尺寸与视平线。"""
        for j in range(h):
            for i in range(w):
                ch = '1' if (j in (1, 2) and i == 1) else '4'
                self.px(x + i, y + j, ch)

    def rim(self, ch='3', top=1, left=1):
        """左上轮廓高光：每列最上方 / 每行最左侧的非空像素打亮 1px。"""
        for x in range(N):
            ys = [y for y in range(N) if self.g[y][x] not in '.1']
            for y in ys[:top]:
                self.g[y][x] = ch
        for y in range(N):
            xs = [x for x in range(N) if self.g[y][x] not in '.1']
            for x in xs[:left]:
                self.g[y][x] = ch

    def outline(self):
        """1px 深色外轮廓：只填与主体**正交**相邻的透明像素（四邻域）。"""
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


# ---------------------------------------------------------------- 通用结构
# 五只共用同一套头/身/脚/眼/嘴（火系样例 v3 的比例），只变头顶冠与尾。

HEAD = {10: (11, 20), 11: (9, 22), 12: (8, 23), 13: (8, 23), 14: (7, 24),
        15: (7, 24), 16: (7, 24), 17: (7, 24), 18: (8, 23), 19: (8, 23),
        20: (10, 21)}
BODY = {20: (10, 21), 21: (10, 21), 22: (10, 21), 23: (10, 21), 24: (10, 21),
        25: (10, 21), 26: (10, 21), 27: (11, 20), 28: (11, 20)}
# 脚底行 y=30 的中心 = (12+19)/2 = 15.5（锚点 16±1）
FEET = [(28, 12, 15), (28, 16, 19), (29, 12, 15), (29, 16, 19)]
# 4x4 眼：视平线 y=14~17，cols 9~12 / 19~22；瞳孔内视（col 10 / 21, rows 15~16）
EYES = [(14, 9, 12), (14, 19, 22), (15, 9, 12), (15, 19, 22),
        (16, 9, 12), (16, 19, 22), (17, 9, 12), (17, 19, 22)]
PUPILS = [(15, 10), (16, 10), (15, 21), (16, 21)]
MOUTH = (21, 15)
# 左上受光高光（稀疏斜条，五只共用同一套位置）
HIGHLIGHT = [(10, 11), (10, 12), (11, 10), (11, 11), (12, 9), (12, 10),
              (13, 8), (13, 9), (14, 8), (14, 9), (15, 8), (15, 9),
              (21, 8), (22, 9), (23, 10)]


def draw_common(cv, c='2'):
    """头 + 身 + 脚 + 眼 + 嘴（主体色 c）。"""
    for y, (a, b) in HEAD.items():
        cv.spans(y, a, b, c)
    for y, (a, b) in BODY.items():
        cv.spans(y, a, b, c)
    for y, a, b in FEET:
        cv.spans(y, a, b, c)
    for y, a, b in EYES:
        cv.spans(y, a, b, '4')
    for y, x in PUPILS:
        cv.px(x, y, '1')
    cv.px(MOUTH[1], MOUTH[0], '1')
    for y, x in HIGHLIGHT:
        if cv.get(x, y) == c:
            cv.px(x, y, '3')


# ---------------------------------------------------------------- 三瓣尖冠（rows 2~9）
# 中央瓣 cols 12~19、两侧瓣 cols 8~11 / 20~23；与头 row 10 (cols 11~20) 相接。

CROWN_MAIN = [(3, 15, 16), (4, 14, 17), (5, 13, 18), (6, 13, 18),
              (7, 12, 19), (8, 12, 19), (9, 12, 19)]
CROWN_SIDE = [(4, 9, 10), (5, 8, 11), (6, 8, 11), (7, 8, 11),
              (8, 8, 11), (9, 8, 11)]


def draw_crown(cv, c='2'):
    for y, a, b in CROWN_MAIN:
        cv.spans(y, a, b, c)
    for y, a, b in CROWN_SIDE:
        cv.spans(y, a, b, c)
        cv.spans(y, 31 - b, 31 - a, c)


# ---------------------------------------------------------------- 尾（rows 17~25, cols 22~28）
TAIL = {18: (24, 26), 19: (23, 27), 20: (22, 28), 21: (22, 28), 22: (22, 27),
        23: (22, 26), 24: (23, 25), 25: (24, 24)}


def draw_tail(cv, c='2'):
    for y, (a, b) in TAIL.items():
        cv.spans(y, a, b, c)


# ---------------------------------------------------------------- 五只精灵


def fire():
    """火兔：三瓣尖火焰冠 + 黄焰芯 + 右侧焰尾（用户 2026-12-29 拍板的 v3 比例）。"""
    cv = Canvas()
    draw_crown(cv, '2')
    # 主焰黄芯
    for y, a, b in [(4, 15, 16), (5, 14, 17), (6, 14, 17), (7, 14, 17), (7, 15, 16), (8, 14, 17)]:
        cv.spans(y, a, b, '5')
    # 侧焰黄芯
    for y, a, b in [(4, 9, 10), (5, 9, 10), (6, 9, 10)]:
        cv.spans(y, a, b, '5')
        cv.spans(y, 31 - b, 31 - a, '5')
    draw_common(cv, '2')
    draw_tail(cv, '2')
    # 尾焰黄芯
    for x, y in [(25, 19), (25, 20), (24, 21), (26, 21), (24, 22), (25, 22),
                 (24, 23), (25, 23), (24, 24)]:
        cv.px(x, y, '5')
    return cv


def metal():
    """金甲兽：三尖角冠（金尖 + 钢色硬边高光）+ 金属 segmented 尾（金边）。"""
    cv = Canvas()
    draw_crown(cv, '2')
    # 角尖金（5）
    for y, a, b in [(3, 15, 16), (4, 15, 16), (5, 14, 17), (6, 14, 17)]:
        cv.spans(y, a, b, '5')
    for y, a, b in [(4, 9, 10), (5, 9, 10), (6, 9, 10)]:
        cv.spans(y, a, b, '5')
        cv.spans(y, 31 - b, 31 - a, '5')
    # 角面钢色硬边高光（3，左缘斜条）
    for y, a, b in [(7, 12, 13), (8, 12, 13), (9, 12, 13)]:
        cv.spans(y, a, b, '3')
    draw_common(cv, '2')
    draw_tail(cv, '2')
    # 尾刃金边（5）
    for y, a, b in [(18, 24, 25), (19, 24, 25), (20, 24, 25), (21, 24, 25), (22, 24, 25)]:
        cv.spans(y, a, b, '5')
    # 尾面钢色高光（3）
    for y, a, b in [(20, 22, 23), (21, 22, 23), (22, 22, 23)]:
        cv.spans(y, a, b, '3')
    return cv


def wood():
    """木芽灵：三叶冠（叶脉 + 顶芽）+ 藤尾（尾端黄芽）。"""
    cv = Canvas()
    draw_crown(cv, '2')
    # 中央叶脉（1）
    for y, a, b in [(5, 15, 16), (6, 15, 16), (7, 15, 16), (8, 15, 16)]:
        cv.spans(y, a, b, '1')
    # 侧叶脉
    for y, a, b in [(6, 9, 10), (7, 9, 10), (8, 9, 10)]:
        cv.spans(y, a, b, '1')
        cv.spans(y, 31 - b, 31 - a, '1')
    # 顶芽（5）
    for y, a, b in [(3, 15, 16), (4, 15, 16)]:
        cv.spans(y, a, b, '5')
    draw_common(cv, '2')
    draw_tail(cv, '2')
    # 藤尾末端黄芽（5）
    for x, y in [(24, 24), (25, 24), (24, 25)]:
        cv.px(x, y, '5')
    return cv


def water():
    """水泡鱼：三瓣水鳍冠（青蓝 + 亮边）+ 扇形尾鳍（鳍条 + 气泡）。"""
    cv = Canvas()
    draw_crown(cv, '2')
    # 鳍冠亮边（3，左缘）
    for y, a, b in [(5, 13, 14), (6, 13, 14), (7, 12, 13), (8, 12, 13), (9, 12, 13)]:
        cv.spans(y, a, b, '3')
    draw_common(cv, '2')
    draw_tail(cv, '2')
    # 尾鳍鳍条（1，竖线）
    for y in (19, 20, 21, 22, 23):
        cv.px(24, y, '1')
    # 气泡（5）
    for x, y in [(25, 18), (26, 19), (25, 22), (26, 23)]:
        cv.px(x, y, '5')
    return cv


def earth():
    """土壳龟：三瓣石冠（苔藓 + 石缝）+ 石壳尾（苔藓）。"""
    cv = Canvas()
    draw_crown(cv, '2')
    # 中央石缝（1）
    for y, a, b in [(5, 15, 16), (6, 15, 16), (7, 15, 16)]:
        cv.spans(y, a, b, '1')
    # 石冠苔藓（5）
    for x, y in [(12, 9), (13, 8), (19, 9), (20, 8)]:
        cv.px(x, y, '5')
    draw_common(cv, '2')
    draw_tail(cv, '2')
    # 石壳尾苔藓（5）
    for x, y in [(23, 22), (24, 23), (25, 24), (23, 23)]:
        cv.px(x, y, '5')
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
    """整数平移整个网格，让**脚底行中心**落到锚点 (16, 30)。
    用脚底行（最下方非空行）的中心，不用 bbox 中心 —— 尾巴/鳍会把 bbox 中心带偏。"""
    bb = cv.bbox()
    if bb is None:
        return (0, 0)
    x0, y0, x1, y1 = bb
    foot = [x for x in range(N) if cv.g[y1][x] != '.']
    if not foot:
        return (0, 0)
    cx = (min(foot) + max(foot)) / 2.0
    dx = int(round(ANCHOR[0] - cx))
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
        foot = [x for x in range(N) if cv.g[bb[3]][x] != '.']
        print('%-6s bbox=%s bottom=%d foot_cx=%.1f anchor=%s' %
              (sp['id'], bb, bb[3], (min(foot) + max(foot)) / 2.0, ANCHOR))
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